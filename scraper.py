"""Rightmove scraper using ScrapingAnt API."""

import os
import time
import logging
import re
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from config import (
    BASE_URL,
    SCRAPINGANT_API_URL,
    REQUEST_CONFIG,
    REGIONS,
    SELECTORS,
    ITEMS_PER_PAGE,
)
from models import PropertyListing, ListingCollection
from utils import (
    build_search_url,
    clean_price,
    clean_address,
    extract_property_id,
    extract_bedrooms,
    extract_bathrooms,
    extract_agent_name,
    extract_added_date,
    extract_description,
    calculate_page_index,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class RightmoveScraper:
    """Scraper for Rightmove property marketplace."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize scraper with ScrapingAnt API key.

        Args:
            api_key: ScrapingAnt API key. If not provided, reads from
                    SCRAPINGANT_API_KEY environment variable.
        """
        self.api_key = api_key or os.environ.get("SCRAPINGANT_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key is required. "
                "Set SCRAPINGANT_API_KEY environment variable or pass api_key parameter."
            )
        self.collection = ListingCollection()

    def _make_request(self, url: str) -> Optional[str]:
        """Make request through ScrapingAnt API.

        Args:
            url: URL to scrape

        Returns:
            HTML content or None if request failed
        """
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": str(REQUEST_CONFIG["browser"]).lower(),
            "proxy_country": REQUEST_CONFIG["proxy_country"],
            "wait_for_selector": REQUEST_CONFIG["wait_for_selector"],
        }

        try:
            logger.info(f"Fetching: {url}")
            response = requests.get(SCRAPINGANT_API_URL, params=params, timeout=120)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None

    def _parse_listings(self, html: str, region: str, listing_type: str) -> List[PropertyListing]:
        """Parse property listings from HTML content.

        Args:
            html: HTML content
            region: Region name for the listings
            listing_type: Type of listing (sale/rent)

        Returns:
            List of PropertyListing objects
        """
        soup = BeautifulSoup(html, "html.parser")
        listings = []

        # Find all listing cards
        cards = soup.select(SELECTORS["listing"])
        logger.info(f"Found {len(cards)} listing elements")

        for card in cards:
            try:
                # Get property link and ID
                link_elem = card.select_one(SELECTORS["link"])
                if not link_elem:
                    continue

                href = link_elem.get("href", "")
                if not href.startswith("http"):
                    href = BASE_URL + href

                property_id = extract_property_id(href)
                if not property_id:
                    continue

                # Get full text for extraction
                full_text = card.get_text(separator="\n", strip=True)

                # Get price
                price_elem = card.select_one(SELECTORS["price"])
                price = clean_price(price_elem.get_text() if price_elem else "")

                # Get address
                address_elem = card.select_one(SELECTORS["address"])
                address = clean_address(address_elem.get_text() if address_elem else "")

                # Use address as title
                title = address

                # Get property type
                type_elem = card.select_one(SELECTORS["property_type"])
                property_type = type_elem.get_text(strip=True) if type_elem else ""

                # Get bedrooms
                beds_elem = card.select_one(SELECTORS["bedrooms"])
                bedrooms = extract_bedrooms(beds_elem.get_text() if beds_elem else full_text)

                # Get bathrooms from text
                bathrooms = extract_bathrooms(full_text)

                # Get agent name
                agent_name = extract_agent_name(full_text)

                # Get added date
                added_date = extract_added_date(full_text)

                # Get description
                description = extract_description(full_text)

                # Get image URL
                img_elem = card.select_one(SELECTORS["image"])
                image_url = ""
                if img_elem:
                    image_url = img_elem.get("src", "") or img_elem.get("data-src", "")

                listing = PropertyListing(
                    title=title,
                    price=price,
                    address=address,
                    property_type=property_type,
                    bedrooms=bedrooms,
                    bathrooms=bathrooms,
                    description=description,
                    agent_name=agent_name,
                    added_date=added_date,
                    listing_url=href,
                    property_id=property_id,
                    region=region,
                    listing_type=listing_type,
                    image_url=image_url,
                )
                listings.append(listing)

            except Exception as e:
                logger.warning(f"Error parsing listing: {e}")
                continue

        return listings

    def scrape_region(
        self,
        region: str = "london",
        listing_type: str = "sale",
        max_pages: int = 2,
        delay: float = 1.0,
        min_bedrooms: Optional[int] = None,
        max_bedrooms: Optional[int] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        property_types: str = "",
    ) -> int:
        """Scrape property listings from a region.

        Args:
            region: Region key from REGIONS
            listing_type: 'sale' or 'rent'
            max_pages: Maximum number of pages to scrape
            delay: Delay between requests in seconds
            min_bedrooms: Minimum bedrooms filter
            max_bedrooms: Maximum bedrooms filter
            min_price: Minimum price filter
            max_price: Maximum price filter
            property_types: Property type filter

        Returns:
            Number of listings scraped
        """
        if region not in REGIONS:
            logger.error(f"Unknown region: {region}")
            logger.info(f"Available regions: {', '.join(REGIONS.keys())}")
            return 0

        location_id = REGIONS[region]
        listing_path = "property-for-sale" if listing_type == "sale" else "property-to-rent"
        total_listings = 0

        for page in range(1, max_pages + 1):
            index = calculate_page_index(page, ITEMS_PER_PAGE)

            url = build_search_url(
                BASE_URL,
                listing_type=listing_path,
                location_id=location_id,
                index=index,
                min_bedrooms=min_bedrooms,
                max_bedrooms=max_bedrooms,
                min_price=min_price,
                max_price=max_price,
                property_types=property_types,
            )

            html = self._make_request(url)

            if not html:
                logger.warning(f"Failed to fetch page {page}")
                break

            listings = self._parse_listings(html, region, listing_type)
            if not listings:
                logger.info(f"No listings found on page {page}, stopping")
                break

            self.collection.add_listings(listings)
            total_listings += len(listings)
            logger.info(f"Page {page}: scraped {len(listings)} listings")

            if page < max_pages:
                time.sleep(delay)

        return total_listings

    def scrape_regions(
        self,
        regions: List[str],
        listing_type: str = "sale",
        max_pages: int = 2,
        delay: float = 1.0,
        **kwargs,
    ) -> int:
        """Scrape property listings from multiple regions.

        Args:
            regions: List of region keys
            listing_type: 'sale' or 'rent'
            max_pages: Maximum pages per region
            delay: Delay between requests
            **kwargs: Additional filters passed to scrape_region

        Returns:
            Total number of listings scraped
        """
        total = 0
        for region in regions:
            logger.info(f"Scraping region: {region}")
            count = self.scrape_region(region, listing_type, max_pages, delay, **kwargs)
            total += count
            logger.info(f"Region {region}: {count} listings")

        # Deduplicate after scraping all regions
        duplicates = self.collection.deduplicate()
        if duplicates > 0:
            logger.info(f"Removed {duplicates} duplicate listings")

        return len(self.collection)

    def export_csv(self, filepath: str) -> None:
        """Export listings to CSV file."""
        self.collection.to_csv(filepath)
        logger.info(f"Exported {len(self.collection)} listings to {filepath}")

    def export_json(self, filepath: str) -> None:
        """Export listings to JSON file."""
        self.collection.to_json(filepath)
        logger.info(f"Exported {len(self.collection)} listings to {filepath}")

    def get_listings(self) -> List[PropertyListing]:
        """Get all scraped listings."""
        return self.collection.listings
