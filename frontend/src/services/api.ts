import axios from 'axios';
import { SearchRequest, SearchResult, MarktplaatsAd } from '../types';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

export class MarktplaatsApiService {
  static async search(searchRequest: SearchRequest): Promise<SearchResult[]> {
    try {
      const response = await api.post('/search', searchRequest);
      return response.data;
    } catch (error) {
      console.error('Search error:', error);
      throw new Error('Failed to search ads');
    }
  }

  static async searchWithGet(
    query: string,
    filters: {
      category?: string;
      max_price?: number;
      min_price?: number;
      location?: string;
      condition?: string;
      limit?: number;
    } = {}
  ): Promise<SearchResult[]> {
    try {
      const params = new URLSearchParams({ query });

      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key, value.toString());
        }
      });

      const response = await api.get(`/search?${params.toString()}`);
      return response.data;
    } catch (error) {
      console.error('Search error:', error);
      throw new Error('Failed to search ads');
    }
  }

  static async addAd(ad: MarktplaatsAd): Promise<{ message: string; ad_id: string }> {
    try {
      const response = await api.post('/ads', ad);
      return response.data;
    } catch (error) {
      console.error('Add ad error:', error);
      throw new Error('Failed to add ad');
    }
  }

  static async getStats(): Promise<{
    total_ads: number;
    categories: Record<string, number>;
    conditions: Record<string, number>;
    embedding_model: number;
  }> {
    try {
      const response = await api.get('/stats');
      return response.data;
    } catch (error) {
      console.error('Stats error:', error);
      throw new Error('Failed to get stats');
    }
  }

  static async deleteAd(adId: string): Promise<{ message: string }> {
    try {
      const response = await api.delete(`/ads/${adId}`);
      return response.data;
    } catch (error) {
      console.error('Delete ad error:', error);
      throw new Error('Failed to delete ad');
    }
  }

  static async healthCheck(): Promise<{
    message: string;
    status: string;
    database_initialized: boolean;
  }> {
    try {
      const response = await api.get('/');
      return response.data;
    } catch (error) {
      console.error('Health check error:', error);
      throw new Error('Failed to connect to API');
    }
  }
}

export default MarktplaatsApiService;