import axios, { AxiosInstance, AxiosError } from "axios";
import { ApiResponse, ApiError } from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      timeout: 30000,
      headers: {
        "Content-Type": "application/json",
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        // Add auth token if available
        if (typeof window !== "undefined") {
          const token = localStorage.getItem("auth_token");
          if (token) {
            config.headers.Authorization = `Bearer ${token}`;
          }
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ApiError>) => {
        const apiError: ApiError = {
          message: error.response?.data?.message || error.message || "An error occurred",
          code: error.response?.data?.code || error.code || "UNKNOWN_ERROR",
          details: error.response?.data?.details,
        };

        // Handle specific error codes
        if (error.response?.status === 401) {
          // Unauthorized - clear auth and redirect to login
          if (typeof window !== "undefined") {
            localStorage.removeItem("auth_token");
            window.location.href = "/login";
          }
        }

        return Promise.reject(apiError);
      }
    );
  }

  // Search endpoints
  async searchAddress(address: string, country: string) {
    const response = await this.client.post("/api/v1/properties/search", {
      address,
      country,
    });
    return response.data;
  }

  async getSearchSuggestions(query: string, country: string) {
    const response = await this.client.get("/api/v1/search/suggestions", {
      params: { query, country },
    });
    return response.data;
  }

  // Property endpoints
  async getProperty(propertyId: string) {
    const response = await this.client.get(`/api/v1/properties/${propertyId}`);
    return response.data;
  }

  async getPropertyDetails(address: string, country: string) {
    const response = await this.client.post("/api/v1/properties/search", {
      address,
      country,
    });
    return response.data;
  }

  async getComparables(propertyId: string) {
    const response = await this.client.post(`/api/v1/properties/${propertyId}/comparables`, {});
    return response.data;
  }

  async getPriceHistory(propertyId: string) {
    const response = await this.client.get(`/api/v1/properties/${propertyId}/price-history`);
    return response.data;
  }

  // Chat endpoints
  async sendChatMessage(propertyId: string, message: string, images?: string[]) {
    const response = await this.client.post("/api/v1/chat/message", {
      property_id: propertyId,
      message,
      images,
    });
    return response.data;
  }

  async getChatHistory(propertyId: string) {
    try {
      const response = await this.client.get(`/api/v1/chat/conversations/${propertyId}`);
      const conversation = response.data.conversation;

      // Transform backend message format to frontend format
      const messages = (conversation.messages || []).map((msg: any) => ({
        id: msg.id,
        role: msg.role,
        content: msg.content,
        timestamp: msg.timestamp,
        images: msg.images || [],
      }));

      return {
        messages,
        createdAt: conversation.created_at,
        updatedAt: conversation.updated_at,
      };
    } catch (error: any) {
      // 404 is expected for new conversations, return empty
      if (error.response?.status === 404 || error.code === 'ERR_BAD_REQUEST') {
        return { messages: [], createdAt: new Date().toISOString(), updatedAt: new Date().toISOString() };
      }
      throw error;
    }
  }

  async analyzeImage(propertyId: string, imageUrl: string, question: string) {
    const response = await this.client.post("/api/v1/images/analyze", {
      property_id: propertyId,
      image_url: imageUrl,
      question,
    });
    return response.data;
  }

  // AI Insights endpoints
  async getInsights(propertyId: string) {
    const response = await this.client.post(`/api/v1/properties/${propertyId}/analyze`, {});
    return response.data;
  }

  async generateValuation(propertyId: string) {
    const response = await this.client.post(`/api/v1/properties/${propertyId}/analyze`, {});
    return response.data;
  }

  // User endpoints
  async getUserProfile() {
    const response = await this.client.get("/api/v1/users/me");
    return response.data;
  }

  async updateUserProfile(data: any) {
    const response = await this.client.patch("/api/v1/users/me", data);
    return response.data;
  }

  async updateUserPreferences(preferences: any) {
    const response = await this.client.patch("/api/v1/users/me/preferences", preferences);
    return response.data;
  }

  // Saved properties endpoints (using user favorites)
  async getSavedProperties() {
    const response = await this.client.get("/api/v1/users/me/favorites");
    return response.data;
  }

  async saveProperty(propertyId: string, notes?: string) {
    const response = await this.client.post("/api/v1/users/me/favorites", {
      property_id: propertyId,
      is_favorite: true,
      notes,
    });
    return response.data;
  }

  async removeSavedProperty(propertyId: string) {
    const response = await this.client.post("/api/v1/users/me/favorites", {
      property_id: propertyId,
      is_favorite: false,
    });
    return response.data;
  }

  async updateSavedProperty(savedPropertyId: string, data: any) {
    const response = await this.client.patch(`/api/v1/users/me/favorites/${savedPropertyId}`, data);
    return response.data;
  }

  // Price alerts endpoints (placeholder - not implemented in backend yet)
  async getPriceAlerts() {
    const response = await this.client.get("/api/v1/users/me/alerts");
    return response.data;
  }

  async createPriceAlert(propertyId: string, alertData: any) {
    const response = await this.client.post("/api/v1/users/me/alerts", {
      property_id: propertyId,
      ...alertData,
    });
    return response.data;
  }

  async deletePriceAlert(alertId: string) {
    const response = await this.client.delete(`/api/v1/users/me/alerts/${alertId}`);
    return response.data;
  }

  // Search history endpoints
  async getSearchHistory() {
    const response = await this.client.get("/api/v1/users/me/recent");
    return response.data;
  }

  async addSearchHistory(address: string, country: string, propertyId?: string) {
    const response = await this.client.post("/api/v1/users/me/recent", {
      address,
      country,
      property_id: propertyId,
    });
    return response.data;
  }

  async clearSearchHistory() {
    const response = await this.client.delete("/api/v1/users/me/recent");
    return response.data;
  }
}

export const apiClient = new ApiClient();
export default apiClient;
