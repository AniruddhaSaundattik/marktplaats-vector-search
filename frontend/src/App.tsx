import React, { useState, useEffect, useRef } from 'react';
import { Search, Loader2, AlertCircle, Sparkles, Database, Mic, MicOff, Volume2, Car, Mountain, Gamepad2, Home, Baby, Laptop, Bell, MessageCircle, User, Heart } from 'lucide-react';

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
  const [activeCategory, setActiveCategory] = useState<string>('house');
  const [activeRoomFilter, setActiveRoomFilter] = useState<string>('');

  // Voice search states
  const [isListening, setIsListening] = useState(false);
  const [isVoiceSupported, setIsVoiceSupported] = useState(false);
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const recognitionRef = useRef<any>(null);

  // Check API health on component mount
  useEffect(() => {
    checkApiHealth();
    initializeVoiceRecognition();
  }, []);

  // Initialize voice recognition
  const initializeVoiceRecognition = () => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      setVoiceError('Voice recognition is not supported in this browser');
      return;
    }

    setIsVoiceSupported(true);

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setIsListening(true);
      setVoiceError(null);
    };

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setSearchQuery(transcript);
    };

    recognition.onerror = (event: any) => {
      setIsListening(false);
      switch(event.error) {
        case 'no-speech':
          setVoiceError('No speech detected. Please try again.');
          break;
        case 'audio-capture':
          setVoiceError('Microphone access denied. Please allow microphone access.');
          break;
        case 'network':
          setVoiceError('Network error occurred. Please check your connection.');
          break;
        default:
          setVoiceError('Voice recognition error. Please try again.');
      }
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;
  };

  // Start voice recognition
  const startVoiceSearch = () => {
    if (!recognitionRef.current || isListening) return;

    try {
      recognitionRef.current.start();
    } catch (error) {
      setVoiceError('Failed to start voice recognition. Please try again.');
    }
  };

  // Stop voice recognition
  const stopVoiceSearch = () => {
    if (!recognitionRef.current || !isListening) return;

    recognitionRef.current.stop();
  };

  const checkApiHealth = async () => {
    try {
      await checkHealth();
      setApiStatus('connected');
    } catch (error) {
      setApiStatus('error');
      setError('Cannot connect to the vector database. Please make sure the Python API is running on http://localhost:8000');
    }
  };

  // Auto-search when category changes
  useEffect(() => {
    if (activeCategory && apiStatus === 'connected') {
      const categoryName = categories.find(cat => cat.id === activeCategory)?.name?.toLowerCase() || activeCategory;
      setSearchQuery(categoryName);
    }
  }, [activeCategory, apiStatus]);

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

  const categories = [
    {
      id: 'cars',
      name: 'Cars',
      icon: Car,
      heroImage: `${API_BASE_URL}/images/hero/car_hero.jpg`,
      title: 'Cars',
      subtitle: 'Vind de perfecte auto voor jou'
    },
    {
      id: 'outdoor',
      name: 'Outdoor',
      icon: Mountain,
      heroImage: `${API_BASE_URL}/images/hero/outdoor_hero.jpg`,
      title: 'Outdoor',
      subtitle: 'Avontuur begint hier'
    },
    {
      id: 'hobbies',
      name: 'Hobbies',
      icon: Gamepad2,
      heroImage: `${API_BASE_URL}/images/hero/hobbies_hero.jpg`,
      title: 'Hobbies',
      subtitle: 'Ontdek nieuwe passies'
    },
    {
      id: 'house',
      name: 'House',
      icon: Home,
      heroImage: `${API_BASE_URL}/images/hero/modern_living_room_hero.jpg`,
      title: 'House',
      subtitle: 'Frisse vondsten voor jouw huis en tuin'
    },
    {
      id: 'parents',
      name: 'Parents',
      icon: Baby,
      heroImage: `${API_BASE_URL}/images/hero/parent_hero.jpg`,
      title: 'Parents',
      subtitle: 'Alles voor ouders en kinderen'
    },
    {
      id: 'electronics',
      name: 'Electronics',
      icon: Laptop,
      heroImage: `${API_BASE_URL}/images/hero/electronics_hero.jpg`,
      title: 'Electronics',
      subtitle: 'Tech voor elke behoefte'
    },
  ];

  // Original roomFilters for house theme (keeping it perfect for demo)
  const roomFilters = [
    { id: 'living-room', name: 'Living room', image: `${API_BASE_URL}/images/ads/639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg` },
    { id: 'bedroom', name: 'Bedroom', image: `${API_BASE_URL}/images/ads/b5e01a00-e2a7-4452-8eed-be69b79b15a4.jpg` },
    { id: 'kitchen', name: 'Kitchen', image: `${API_BASE_URL}/images/ads/e19f2f76-c23b-4349-82f4-465bb7b17890.jpg` },
    { id: 'kids-room', name: "Kids' room", image: `${API_BASE_URL}/images/ads/6b726690-b728-42c4-bc84-b2d151131fce.jpg` },
    { id: 'bathroom', name: 'Bathroom', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
    { id: 'garden', name: 'Garden', image: `${API_BASE_URL}/images/ads/dde2bca7-cbbd-4b91-bde1-db1e25be7713.jpg` },
    { id: 'japanese', name: 'Japanese', image: `${API_BASE_URL}/images/ads/japandi_sofa.webp` },
    { id: 'scandinavian', name: 'Scandinavian', image: `${API_BASE_URL}/images/ads/b8f24511-8b86-4ba4-975f-9f7678352883.jpg` },
    { id: 'industrial', name: 'Industrial', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
    { id: 'boho', name: 'Boho', image: `${API_BASE_URL}/images/ads/2b35f79d-70bf-4a5b-9d4a-f45d209545ae.jpg` },
    { id: 'mid-century', name: 'Mid-century', image: `${API_BASE_URL}/images/ads/09754f36-2c39-48e1-8f63-794dd6242255.jpg` },
    { id: 'ikea', name: 'IKEA', image: `${API_BASE_URL}/images/ads/b8f24511-8b86-4ba4-975f-9f7678352883.jpg` },
    { id: 'hema', name: 'HEMA', image: `${API_BASE_URL}/images/ads/6b793889-e0ef-4941-a984-3c6db8918b9b.jpg` },
    { id: 'vintage', name: 'Vintage', image: `${API_BASE_URL}/images/ads/2b35f79d-70bf-4a5b-9d4a-f45d209545ae.jpg` },
  ];

  const categoryFilters = {
    cars: [
      { id: 'sedan', name: 'Sedan', image: `${API_BASE_URL}/images/ads/639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg` },
      { id: 'suv', name: 'SUV', image: `${API_BASE_URL}/images/ads/b5e01a00-e2a7-4452-8eed-be69b79b15a4.jpg` },
      { id: 'hatchback', name: 'Hatchback', image: `${API_BASE_URL}/images/ads/e19f2f76-c23b-4349-82f4-465bb7b17890.jpg` },
      { id: 'electric', name: 'Electric', image: `${API_BASE_URL}/images/ads/6b726690-b728-42c4-bc84-b2d151131fce.jpg` },
      { id: 'classic', name: 'Classic', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
      { id: 'motorcycle', name: 'Motorcycle', image: `${API_BASE_URL}/images/ads/dde2bca7-cbbd-4b91-bde1-db1e25be7713.jpg` }
    ],
    electronics: [
      { id: 'phones', name: 'Phones', image: `${API_BASE_URL}/images/ads/639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg` },
      { id: 'laptops', name: 'Laptops', image: `${API_BASE_URL}/images/ads/b5e01a00-e2a7-4452-8eed-be69b79b15a4.jpg` },
      { id: 'gaming', name: 'Gaming', image: `${API_BASE_URL}/images/ads/e19f2f76-c23b-4349-82f4-465bb7b17890.jpg` },
      { id: 'audio', name: 'Audio', image: `${API_BASE_URL}/images/ads/6b726690-b728-42c4-bc84-b2d151131fce.jpg` },
      { id: 'cameras', name: 'Cameras', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
      { id: 'smart-home', name: 'Smart Home', image: `${API_BASE_URL}/images/ads/dde2bca7-cbbd-4b91-bde1-db1e25be7713.jpg` }
    ],
    outdoor: [
      { id: 'camping', name: 'Camping', image: `${API_BASE_URL}/images/ads/639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg` },
      { id: 'hiking', name: 'Hiking', image: `${API_BASE_URL}/images/ads/b5e01a00-e2a7-4452-8eed-be69b79b15a4.jpg` },
      { id: 'cycling', name: 'Cycling', image: `${API_BASE_URL}/images/ads/e19f2f76-c23b-4349-82f4-465bb7b17890.jpg` },
      { id: 'water-sports', name: 'Water Sports', image: `${API_BASE_URL}/images/ads/6b726690-b728-42c4-bc84-b2d151131fce.jpg` },
      { id: 'fishing', name: 'Fishing', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
      { id: 'garden-tools', name: 'Garden Tools', image: `${API_BASE_URL}/images/ads/dde2bca7-cbbd-4b91-bde1-db1e25be7713.jpg` }
    ],
    hobbies: [
      { id: 'art-crafts', name: 'Art & Crafts', image: `${API_BASE_URL}/images/ads/639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg` },
      { id: 'music', name: 'Music', image: `${API_BASE_URL}/images/ads/b5e01a00-e2a7-4452-8eed-be69b79b15a4.jpg` },
      { id: 'books', name: 'Books', image: `${API_BASE_URL}/images/ads/e19f2f76-c23b-4349-82f4-465bb7b17890.jpg` },
      { id: 'board-games', name: 'Board Games', image: `${API_BASE_URL}/images/ads/6b726690-b728-42c4-bc84-b2d151131fce.jpg` },
      { id: 'collectibles', name: 'Collectibles', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
      { id: 'diy', name: 'DIY Tools', image: `${API_BASE_URL}/images/ads/dde2bca7-cbbd-4b91-bde1-db1e25be7713.jpg` }
    ],
    parents: [
      { id: 'baby-gear', name: 'Baby Gear', image: `${API_BASE_URL}/images/ads/639b3baa-3fca-4bc9-acf4-4b722e35187f.jpg` },
      { id: 'toys', name: 'Toys', image: `${API_BASE_URL}/images/ads/b5e01a00-e2a7-4452-8eed-be69b79b15a4.jpg` },
      { id: 'clothes', name: 'Kids Clothes', image: `${API_BASE_URL}/images/ads/e19f2f76-c23b-4349-82f4-465bb7b17890.jpg` },
      { id: 'strollers', name: 'Strollers', image: `${API_BASE_URL}/images/ads/6b726690-b728-42c4-bc84-b2d151131fce.jpg` },
      { id: 'safety', name: 'Safety', image: `${API_BASE_URL}/images/ads/cf53c47b-e0ee-4f5c-b495-6f15044d5ba4.jpg` },
      { id: 'maternity', name: 'Maternity', image: `${API_BASE_URL}/images/ads/dde2bca7-cbbd-4b91-bde1-db1e25be7713.jpg` }
    ]
  };

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex items-center justify-between h-16">
            {/* Logo and Search */}
            <div className="flex items-center flex-1">
              <div className="flex items-center mr-8">
                <div className="w-8 h-8 bg-orange-600 rounded-full flex items-center justify-center mr-2">
                  <span className="text-white font-bold text-sm">2</span>
                </div>
                <span className="text-xl font-bold text-gray-900">Marktplaats</span>
              </div>

              <div className="flex-1 max-w-md">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={16} />
                  <input
                    type="text"
                    placeholder="Zoek in Marktplaats"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                    disabled={apiStatus !== 'connected'}
                  />
                </div>
              </div>
            </div>

            {/* Right Navigation */}
            <div className="flex items-center space-x-6">
              <button className="text-gray-600 hover:text-gray-900">Help</button>

              <div className="relative">
                <Bell className="w-5 h-5 text-gray-600" />
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center">2</span>
              </div>

              <div className="relative">
                <MessageCircle className="w-5 h-5 text-gray-600" />
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center">4</span>
              </div>

              <button className="text-gray-600 hover:text-gray-900 font-medium">Meldingen</button>
              <button className="text-gray-600 hover:text-gray-900 font-medium">Mijn Marktplaats</button>
              <button className="bg-blue-600 text-white px-4 py-2 rounded-md font-medium hover:bg-blue-700">Plaats advertentie</button>
            </div>
          </div>
        </div>
      </header>

      {/* Category Navigation */}
      <nav className="border-b bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex items-center space-x-8 py-3">
            {categories.map((category) => {
              const Icon = category.icon;
              return (
                <button
                  key={category.id}
                  onClick={() => setActiveCategory(category.id)}
                  className={`flex items-center space-x-2 px-3 py-2 rounded-lg font-medium text-sm transition-colors ${
                    activeCategory === category.id
                      ? 'bg-green-100 text-green-800 border-b-2 border-green-600'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                  }`}
                >
                  <Icon size={20} />
                  <span>{category.name}</span>
                </button>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="relative">
        {(() => {
          const activeTheme = categories.find(cat => cat.id === activeCategory) || categories.find(cat => cat.id === 'house');
          return (
            <div
              className="h-96 bg-gradient-to-br from-amber-100 via-orange-50 to-yellow-100"
              style={{
                backgroundImage: `url(${activeTheme?.heroImage})`,
                backgroundSize: 'cover',
                backgroundPosition: 'center center',
                backgroundRepeat: 'no-repeat'
              }}
            >
              <div className="absolute inset-0 bg-black bg-opacity-40"></div>
              <div className="relative max-w-7xl mx-auto px-4 h-full flex flex-col justify-center">
                {/* Only show text overlay for non-house themes (house has text in background image) */}
                {activeCategory !== 'house' && (
                  <div className="text-white max-w-xl">
                    <h1 className="text-5xl font-bold mb-4">{activeTheme?.title}</h1>
                    <p className="text-xl mb-8">{activeTheme?.subtitle}</p>
                  </div>
                )}

                {/* Show interactive elements only for house theme */}
                {activeCategory === 'house' && (
                  <>
                    {/* HTML Pins and Buttons overlay */}

                    {/* Main CTA Button - Bekijk items in deze look */}
                    <button
                      onClick={() => setSearchQuery('living room')}
                      className="absolute bottom-1 -left-56 bg-green-600 hover:bg-green-700 text-white px-6 py-3 rounded-lg font-medium inline-flex items-center shadow-lg transition-all duration-200 hover:scale-105"
                    >
                      <Sparkles className="mr-2" size={20} />
                      Bekijk items in deze look
                    </button>

                    {/* Product Price Pins - Repositioned to match furniture */}
                    {/* Hanglamp rotan pin - Just below lamp, brought up a notch */}
                    <button
                      onClick={() => setSearchQuery('hanglamp rotan')}
                      className="absolute top-24 right-80 bg-white rounded-lg px-3 py-2 shadow-lg hover:shadow-xl transition-all duration-200 hover:scale-105 cursor-pointer"
                    >
                      <div className="flex items-center">
                        <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Hanglamp rotan</p>
                          <p className="text-sm text-gray-600">€ 35</p>
                        </div>
                      </div>
                    </button>

                    {/* Fauteuil linnen pin - Left chair area */}
                    <button
                      onClick={() => setSearchQuery('fauteuil linnen')}
                      className="absolute top-28 left-64 bg-white rounded-lg px-3 py-2 shadow-lg hover:shadow-xl transition-all duration-200 hover:scale-105 cursor-pointer"
                    >
                      <div className="flex items-center">
                        <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Fauteuil linnen</p>
                          <p className="text-sm text-gray-600">€ 45</p>
                        </div>
                      </div>
                    </button>

                    {/* Salontafel eiken pin - Coffee table area */}
                    <button
                      onClick={() => setSearchQuery('salontafel eiken')}
                      className="absolute bottom-6 right-96 bg-white rounded-lg px-3 py-2 shadow-lg hover:shadow-xl transition-all duration-200 hover:scale-105 cursor-pointer"
                    >
                      <div className="flex items-center">
                        <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Salontafel eiken</p>
                          <p className="text-sm text-gray-600">€ 50</p>
                        </div>
                      </div>
                    </button>

                    {/* Plantenpot pin - Lower on plant stem, not covering leaves */}
                    <button
                      onClick={() => setSearchQuery('plantenpot')}
                      className="absolute top-40 right-24 bg-white rounded-lg px-3 py-2 shadow-lg hover:shadow-xl transition-all duration-200 hover:scale-105 cursor-pointer"
                    >
                      <div className="flex items-center">
                        <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Plantenpot</p>
                          <p className="text-sm text-gray-600">€ 10</p>
                        </div>
                      </div>
                    </button>
                  </>
                )}
              </div>
            </div>
          );
        })()}
      </div>

      {/* Room/Style Filters - Original perfect condition for house theme */}
      {activeCategory === 'house' && (
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              <Sparkles className="text-green-600" size={20} />
              <span className="text-sm text-gray-600">3 nieuwe items passen bij jouw selectie</span>
              <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full font-medium">Nieuw</span>
            </div>
          </div>

          <div className="flex items-center space-x-4 overflow-x-auto pb-4">
            {roomFilters.map((filter) => (
              <button
                key={filter.id}
                onClick={() => {
                  setActiveRoomFilter(activeRoomFilter === filter.id ? '' : filter.id);
                  if (filter.name.toLowerCase() !== activeRoomFilter) {
                    setSearchQuery(filter.name.toLowerCase());
                  }
                }}
                className={`flex-shrink-0 flex flex-col items-center space-y-2 p-3 rounded-lg transition-colors ${
                  activeRoomFilter === filter.id
                    ? 'bg-orange-100 border-2 border-orange-500'
                    : 'bg-gray-50 hover:bg-gray-100 border-2 border-transparent'
                }`}
              >
                <div className="w-12 h-12 bg-gray-200 rounded-full flex items-center justify-center overflow-hidden">
                  <img
                    src={filter.image}
                    alt={filter.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      // Fallback to a placeholder if image fails to load
                      (e.target as HTMLImageElement).style.display = 'none';
                      (e.target as HTMLImageElement).nextElementSibling?.setAttribute('style', 'display: block');
                    }}
                  />
                  <div className="w-8 h-8 bg-gray-300 rounded-full hidden"></div>
                </div>
                <span className="text-xs font-medium text-gray-700 text-center">{filter.name}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Category-specific Filters for other themes */}
      {activeCategory !== 'house' && categoryFilters[activeCategory as keyof typeof categoryFilters] && (
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              <Sparkles className="text-green-600" size={20} />
              <span className="text-sm text-gray-600">3 nieuwe items passen bij jouw selectie</span>
              <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full font-medium">Nieuw</span>
            </div>
          </div>

          <div className="flex items-center space-x-4 overflow-x-auto pb-4">
            {categoryFilters[activeCategory as keyof typeof categoryFilters]?.map((filter) => (
              <button
                key={filter.id}
                onClick={() => {
                  setActiveRoomFilter(activeRoomFilter === filter.id ? '' : filter.id);
                  if (filter.name.toLowerCase() !== activeRoomFilter) {
                    setSearchQuery(filter.name.toLowerCase());
                  }
                }}
                className={`flex-shrink-0 flex flex-col items-center space-y-2 p-3 rounded-lg transition-colors ${
                  activeRoomFilter === filter.id
                    ? 'bg-orange-100 border-2 border-orange-500'
                    : 'bg-gray-50 hover:bg-gray-100 border-2 border-transparent'
                }`}
              >
                <div className="w-12 h-12 bg-gray-200 rounded-full flex items-center justify-center overflow-hidden">
                  <img
                    src={filter.image}
                    alt={filter.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      // Fallback to a placeholder if image fails to load
                      (e.target as HTMLImageElement).style.display = 'none';
                      (e.target as HTMLImageElement).nextElementSibling?.setAttribute('style', 'display: block');
                    }}
                  />
                  <div className="w-8 h-8 bg-gray-300 rounded-full hidden"></div>
                </div>
                <span className="text-xs font-medium text-gray-700 text-center">{filter.name}</span>
              </button>
            ))}
          </div>
        </div>
      )}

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

      {/* Voice Error Message */}
      {voiceError && (
        <div className="max-w-4xl mx-auto mb-8">
          <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4 flex items-center">
            <MicOff className="text-yellow-500 mr-3 flex-shrink-0" size={20} />
            <div>
              <p className="text-yellow-800 font-medium">Voice Search Error</p>
              <p className="text-yellow-600 text-sm">{voiceError}</p>
            </div>
            <button
              onClick={() => setVoiceError(null)}
              className="ml-auto text-yellow-400 hover:text-yellow-600 transition-colors"
              title="Dismiss"
            >
              ×
            </button>
          </div>
        </div>
      )}

      {/* Top vondsten voor jou */}
      <div className="max-w-7xl mx-auto px-4 py-8">
          {searchResults.length > 0 ? (
            <div className="mb-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-semibold text-gray-900">
                  {searchResults.length} results for "{searchQuery}"
                </h2>
                <div className="flex items-center space-x-4">
                  <span className="text-sm text-gray-600">Sorteren op</span>
                  <select className="text-sm border border-gray-300 rounded px-3 py-1">
                    <option>Nieuwste</option>
                    <option>Prijs laag naar hoog</option>
                    <option>Prijs hoog naar laag</option>
                  </select>
                  <button className="p-2 border border-gray-300 rounded">
                    <span className="sr-only">Filters</span>
                    ⚙️
                  </button>
                </div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-4">
                {searchResults.map((result, index) => (
                  <div key={result.ad.id} className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer">
                    {/* Heart icon */}
                    <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                      <Heart size={14} className="text-gray-400 hover:text-red-500" />
                    </button>

                    {/* Image Section */}
                    {result.ad.primary_image ? (
                      <div className="relative aspect-square bg-gray-100 overflow-hidden">
                        <img
                          src={`${API_BASE_URL}/images/ads/${result.ad.primary_image.filename}`}
                          alt={result.ad.primary_image.alt_text}
                          className="w-full h-full object-cover"
                          onError={(e) => {
                            (e.target as HTMLImageElement).style.display = 'none';
                          }}
                        />
                        {result.ad.condition === 'new' && (
                          <span className="absolute top-2 left-2 bg-green-600 text-white text-xs px-2 py-1 rounded font-medium">
                            Nieuw
                          </span>
                        )}
                      </div>
                    ) : (
                      <div className="aspect-square bg-gray-100 flex items-center justify-center">
                        <div className="text-gray-400 text-center">
                          <div className="w-8 h-8 mx-auto mb-1">
                            📷
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Content Section */}
                    <div className="p-3">
                      <h3 className="font-medium text-gray-900 mb-1 text-sm overflow-hidden">
                        {result.ad.title}
                      </h3>
                      <p className="text-lg font-bold text-gray-900 mb-1">
                        € {result.ad.price}
                      </p>
                      <div className="flex items-center justify-between text-xs text-gray-500">
                        <span>{result.ad.location}</span>
                        <span>2 km</span>
                      </div>
                      <div className="text-xs text-gray-400 mt-1">
                        Vandaag
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div>
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-semibold text-gray-900 flex items-center">
                  <span className="mr-2">🔥</span>
                  Top vondsten voor jou
                </h2>
                <button className="text-orange-600 hover:text-orange-700 text-sm font-medium flex items-center">
                  Toon meer
                  <span className="ml-1">→</span>
                </button>
              </div>

              {/* Default products when no search */}
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-4">
                {/* Sample product cards */}
                <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer relative">
                  <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                    <Heart size={14} className="text-gray-400 hover:text-red-500" />
                  </button>
                  <div className="relative aspect-square bg-gray-100 overflow-hidden">
                    <div className="w-full h-full bg-gradient-to-br from-orange-100 to-orange-200 flex items-center justify-center">
                      <span className="text-4xl">🪑</span>
                    </div>
                    <span className="absolute top-2 left-2 bg-green-600 text-white text-xs px-2 py-1 rounded font-medium">
                      Nieuw
                    </span>
                  </div>
                  <div className="p-3">
                    <h3 className="font-medium text-gray-900 mb-1 text-sm">Fauteuil, linnen beige</h3>
                    <p className="text-lg font-bold text-gray-900 mb-1">€ 45</p>
                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Amsterdam</span>
                      <span>2 km</span>
                    </div>
                    <div className="text-xs text-gray-400 mt-1">Vandaag</div>
                  </div>
                </div>

                <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer relative">
                  <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                    <Heart size={14} className="text-gray-400 hover:text-red-500" />
                  </button>
                  <div className="relative aspect-square bg-gray-100 overflow-hidden">
                    <div className="w-full h-full bg-gradient-to-br from-blue-100 to-blue-200 flex items-center justify-center">
                      <span className="text-4xl">🪑</span>
                    </div>
                  </div>
                  <div className="p-3">
                    <h3 className="font-medium text-gray-900 mb-1 text-sm">Eettafel massief eiken</h3>
                    <p className="text-lg font-bold text-gray-900 mb-1">€ 120</p>
                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Amsterdam</span>
                      <span>1 km</span>
                    </div>
                    <div className="text-xs text-gray-400 mt-1">Vandaag</div>
                  </div>
                </div>

                <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer relative">
                  <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                    <Heart size={14} className="text-gray-400 hover:text-red-500" />
                  </button>
                  <div className="relative aspect-square bg-gray-100 overflow-hidden">
                    <div className="w-full h-full bg-gradient-to-br from-green-100 to-green-200 flex items-center justify-center">
                      <span className="text-4xl">💡</span>
                    </div>
                  </div>
                  <div className="p-3">
                    <h3 className="font-medium text-gray-900 mb-1 text-sm">Hanglamp rotan</h3>
                    <p className="text-lg font-bold text-gray-900 mb-1">€ 35</p>
                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Amsterdam</span>
                      <span>3 km</span>
                    </div>
                    <div className="text-xs text-gray-400 mt-1">Vandaag</div>
                  </div>
                </div>

                <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer relative">
                  <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                    <Heart size={14} className="text-gray-400 hover:text-red-500" />
                  </button>
                  <div className="relative aspect-square bg-gray-100 overflow-hidden">
                    <div className="w-full h-full bg-gradient-to-br from-purple-100 to-purple-200 flex items-center justify-center">
                      <span className="text-4xl">🛏️</span>
                    </div>
                  </div>
                  <div className="p-3">
                    <h3 className="font-medium text-gray-900 mb-1 text-sm">Vloerkleed jute naturel</h3>
                    <p className="text-lg font-bold text-gray-900 mb-1">€ 25</p>
                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Amsterdam</span>
                      <span>2 km</span>
                    </div>
                    <div className="text-xs text-gray-400 mt-1">Vandaag</div>
                  </div>
                </div>

                <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer relative">
                  <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                    <Heart size={14} className="text-gray-400 hover:text-red-500" />
                  </button>
                  <div className="relative aspect-square bg-gray-100 overflow-hidden">
                    <div className="w-full h-full bg-gradient-to-br from-yellow-100 to-yellow-200 flex items-center justify-center">
                      <span className="text-4xl">🗄️</span>
                    </div>
                  </div>
                  <div className="p-3">
                    <h3 className="font-medium text-gray-900 mb-1 text-sm">Dressoir hout</h3>
                    <p className="text-lg font-bold text-gray-900 mb-1">€ 60</p>
                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Amsterdam</span>
                      <span>4 km</span>
                    </div>
                    <div className="text-xs text-gray-400 mt-1">Vandaag</div>
                  </div>
                </div>

                <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-all duration-200 cursor-pointer relative">
                  <button className="absolute top-2 right-2 z-10 p-1.5 bg-white rounded-full shadow-sm hover:shadow-md">
                    <Heart size={14} className="text-gray-400 hover:text-red-500" />
                  </button>
                  <div className="relative aspect-square bg-gray-100 overflow-hidden">
                    <div className="w-full h-full bg-gradient-to-br from-indigo-100 to-indigo-200 flex items-center justify-center">
                      <span className="text-4xl">🪴</span>
                    </div>
                  </div>
                  <div className="p-3">
                    <h3 className="font-medium text-gray-900 mb-1 text-sm">Plantenpot keramiek</h3>
                    <p className="text-lg font-bold text-gray-900 mb-1">€ 10</p>
                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Amsterdam</span>
                      <span>1 km</span>
                    </div>
                    <div className="text-xs text-gray-400 mt-1">Vandaag</div>
                  </div>
                </div>
              </div>
            </div>
          )}

        {/* API Status Display */}
        {apiStatus !== 'connected' && (
          <div className="text-center py-8">
            <div className="inline-flex items-center px-4 py-2 bg-yellow-50 border border-yellow-200 rounded-lg">
              {apiStatus === 'connecting' && (
                <>
                  <Loader2 className="animate-spin mr-2 text-yellow-600" size={16} />
                  <span className="text-yellow-700">Connecting to vector database...</span>
                </>
              )}
              {apiStatus === 'error' && (
                <>
                  <AlertCircle className="mr-2 text-red-600" size={16} />
                  <span className="text-red-700">Database connection failed</span>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;