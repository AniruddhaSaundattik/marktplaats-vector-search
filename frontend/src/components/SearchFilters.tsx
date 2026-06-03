import React from 'react';
import { Filter, Euro, MapPin, Star, X } from 'lucide-react';
import { AdCategory, AdCondition, SearchRequest } from '../types';

interface SearchFiltersProps {
  filters: SearchRequest;
  onFiltersChange: (filters: Partial<SearchRequest>) => void;
  onClearFilters: () => void;
  isVisible: boolean;
  onToggle: () => void;
}

const categoryOptions = [
  { value: AdCategory.FURNITURE, label: 'Furniture', icon: '🪑' },
  { value: AdCategory.ELECTRONICS, label: 'Electronics', icon: '📱' },
  { value: AdCategory.CLOTHING, label: 'Clothing', icon: '👕' },
  { value: AdCategory.VEHICLES, label: 'Vehicles', icon: '🚗' },
  { value: AdCategory.TOYS_GAMES, label: 'Toys & Games', icon: '🎮' },
  { value: AdCategory.BOOKS_MEDIA, label: 'Books & Media', icon: '📚' },
  { value: AdCategory.HOME_GARDEN, label: 'Home & Garden', icon: '🏡' },
  { value: AdCategory.SPORTS, label: 'Sports', icon: '⚽' },
  { value: AdCategory.OTHER, label: 'Other', icon: '📦' },
];

const conditionOptions = [
  { value: AdCondition.NEW, label: 'New', color: 'bg-green-100 text-green-800' },
  { value: AdCondition.AS_NEW, label: 'As New', color: 'bg-blue-100 text-blue-800' },
  { value: AdCondition.GOOD, label: 'Good', color: 'bg-yellow-100 text-yellow-800' },
  { value: AdCondition.REASONABLE, label: 'Reasonable', color: 'bg-orange-100 text-orange-800' },
  { value: AdCondition.MODERATE, label: 'Moderate', color: 'bg-red-100 text-red-800' },
];

const popularLocations = [
  'Amsterdam', 'Rotterdam', 'The Hague', 'Utrecht', 'Eindhoven',
  'Tilburg', 'Groningen', 'Almere', 'Breda', 'Nijmegen'
];

const SearchFilters: React.FC<SearchFiltersProps> = ({
  filters,
  onFiltersChange,
  onClearFilters,
  isVisible,
  onToggle,
}) => {
  const hasActiveFilters = filters.category || filters.condition ||
    filters.min_price || filters.max_price || filters.location;

  return (
    <div className="w-full">
      {/* Filter Toggle Button */}
      <div className="flex items-center justify-between mb-6">
        <button
          onClick={onToggle}
          className="flex items-center space-x-2 btn-secondary"
        >
          <Filter size={18} />
          <span>Filters</span>
          {hasActiveFilters && (
            <span className="w-2 h-2 bg-marktplaats-500 rounded-full"></span>
          )}
        </button>

        {hasActiveFilters && (
          <button
            onClick={onClearFilters}
            className="flex items-center space-x-2 text-gray-500 hover:text-gray-700 text-sm"
          >
            <X size={16} />
            <span>Clear all</span>
          </button>
        )}
      </div>

      {/* Filters Panel */}
      <div className={`transition-all duration-300 ${
        isVisible ? 'max-h-screen opacity-100' : 'max-h-0 opacity-0 overflow-hidden'
      }`}>
        <div className="bg-white rounded-xl shadow-lg border border-gray-100 p-6 mb-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

            {/* Category Filter */}
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-3">Category</h3>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-1 gap-2">
                {categoryOptions.map((category) => (
                  <button
                    key={category.value}
                    onClick={() =>
                      onFiltersChange({
                        category: filters.category === category.value ? undefined : category.value,
                      })
                    }
                    className={`flex items-center space-x-2 p-2 rounded-lg text-sm transition-colors ${
                      filters.category === category.value
                        ? 'bg-marktplaats-100 text-marktplaats-700 border border-marktplaats-300'
                        : 'bg-gray-50 text-gray-600 hover:bg-gray-100 border border-transparent'
                    }`}
                  >
                    <span>{category.icon}</span>
                    <span>{category.label}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Price Filter */}
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                <Euro size={16} className="mr-1" />
                Price Range
              </h3>
              <div className="space-y-3">
                <div>
                  <label className="block text-xs text-gray-500 mb-1">Min Price</label>
                  <input
                    type="number"
                    placeholder="€ 0"
                    value={filters.min_price || ''}
                    onChange={(e) =>
                      onFiltersChange({
                        min_price: e.target.value ? Number(e.target.value) : undefined,
                      })
                    }
                    className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-marktplaats-200 focus:border-marktplaats-500"
                  />
                </div>
                <div>
                  <label className="block text-xs text-gray-500 mb-1">Max Price</label>
                  <input
                    type="number"
                    placeholder="€ 1000"
                    value={filters.max_price || ''}
                    onChange={(e) =>
                      onFiltersChange({
                        max_price: e.target.value ? Number(e.target.value) : undefined,
                      })
                    }
                    className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-marktplaats-200 focus:border-marktplaats-500"
                  />
                </div>

                {/* Quick Price Buttons */}
                <div className="flex flex-wrap gap-2 mt-2">
                  {[50, 100, 250, 500, 1000].map((price) => (
                    <button
                      key={price}
                      onClick={() => onFiltersChange({ max_price: price })}
                      className="text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded-full hover:bg-gray-200 transition-colors"
                    >
                      €{price}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Location & Condition */}
            <div className="space-y-4">
              {/* Location Filter */}
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                  <MapPin size={16} className="mr-1" />
                  Location
                </h3>
                <input
                  type="text"
                  placeholder="Enter city..."
                  value={filters.location || ''}
                  onChange={(e) =>
                    onFiltersChange({ location: e.target.value || undefined })
                  }
                  className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-marktplaats-200 focus:border-marktplaats-500 mb-2"
                />
                <div className="flex flex-wrap gap-2">
                  {popularLocations.slice(0, 5).map((location) => (
                    <button
                      key={location}
                      onClick={() => onFiltersChange({ location })}
                      className={`text-xs px-2 py-1 rounded-full transition-colors ${
                        filters.location === location
                          ? 'bg-marktplaats-100 text-marktplaats-700'
                          : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                      }`}
                    >
                      {location}
                    </button>
                  ))}
                </div>
              </div>

              {/* Condition Filter */}
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                  <Star size={16} className="mr-1" />
                  Condition
                </h3>
                <div className="space-y-2">
                  {conditionOptions.map((condition) => (
                    <button
                      key={condition.value}
                      onClick={() =>
                        onFiltersChange({
                          condition: filters.condition === condition.value ? undefined : condition.value,
                        })
                      }
                      className={`block w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                        filters.condition === condition.value
                          ? 'bg-marktplaats-100 text-marktplaats-700 border border-marktplaats-300'
                          : 'bg-gray-50 text-gray-600 hover:bg-gray-100 border border-transparent'
                      }`}
                    >
                      <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium mr-2 ${condition.color}`}>
                        {condition.label}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SearchFilters;