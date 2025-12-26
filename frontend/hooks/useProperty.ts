import { useState, useEffect, useCallback } from "react";
import { Property } from "@/types";
import apiClient from "@/lib/api";
import { usePropertyStore } from "@/stores/propertyStore";

export function useProperty(propertyId?: string) {
  const {
    currentProperty,
    loading: storeLoading,
    error: storeError,
    setCurrentProperty,
    fetchProperty: storeFetchProperty,
    clearError,
  } = usePropertyStore();

  const [property, setProperty] = useState<Property | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchProperty = useCallback(
    async (id: string) => {
      setLoading(true);
      setError(null);
      try {
        await storeFetchProperty(id);
      } catch (err: any) {
        setError(err.message || "Failed to fetch property");
      } finally {
        setLoading(false);
      }
    },
    [storeFetchProperty]
  );

  useEffect(() => {
    if (propertyId) {
      fetchProperty(propertyId);
    }
  }, [propertyId, fetchProperty]);

  useEffect(() => {
    if (currentProperty) {
      setProperty(currentProperty);
    }
  }, [currentProperty]);

  useEffect(() => {
    if (storeError) {
      setError(storeError);
    }
  }, [storeError]);

  return {
    property,
    loading: loading || storeLoading,
    error,
    fetchProperty,
    clearError: () => {
      setError(null);
      clearError();
    },
  };
}
