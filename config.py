"""Configuration for Rightmove scraper."""

# Base URLs
BASE_URL = "https://www.rightmove.co.uk"
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

# Request configuration
REQUEST_CONFIG = {
    "browser": True,
    "proxy_country": "GB",
    "wait_for_selector": ".propertyCard-details",
}

# UK regions with location identifiers
REGIONS = {
    "london": "REGION%5E87490",
    "manchester": "REGION%5E904",
    "birmingham": "REGION%5E162",
    "leeds": "REGION%5E787",
    "glasgow": "REGION%5E550",
    "liverpool": "REGION%5E821",
    "bristol": "REGION%5E219",
    "edinburgh": "REGION%5E475",
    "sheffield": "REGION%5E1195",
    "newcastle": "REGION%5E969",
    "nottingham": "REGION%5E1019",
    "cardiff": "REGION%5E274",
    "belfast": "REGION%5E147",
    "leicester": "REGION%5E793",
    "brighton": "REGION%5E215",
    "oxford": "REGION%5E1056",
    "cambridge": "REGION%5E255",
    "bath": "REGION%5E135",
    "york": "REGION%5E1408",
    "reading": "REGION%5E1114",
}

# Property types
PROPERTY_TYPES = {
    "all": "",
    "houses": "detached%2Csemi-detached%2Cterraced",
    "flats": "flat",
    "bungalows": "bungalow",
    "land": "land",
    "commercial": "commercial",
}

# Listing types
LISTING_TYPES = {
    "sale": "property-for-sale",
    "rent": "property-to-rent",
}

# Sort options
SORT_OPTIONS = {
    "newest": "6",
    "oldest": "10",
    "price_low": "1",
    "price_high": "2",
    "most_reduced": "19",
}

# CSS Selectors
SELECTORS = {
    "listing": ".propertyCard-details",
    "link": "a[href*='/properties/']",
    "price": "[class*='price'], [class*='Price']",
    "address": "address, [class*='address']",
    "property_type": "[class*='propertyType']",
    "bedrooms": "[class*='bedroom'], [class*='bed']",
    "bathrooms": "[class*='bathroom'], [class*='bath']",
    "image": "img[src*='media.rightmove']",
    "pagination": "[class*='Pagination']",
}

# Pagination config
ITEMS_PER_PAGE = 24

# Output configuration
OUTPUT_DIR = "output"
DEFAULT_CSV_FILE = "rightmove_listings.csv"
DEFAULT_JSON_FILE = "rightmove_listings.json"
