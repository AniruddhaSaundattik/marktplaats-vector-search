export enum AdCategory {
  FURNITURE = "furniture",
  ELECTRONICS = "electronics",
  CLOTHING = "clothing",
  VEHICLES = "vehicles",
  TOYS_GAMES = "toys_games",
  BOOKS_MEDIA = "books_media",
  HOME_GARDEN = "home_garden",
  SPORTS = "sports",
  OTHER = "other"
}

export enum AdCondition {
  NEW = "new",
  AS_NEW = "as_new",
  GOOD = "good",
  REASONABLE = "reasonable",
  MODERATE = "moderate"
}

export interface MarktplaatsAd {
  id: string;
  title: string;
  description: string;
  price: number;
  category: AdCategory;
  condition: AdCondition;
  tags: string[];
  location: string;
  seller_name: string;
  date_posted: string;
  images_description?: string;
  style_tags: string[];
  brand?: string;
  size_dimensions?: string;
}

export interface SearchRequest {
  query: string;
  category?: AdCategory;
  max_price?: number;
  min_price?: number;
  location?: string;
  condition?: AdCondition;
  limit?: number;
}

export interface SearchResult {
  ad: MarktplaatsAd;
  similarity_score: number;
  matched_fields: string[];
}