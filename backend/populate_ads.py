"""
Script to populate the database with diverse sample ads
"""
import requests
import random
from typing import List, Dict

API_URL = "http://localhost:8000/ads"

def create_diverse_ads() -> List[Dict]:
    """Create 20 diverse sample ads across different categories"""

    # Different styles and colors
    styles = ["modern", "vintage", "scandinavian", "japandi", "industrial", "rustic", "mid-century", "classic", "minimalist", "retro"]
    colors = ["white", "black", "natural", "oak", "walnut", "gray", "blue", "green", "red", "cream", "charcoal"]
    conditions = ["new", "as_new", "good", "reasonable"]
    locations = ["Amsterdam", "Rotterdam", "Utrecht", "The Hague", "Eindhoven", "Tilburg", "Groningen", "Almere", "Breda", "Nijmegen"]

    ads = []

    # FURNITURE ADS (8 ads)
    furniture_ads = [
        {
            "title": "Scandinavian White Oak Dining Table",
            "description": "Beautiful white oak dining table with clean Scandinavian lines. Seats 6 people comfortably. Perfect for modern dining rooms with its minimalist design.",
            "price": 650.00,
            "category": "furniture",
            "condition": random.choice(conditions),
            "location": random.choice(locations),
            "seller_name": "Lars Petersen",
            "brand": "HAY",
            "tags": ["handmade", "durable", "family"],
            "style_tags": ["scandinavian", "minimalist", "modern"]
        },
        {
            "title": "Vintage Leather Chesterfield Sofa",
            "description": "Classic brown leather Chesterfield sofa with deep buttoning and rolled arms. Comfortable 3-seater in excellent condition.",
            "price": 890.00,
            "category": "furniture",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Emma Thompson",
            "brand": "Unknown",
            "tags": ["vintage", "comfortable", "leather"],
            "style_tags": ["vintage", "classic"]
        },
        {
            "title": "Industrial Black Metal Bookshelf",
            "description": "Sturdy industrial-style bookshelf with black metal frame and reclaimed wood shelves. Perfect for modern loft apartments.",
            "price": 320.00,
            "category": "furniture",
            "condition": "as_new",
            "location": random.choice(locations),
            "seller_name": "Mike van der Berg",
            "brand": "WOOOD",
            "tags": ["storage", "industrial", "reclaimed"],
            "style_tags": ["industrial", "modern"]
        },
        {
            "title": "Japandi Style Walnut Nightstand",
            "description": "Minimalist walnut nightstand with clean lines and hidden storage. Perfect for Japandi-style bedrooms.",
            "price": 180.00,
            "category": "furniture",
            "condition": "new",
            "location": random.choice(locations),
            "seller_name": "Yuki Tanaka",
            "brand": "MUJI",
            "tags": ["bedroom", "storage", "minimalist"],
            "style_tags": ["japandi", "minimalist"]
        },
        {
            "title": "Mid-Century Teak Coffee Table",
            "description": "Authentic 1960s teak coffee table with hairpin legs. Beautiful wood grain and iconic mid-century design.",
            "price": 450.00,
            "category": "furniture",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Anna Johansson",
            "brand": "G-Plan",
            "tags": ["vintage", "authentic", "teak"],
            "style_tags": ["mid-century", "vintage"]
        },
        {
            "title": "Modern Gray Fabric Armchair",
            "description": "Contemporary gray fabric armchair with wooden legs. Very comfortable for reading corner or living room accent.",
            "price": 280.00,
            "category": "furniture",
            "condition": "as_new",
            "location": random.choice(locations),
            "seller_name": "Sophie de Wit",
            "brand": "IKEA",
            "tags": ["comfortable", "reading", "accent"],
            "style_tags": ["modern", "scandinavian"]
        },
        {
            "title": "Rustic Pine Dining Bench",
            "description": "Handcrafted rustic pine dining bench with natural finish. Perfect for farmhouse or country-style dining rooms.",
            "price": 150.00,
            "category": "furniture",
            "condition": "new",
            "location": random.choice(locations),
            "seller_name": "Tom Bakker",
            "brand": "Handmade",
            "tags": ["handmade", "natural", "dining"],
            "style_tags": ["rustic", "farmhouse"]
        },
        {
            "title": "White Minimalist Desk",
            "description": "Clean white desk with built-in cable management. Perfect for home office or study room. Minimalist Scandinavian design.",
            "price": 220.00,
            "category": "furniture",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Lisa Hansen",
            "brand": "String",
            "tags": ["office", "study", "cable-management"],
            "style_tags": ["minimalist", "scandinavian", "modern"]
        }
    ]

    # KITCHEN SETUP ADS (5 ads)
    kitchen_ads = [
        {
            "title": "Modern Stainless Steel Kitchen Island",
            "description": "Professional-grade stainless steel kitchen island with storage underneath. Perfect for modern kitchens and food preparation.",
            "price": 1200.00,
            "category": "home_garden",
            "condition": "as_new",
            "location": random.choice(locations),
            "seller_name": "Chef Marco",
            "brand": "IKEA Professional",
            "tags": ["professional", "storage", "food-prep"],
            "style_tags": ["modern", "industrial"]
        },
        {
            "title": "Vintage Blue Kitchen Cabinet Set",
            "description": "Beautiful vintage blue kitchen cabinets with brass handles. Complete upper and lower cabinet set for retro kitchen design.",
            "price": 850.00,
            "category": "home_garden",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Marie Dubois",
            "brand": "Unknown",
            "tags": ["vintage", "complete-set", "brass"],
            "style_tags": ["vintage", "retro"]
        },
        {
            "title": "Scandinavian Oak Kitchen Table",
            "description": "Light oak kitchen table with clean lines. Perfect for Scandinavian-style kitchens. Seats 4 people for casual dining.",
            "price": 380.00,
            "category": "home_garden",
            "condition": "new",
            "location": random.choice(locations),
            "seller_name": "Erik Nielsen",
            "brand": "Normann Copenhagen",
            "tags": ["dining", "oak", "light"],
            "style_tags": ["scandinavian", "minimalist"]
        },
        {
            "title": "Industrial Bar Stools Set",
            "description": "Set of 4 industrial-style bar stools with metal frames and wooden seats. Perfect for kitchen islands or breakfast bars.",
            "price": 320.00,
            "category": "home_garden",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Rob van Dijk",
            "brand": "Homylin",
            "tags": ["set-of-4", "bar", "breakfast"],
            "style_tags": ["industrial", "modern"]
        },
        {
            "title": "Farmhouse Style Kitchen Hutch",
            "description": "Charming white farmhouse kitchen hutch with glass doors and open shelving. Perfect for displaying dishes and storage.",
            "price": 490.00,
            "category": "home_garden",
            "condition": "as_new",
            "location": random.choice(locations),
            "seller_name": "Sarah Miller",
            "brand": "Pottery Barn",
            "tags": ["display", "storage", "glass-doors"],
            "style_tags": ["farmhouse", "rustic", "classic"]
        }
    ]

    # KIDS AND TOYS ADS (4 ads)
    kids_ads = [
        {
            "title": "Colorful Kids Bedroom Set with Toys Storage",
            "description": "Complete children's bedroom set including bed, desk, chair, and large toy storage. Bright colors and child-safe design.",
            "price": 520.00,
            "category": "furniture",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Jennifer Adams",
            "brand": "IKEA Kids",
            "tags": ["kids", "complete-set", "toy-storage", "colorful"],
            "style_tags": ["modern", "colorful"]
        },
        {
            "title": "Wooden Toy Kitchen Playset",
            "description": "Beautiful wooden toy kitchen with working doors, turning knobs, and included play food. Perfect for imaginative play.",
            "price": 180.00,
            "category": "toys_games",
            "condition": "as_new",
            "location": random.choice(locations),
            "seller_name": "Peter Schmidt",
            "brand": "KidKraft",
            "tags": ["wooden", "imaginative", "play-food"],
            "style_tags": ["classic", "wooden"]
        },
        {
            "title": "Kids Study Desk with Bookshelf",
            "description": "Adjustable height study desk with attached bookshelf and pencil holders. Perfect for homework and creative activities.",
            "price": 160.00,
            "category": "furniture",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "Linda Johnson",
            "brand": "Lifetime",
            "tags": ["study", "adjustable", "homework"],
            "style_tags": ["modern", "functional"]
        },
        {
            "title": "Large Toy Storage Ottoman",
            "description": "Soft fabric storage ottoman that doubles as seating. Perfect for storing toys while providing extra seating in playrooms.",
            "price": 75.00,
            "category": "furniture",
            "condition": "new",
            "location": random.choice(locations),
            "seller_name": "Maria Garcia",
            "brand": "Target",
            "tags": ["storage", "seating", "soft"],
            "style_tags": ["modern", "functional"]
        }
    ]

    # GARDEN FURNITURE ADS (3 ads)
    garden_ads = [
        {
            "title": "Teak Garden Dining Set",
            "description": "Premium teak garden dining table with 6 matching chairs. Weather-resistant and perfect for outdoor entertaining.",
            "price": 1100.00,
            "category": "home_garden",
            "condition": "good",
            "location": random.choice(locations),
            "seller_name": "David Wilson",
            "brand": "Royal Botania",
            "tags": ["teak", "weather-resistant", "entertaining", "outdoor"],
            "style_tags": ["classic", "premium"]
        },
        {
            "title": "Modern Aluminum Garden Lounge Set",
            "description": "Contemporary aluminum lounge set with weather-resistant cushions. Includes 2 chairs, loveseat, and coffee table.",
            "price": 680.00,
            "category": "home_garden",
            "condition": "as_new",
            "location": random.choice(locations),
            "seller_name": "Anna Kowalski",
            "brand": "Hartman",
            "tags": ["aluminum", "weather-resistant", "lounge", "complete-set"],
            "style_tags": ["modern", "contemporary"]
        },
        {
            "title": "Rustic Wooden Garden Bench",
            "description": "Handcrafted rustic wooden bench perfect for gardens or patios. Made from reclaimed wood with natural finish.",
            "price": 120.00,
            "category": "home_garden",
            "condition": "new",
            "location": random.choice(locations),
            "seller_name": "Hans Mueller",
            "brand": "Handmade",
            "tags": ["handcrafted", "reclaimed", "patio", "natural"],
            "style_tags": ["rustic", "natural"]
        }
    ]

    # Combine all ads
    ads.extend(furniture_ads)
    ads.extend(kitchen_ads)
    ads.extend(kids_ads)
    ads.extend(garden_ads)

    return ads

def populate_database():
    """Populate the database with diverse sample ads"""
    ads = create_diverse_ads()

    print(f"Creating {len(ads)} diverse ads...")

    successful_count = 0
    failed_count = 0

    for i, ad in enumerate(ads, 1):
        try:
            response = requests.post(API_URL, json=ad)
            if response.status_code == 200:
                successful_count += 1
                print(f"✓ ({i}/{len(ads)}) Created: {ad['title']}")
            else:
                failed_count += 1
                print(f"✗ ({i}/{len(ads)}) Failed: {ad['title']} - {response.status_code}")
        except Exception as e:
            failed_count += 1
            print(f"✗ ({i}/{len(ads)}) Error: {ad['title']} - {str(e)}")

    print(f"\n🎉 Population complete!")
    print(f"✅ Successfully created: {successful_count} ads")
    print(f"❌ Failed to create: {failed_count} ads")
    print(f"📊 Total ads in database: {successful_count + 2} (including 2 existing)")

if __name__ == "__main__":
    populate_database()