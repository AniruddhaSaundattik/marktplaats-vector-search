import React, { useState, useEffect } from 'react';
import { Search, Loader2, AlertCircle, Sparkles, Database } from 'lucide-react';

// Inline types to avoid import issues
enum AdCategory {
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

enum AdCondition {
  NEW = "new",
  AS_NEW = "as_new",
  GOOD = "good",
  REASONABLE = "reasonable",
  MODERATE = "moderate"
}

interface AdImage {
  filename: string;
  file_path: string;
  alt_text: string;
}

interface MarktplaatsAd {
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
  primary_image?: AdImage;
}

interface SearchResult {
  ad: MarktplaatsAd;
  similarity_score: number;
  matched_fields: string[];
}

interface SearchRequest {
  query: string;
  category?: AdCategory;
  max_price?: number;
  min_price?: number;
  location?: string;
  condition?: AdCondition;
  limit?: number;
}

// Simple API service
const API_BASE_URL = 'http://localhost:8000';

const searchAds = async (searchRequest: SearchRequest): Promise<SearchResult[]> => {
  try {
    const response = await fetch(`${API_BASE_URL}/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(searchRequest),
    });

    if (!response.ok) {
      throw new Error('Search failed');
    }

    return await response.json();
  } catch (error) {
    console.error('Search error:', error);
    throw error;
  }
};

const checkHealth = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/`);
    return await response.json();
  } catch (error) {
    throw error;
  }
};

function App() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [apiStatus, setApiStatus] = useState<'connecting' | 'connected' | 'error'>('connecting');

  // Check API health on component mount
  useEffect(() => {
    checkApiHealth();
  }, []);

  const checkApiHealth = async () => {
    try {
      await checkHealth();
      setApiStatus('connected');
    } catch (error) {
      setApiStatus('error');
      setError('Cannot connect to the vector database. Please make sure the Python API is running on http://localhost:8000');
    }
  };

  // Debounced search
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      if (searchQuery.trim() && apiStatus === 'connected') {
        performSearch();
      }
    }, 300);

    return () => clearTimeout(timeoutId);
  }, [searchQuery, apiStatus]);

  const performSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const results = await searchAds({
        query: searchQuery,
        limit: 10
      });
      setSearchResults(results);
    } catch (error) {
      setError('Failed to search ads. Please try again.');
      console.error('Search error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const suggestedSearches = [
    'japandi style furniture',
    'kids bedroom with toys',
    'professional work laptop',
    'vintage retro classic',
    'garden outdoor furniture',
    'modern minimalist'
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        {/* Header */}
        <header className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Sparkles className="text-orange-500 mr-3" size={32} />
            <h1 className="text-4xl font-bold text-gray-900">
              Marktplaats Vector Search
            </h1>
          </div>
          <p className="text-gray-600 text-lg mb-6">
            Discover items using intelligent semantic search - find what you're looking for, even with different words
          </p>

          {/* API Status */}
          <div className="flex items-center justify-center mb-6">
            {apiStatus === 'connecting' && (
              <div className="flex items-center text-yellow-600">
                <Loader2 className="animate-spin mr-2" size={16} />
                <span className="text-sm">Connecting to vector database...</span>
              </div>
            )}
            {apiStatus === 'connected' && (
              <div className="flex items-center text-green-600">
                <Database className="mr-2" size={16} />
                <span className="text-sm">Connected to vector database</span>
              </div>
            )}
            {apiStatus === 'error' && (
              <div className="flex items-center text-red-600">
                <AlertCircle className="mr-2" size={16} />
                <span className="text-sm">Database connection failed</span>
              </div>
            )}
          </div>
        </header>

        {/* Search Interface */}
        <div className="max-w-4xl mx-auto mb-8">
          <div className="relative mb-6">
            <div className="relative">
              <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
              <input
                type="text"
                placeholder="Search for style, items, or describe what you need..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full px-4 py-3 pl-12 text-lg rounded-xl border border-gray-200 focus:border-orange-500 focus:ring-2 focus:ring-orange-200 outline-none transition-all"
                disabled={apiStatus !== 'connected'}
              />
              {isLoading && (
                <Loader2 className="absolute right-4 top-1/2 transform -translate-y-1/2 text-orange-500 animate-spin" size={20} />
              )}
            </div>
          </div>

          {/* Suggested Searches */}
          {!searchQuery && (
            <div className="text-center mb-8">
              <p className="text-gray-500 text-sm mb-3">Try these popular searches:</p>
              <div className="flex flex-wrap justify-center gap-2">
                {suggestedSearches.map((suggestion, index) => (
                  <button
                    key={index}
                    onClick={() => setSearchQuery(suggestion)}
                    className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-gray-100 text-gray-800 hover:bg-gray-200 transition-colors cursor-pointer"
                    disabled={apiStatus !== 'connected'}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Error Message */}
        {error && (
          <div className="max-w-4xl mx-auto mb-8">
            <div className="bg-red-50 border border-red-200 rounded-xl p-4 flex items-center">
              <AlertCircle className="text-red-500 mr-3 flex-shrink-0" size={20} />
              <div>
                <p className="text-red-800 font-medium">Search Error</p>
                <p className="text-red-600 text-sm">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Search Results */}
        <div className="max-w-6xl mx-auto">
          {searchResults.length > 0 && (
            <div className="mb-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                {searchResults.length} results for "{searchQuery}"
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                {searchResults.map((result, index) => (
                  <div key={result.ad.id} className="bg-white rounded-xl shadow-lg border border-gray-100 overflow-hidden hover:shadow-xl transition-all duration-300">
                    {/* Image Section */}
                    {result.ad.primary_image ? (
                      <div className="relative h-48 bg-gray-100 overflow-hidden">
                        <img
                          src={`${API_BASE_URL}/images/ads/${result.ad.primary_image.filename}`}
                          alt={result.ad.primary_image.alt_text}
                          className="w-full h-full object-cover transition-transform duration-300 hover:scale-105"
                          onError={(e) => {
                            // Fallback to a placeholder if image fails to load
                            (e.target as HTMLImageElement).src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZjNmNGY2Ii8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCwgc2Fucy1zZXJpZiIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzlmYTJhNiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPkltYWdlIG5vdCBmb3VuZDwvdGV4dD48L3N2Zz4=';
                          }}
                        />
                        <div className="absolute top-3 right-3 bg-black bg-opacity-60 text-white text-xs px-2 py-1 rounded-md">
                          Match: {Math.round(result.similarity_score * 100)}%
                        </div>
                      </div>
                    ) : (
                      <div className="h-48 bg-gradient-to-br from-gray-100 to-gray-200 flex items-center justify-center">
                        <div className="text-gray-400 text-center">
                          <div className="w-12 h-12 mx-auto mb-2 opacity-50">
                            <svg fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clipRule="evenodd" />
                            </svg>
                          </div>
                          <p className="text-sm">No image</p>
                        </div>
                      </div>
                    )}

                    {/* Content Section */}
                    <div className="p-6">
                      <div className="mb-3">
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">
                          {result.ad.title}
                        </h3>
                        <p className="text-2xl font-bold text-orange-600">
                          €{result.ad.price}
                        </p>
                      </div>

                      <p className="text-gray-600 text-sm mb-4 line-clamp-3">
                        {result.ad.description}
                      </p>

                      {/* Tags and Condition */}
                      <div className="flex items-center justify-between mb-3">
                        <span className="inline-block px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                          {result.ad.condition.replace('_', ' ')}
                        </span>
                        {result.ad.brand && (
                          <span className="text-xs text-gray-500">
                            {result.ad.brand}
                          </span>
                        )}
                      </div>

                      {/* Style Tags */}
                      {result.ad.style_tags && result.ad.style_tags.length > 0 && (
                        <div className="mb-3">
                          <div className="flex flex-wrap gap-1">
                            {result.ad.style_tags.slice(0, 3).map((tag, tagIndex) => (
                              <span key={tagIndex} className="inline-block px-2 py-1 rounded-full text-xs bg-orange-100 text-orange-700">
                                {tag}
                              </span>
                            ))}
                            {result.ad.style_tags.length > 3 && (
                              <span className="inline-block px-2 py-1 rounded-full text-xs bg-gray-100 text-gray-600">
                                +{result.ad.style_tags.length - 3} more
                              </span>
                            )}
                          </div>
                        </div>
                      )}

                      {/* Footer */}
                      <div className="flex items-center justify-between text-sm text-gray-500">
                        <span>{result.ad.location}</span>
                        <span className="text-xs">{result.ad.seller_name}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {searchQuery && !isLoading && searchResults.length === 0 && !error && (
            <div className="text-center py-12">
              <div className="text-gray-400 mb-4">
                <Search size={48} className="mx-auto" />
              </div>
              <h3 className="text-xl font-medium text-gray-900 mb-2">No results found</h3>
              <p className="text-gray-500">
                Try adjusting your search terms or check the suggested searches above
              </p>
            </div>
          )}

          {!searchQuery && apiStatus === 'connected' && (
            <div className="text-center py-12">
              <div className="text-orange-400 mb-4">
                <Sparkles size={48} className="mx-auto" />
              </div>
              <h3 className="text-xl font-medium text-gray-900 mb-2">Ready to search!</h3>
              <p className="text-gray-500 mb-4">
                Start typing to find items using intelligent semantic search
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;