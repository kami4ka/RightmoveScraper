#!/usr/bin/env python3
"""Main entry point for Rightmove scraper."""

import argparse
import os
import sys

from config import (
    REGIONS,
    PROPERTY_TYPES,
    LISTING_TYPES,
    OUTPUT_DIR,
    DEFAULT_CSV_FILE,
    DEFAULT_JSON_FILE,
)
from scraper import RightmoveScraper


def main():
    """Main function to run the scraper."""
    parser = argparse.ArgumentParser(
        description="Scrape property listings from Rightmove UK marketplace",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                              # Scrape London, 2 pages
  python main.py -r london manchester -p 3    # Scrape multiple regions
  python main.py --type rent                  # Scrape rentals
  python main.py --min-beds 2 --max-price 500000  # With filters
  python main.py --list-regions               # List available regions
        """,
    )

    parser.add_argument(
        "-r",
        "--regions",
        nargs="+",
        default=["london"],
        help="Regions to scrape (default: london)",
    )

    parser.add_argument(
        "-p",
        "--pages",
        type=int,
        default=2,
        help="Maximum pages per region (default: 2)",
    )

    parser.add_argument(
        "-d",
        "--delay",
        type=float,
        default=1.0,
        help="Delay between requests in seconds (default: 1.0)",
    )

    parser.add_argument(
        "-o",
        "--output",
        default=DEFAULT_CSV_FILE,
        help=f"Output CSV filename (default: {DEFAULT_CSV_FILE})",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Also export to JSON format",
    )

    parser.add_argument(
        "--type",
        choices=list(LISTING_TYPES.keys()),
        default="sale",
        help="Listing type: sale or rent (default: sale)",
    )

    parser.add_argument(
        "--property-type",
        choices=list(PROPERTY_TYPES.keys()),
        default="all",
        help="Property type filter",
    )

    parser.add_argument(
        "--min-beds",
        type=int,
        help="Minimum bedrooms filter",
    )

    parser.add_argument(
        "--max-beds",
        type=int,
        help="Maximum bedrooms filter",
    )

    parser.add_argument(
        "--min-price",
        type=int,
        help="Minimum price filter",
    )

    parser.add_argument(
        "--max-price",
        type=int,
        help="Maximum price filter",
    )

    parser.add_argument(
        "--list-regions",
        action="store_true",
        help="List all available regions and exit",
    )

    parser.add_argument(
        "--api-key",
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )

    args = parser.parse_args()

    # List regions if requested
    if args.list_regions:
        print("Available regions:")
        print("-" * 40)
        for key in sorted(REGIONS.keys()):
            print(f"  {key}")
        return 0

    # Validate regions
    invalid_regions = [r for r in args.regions if r not in REGIONS]
    if invalid_regions:
        print(f"Error: Unknown regions: {invalid_regions}")
        print("Use --list-regions to see available regions")
        return 1

    # Initialize scraper
    try:
        scraper = RightmoveScraper(api_key=args.api_key)
    except ValueError as e:
        print(f"Error: {e}")
        return 1

    # Prepare filters
    filters = {}
    if args.property_type and args.property_type != "all":
        filters["property_types"] = PROPERTY_TYPES[args.property_type]
    if args.min_beds:
        filters["min_bedrooms"] = args.min_beds
    if args.max_beds:
        filters["max_bedrooms"] = args.max_beds
    if args.min_price:
        filters["min_price"] = args.min_price
    if args.max_price:
        filters["max_price"] = args.max_price

    # Run scraper
    print(f"Scraping regions: {args.regions}")
    print(f"Listing type: {args.type}")
    print(f"Max pages per region: {args.pages}")
    if filters:
        print(f"Filters: {filters}")
    print("-" * 40)

    total = scraper.scrape_regions(
        regions=args.regions,
        listing_type=args.type,
        max_pages=args.pages,
        delay=args.delay,
        **filters,
    )

    print("-" * 40)
    print(f"Total listings scraped: {total}")

    if total > 0:
        # Ensure output directory exists
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        # Export to CSV
        csv_path = os.path.join(OUTPUT_DIR, args.output)
        scraper.export_csv(csv_path)

        # Export to JSON if requested
        if args.json:
            json_filename = args.output.replace(".csv", ".json")
            if json_filename == args.output:
                json_filename = DEFAULT_JSON_FILE
            json_path = os.path.join(OUTPUT_DIR, json_filename)
            scraper.export_json(json_path)

    return 0


if __name__ == "__main__":
    sys.exit(main())
