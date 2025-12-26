import { create } from "zustand";
import { Property } from "@/types";
import apiClient from "@/lib/api";

interface PropertyState {
  currentProperty: Property | null;
  properties: Property[];
  loading: boolean;
  error: string | null;
  setCurrentProperty: (property: Property | null) => void;
  fetchProperty: (propertyId: string) => Promise<void>;
  addProperty: (property: Property) => void;
  clearError: () => void;
  reset: () => void;
}

export const usePropertyStore = create<PropertyState>((set, get) => ({
  currentProperty: null,
  properties: [],
  loading: false,
  error: null,

  setCurrentProperty: (property) => {
    set({ currentProperty: property, error: null });
  },

  fetchProperty: async (propertyId: string) => {
    set({ loading: true, error: null });
    try {
      const data = await apiClient.getProperty(propertyId);
      set({
        currentProperty: data.property,
        loading: false,
      });

      // Add to properties list if not already there
      const { properties } = get();
      const exists = properties.some((p) => p.id === data.property.id);
      if (!exists) {
        set({ properties: [...properties, data.property] });
      }

      // Track this property as recently viewed
      try {
        await apiClient.addSearchHistory(
          data.property.address,
          data.property.country,
          propertyId
        );
      } catch (err) {
        // Silently fail - tracking recent views is not critical
        console.error("Failed to track recent property:", err);
      }
    } catch (error: any) {
      set({
        error: error.message || "Failed to fetch property",
        loading: false,
      });
    }
  },

  addProperty: (property) => {
    const { properties } = get();
    const exists = properties.some((p) => p.id === property.id);
    if (!exists) {
      set({ properties: [...properties, property] });
    }
  },

  clearError: () => {
    set({ error: null });
  },

  reset: () => {
    set({
      currentProperty: null,
      properties: [],
      loading: false,
      error: null,
    });
  },
}));
