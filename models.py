"""Data models for Rightmove scraper."""

import csv
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional


@dataclass
class PropertyListing:
    """Represents a single property listing."""

    title: str
    price: str
    address: str
    property_type: str
    bedrooms: str
    bathrooms: str
    description: str
    agent_name: str
    added_date: str
    listing_url: str
    property_id: str
    region: str
    listing_type: str
    image_url: str
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert listing to dictionary."""
        return asdict(self)


class ListingCollection:
    """Collection of property listings with export capabilities."""

    def __init__(self):
        self.listings: List[PropertyListing] = []
        self._seen_ids: set = set()

    def add_listing(self, listing: PropertyListing) -> bool:
        """Add a listing if not duplicate. Returns True if added."""
        if listing.property_id not in self._seen_ids:
            self.listings.append(listing)
            self._seen_ids.add(listing.property_id)
            return True
        return False

    def add_listings(self, listings: List[PropertyListing]) -> int:
        """Add multiple listings. Returns count of new listings added."""
        added = 0
        for listing in listings:
            if self.add_listing(listing):
                added += 1
        return added

    def deduplicate(self) -> int:
        """Remove duplicate listings. Returns number of duplicates removed."""
        original_count = len(self.listings)
        seen = set()
        unique = []

        for listing in self.listings:
            if listing.property_id not in seen:
                seen.add(listing.property_id)
                unique.append(listing)

        self.listings = unique
        self._seen_ids = seen
        return original_count - len(unique)

    def __len__(self) -> int:
        return len(self.listings)

    def to_csv(self, filepath: str) -> None:
        """Export listings to CSV file."""
        if not self.listings:
            return

        fieldnames = list(self.listings[0].to_dict().keys())

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for listing in self.listings:
                writer.writerow(listing.to_dict())

    def to_json(self, filepath: str) -> None:
        """Export listings to JSON file."""
        data = [listing.to_dict() for listing in self.listings]

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
