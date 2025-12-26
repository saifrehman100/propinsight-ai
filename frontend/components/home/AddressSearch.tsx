"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { useCountryStore } from "@/stores/countryStore";
import { Search, Loader2 } from "lucide-react";
import { toast } from "sonner";
import apiClient from "@/lib/api";

export function AddressSearch() {
  const router = useRouter();
  const { selectedCountry } = useCountryStore();
  const [address, setAddress] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!address.trim()) {
      toast.error("Please enter an address");
      return;
    }

    if (!selectedCountry) {
      toast.error("Please select a country first");
      return;
    }

    setLoading(true);

    try {
      const data = await apiClient.getPropertyDetails(address, selectedCountry);

      if (data.property && data.property.id) {
        router.push(`/property/${data.property.id}`);
      } else {
        toast.error("Property not found. Please try a different address.");
      }
    } catch (error: any) {
      toast.error(error.message || "Failed to search for property");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <CardContent className="p-6">
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
            <Input
              type="text"
              placeholder={
                selectedCountry === "US"
                  ? "e.g., 123 Main St, New York, NY 10001"
                  : selectedCountry === "CA"
                  ? "e.g., 123 Main St, Toronto, ON M5H 2N2"
                  : "Enter property address..."
              }
              value={address}
              onChange={(e) => setAddress(e.target.value)}
              className="pl-10 h-12 text-lg"
              disabled={loading}
            />
          </div>
          <Button
            type="submit"
            size="lg"
            className="h-12 px-8"
            disabled={loading || !selectedCountry}
          >
            {loading ? (
              <>
                <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                Searching...
              </>
            ) : (
              <>
                <Search className="mr-2 h-5 w-5" />
                Search Property
              </>
            )}
          </Button>
        </form>
        <p className="text-sm text-gray-500 mt-2">
          {selectedCountry === "US" && "Format: Street, City, State ZIP (e.g., 123 Main St, New York, NY 10001)"}
          {selectedCountry === "CA" && "Format: Street, City, Province Postal (e.g., 123 Main St, Toronto, ON M5H 2N2)"}
          {!selectedCountry && "Please select a country above"}
        </p>
      </CardContent>
    </Card>
  );
}
