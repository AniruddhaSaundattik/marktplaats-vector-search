import React from 'react';
import { Heart, MapPin, Clock, Star, Tag, User } from 'lucide-react';
import { SearchResult, AdCategory } from '../types';

interface AdCardProps {
  searchResult: SearchResult;
  onLike?: (adId: string) => void;
  isLiked?: boolean;
}

const categoryIcons: Record<AdCategory, string> = {
  [AdCategory.FURNITURE]: '🪑',
  [AdCategory.ELECTRONICS]: '📱',
  [AdCategory.CLOTHING]: '👕',
  [AdCategory.VEHICLES]: '🚗',
  [AdCategory.TOYS_GAMES]: '🎮',
  [AdCategory.BOOKS_MEDIA]: '📚',
  [AdCategory.HOME_GARDEN]: '🏡',
  [AdCategory.SPORTS]: '⚽',
  [AdCategory.OTHER]: '📦',
};

const conditionColors = {
  new: 'bg-green-100 text-green-800',
  as_new: 'bg-blue-100 text-blue-800',
  good: 'bg-yellow-100 text-yellow-800',
  reasonable: 'bg-orange-100 text-orange-800',
  moderate: 'bg-red-100 text-red-800',
};

const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('nl-NL', {
    style: 'currency',
    currency: 'EUR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(price);
};

const formatDate = (dateString: string): string => {
  const date = new Date(dateString);
  const now = new Date();
  const diffTime = Math.abs(now.getTime() - date.getTime());
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

  if (diffDays === 1) return 'Today';
  if (diffDays === 2) return 'Yesterday';
  if (diffDays <= 7) return `${diffDays - 1} days ago`;
  return date.toLocaleDateString('nl-NL');
};

const AdCard: React.FC<AdCardProps> = ({ searchResult, onLike, isLiked = false }) => {
  const { ad, similarity_score, matched_fields } = searchResult;

  const handleLikeClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (onLike) {
      onLike(ad.id);
    }
  };

  return (
    <div className="search-card p-6 hover:scale-[1.02] cursor-pointer group animate-slide-up">
      {/* Header with category icon and like button */}
      <div className="flex justify-between items-start mb-4">
        <div className="flex items-center space-x-2">
          <span className="text-2xl">{categoryIcons[ad.category]}</span>
          <span className="text-sm text-gray-500 capitalize">
            {ad.category.replace('_', ' ')}
          </span>
        </div>

        <button
          onClick={handleLikeClick}
          className={`p-2 rounded-full transition-all ${
            isLiked
              ? 'bg-red-100 text-red-600'
              : 'bg-gray-100 text-gray-400 hover:bg-gray-200 hover:text-gray-600'
          }`}
        >
          <Heart
            size={18}
            fill={isLiked ? 'currentColor' : 'none'}
            className="transition-transform group-hover:scale-110"
          />
        </button>
      </div>

      {/* Title and Price */}
      <div className="mb-3">
        <h3 className="text-xl font-semibold text-gray-900 mb-2 line-clamp-2 group-hover:text-marktplaats-600 transition-colors">
          {ad.title}
        </h3>
        <p className="text-3xl font-bold text-marktplaats-600">
          {formatPrice(ad.price)}
        </p>
      </div>

      {/* Description */}
      <p className="text-gray-600 text-sm mb-4 line-clamp-3">
        {ad.description}
      </p>

      {/* Condition Badge */}
      <div className="mb-4">
        <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium ${conditionColors[ad.condition]}`}>
          {ad.condition.replace('_', ' ')}
        </span>
      </div>

      {/* Tags */}
      {ad.tags.length > 0 && (
        <div className="mb-4">
          <div className="flex flex-wrap gap-2">
            {ad.tags.slice(0, 4).map((tag, index) => (
              <span
                key={index}
                className="inline-flex items-center px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded-full"
              >
                <Tag size={10} className="mr-1" />
                {tag}
              </span>
            ))}
            {ad.tags.length > 4 && (
              <span className="text-xs text-gray-500">
                +{ad.tags.length - 4} more
              </span>
            )}
          </div>
        </div>
      )}

      {/* Style Tags */}
      {ad.style_tags.length > 0 && (
        <div className="mb-4">
          <div className="flex flex-wrap gap-2">
            {ad.style_tags.slice(0, 3).map((style, index) => (
              <span
                key={index}
                className="inline-block px-2 py-1 bg-purple-100 text-purple-700 text-xs rounded-full font-medium"
              >
                {style}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Location and Date */}
      <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
        <div className="flex items-center space-x-1">
          <MapPin size={14} />
          <span>{ad.location}</span>
        </div>
        <div className="flex items-center space-x-1">
          <Clock size={14} />
          <span>{formatDate(ad.date_posted)}</span>
        </div>
      </div>

      {/* Seller Info */}
      <div className="flex items-center space-x-2 text-sm text-gray-600 mb-4">
        <User size={14} />
        <span>{ad.seller_name}</span>
        {ad.brand && (
          <>
            <span>•</span>
            <span className="font-medium">{ad.brand}</span>
          </>
        )}
      </div>

      {/* Match Info */}
      <div className="border-t pt-4 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Star size={14} className="text-yellow-500" />
          <span className="text-sm text-gray-600">
            Match: {Math.round(similarity_score * 100)}%
          </span>
        </div>

        <div className="text-xs text-gray-500">
          Matched: {matched_fields.slice(0, 2).join(', ')}
          {matched_fields.length > 2 && ` +${matched_fields.length - 2}`}
        </div>
      </div>

      {/* Hover Overlay */}
      <div className="absolute inset-0 bg-marktplaats-500 bg-opacity-0 group-hover:bg-opacity-5 rounded-xl transition-all duration-300 pointer-events-none" />
    </div>
  );
};

export default AdCard;