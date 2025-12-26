import { useState, useEffect, useCallback } from "react";
import { SavedProperty } from "@/types";
import apiClient from "@/lib/api";
import { useAuth } from "./useAuth";
import { toast } from "sonner";

export function useSavedProperties() {
  const { user } = useAuth();
  const [savedProperties, setSavedProperties] = useState<SavedProperty[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchSavedProperties = useCallback(async () => {
    if (!user) return;

    setLoading(true);
    setError(null);

    try {
      const data = await apiClient.getSavedProperties();
      setSavedProperties(data.savedProperties || []);
    } catch (err: any) {
      const errorMessage = err.message || "Failed to fetch saved properties";
      setError(errorMessage);
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    fetchSavedProperties();
  }, [fetchSavedProperties]);

  const saveProperty = useCallback(
    async (propertyId: string, notes?: string) => {
      if (!user) {
        toast.error("Please sign in to save properties");
        return;
      }

      try {
        const data = await apiClient.saveProperty(propertyId, notes);
        // Backend returns the full updated list
        setSavedProperties(data.savedProperties || []);
        toast.success("Property saved successfully");
      } catch (err: any) {
        const errorMessage = err.message || "Failed to save property";
        toast.error(errorMessage);
        throw err;
      }
    },
    [user]
  );

  const removeSavedProperty = useCallback(
    async (propertyId: string) => {
      if (!user) return;

      try {
        const data = await apiClient.removeSavedProperty(propertyId);
        // Backend returns the full updated list
        setSavedProperties(data.savedProperties || []);
        toast.success("Property removed from saved");
      } catch (err: any) {
        const errorMessage = err.message || "Failed to remove property";
        toast.error(errorMessage);
        throw err;
      }
    },
    [user]
  );

  const isSaved = useCallback(
    (propertyId: string) => {
      return savedProperties.some((sp) => sp.propertyId === propertyId);
    },
    [savedProperties]
  );

  const getSavedProperty = useCallback(
    (propertyId: string) => {
      return savedProperties.find((sp) => sp.propertyId === propertyId);
    },
    [savedProperties]
  );

  return {
    savedProperties,
    loading,
    error,
    saveProperty,
    removeSavedProperty,
    isSaved,
    getSavedProperty,
    refresh: fetchSavedProperties,
  };
}
