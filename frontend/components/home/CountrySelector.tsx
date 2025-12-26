"use client";

import { Card, CardContent } from "@/components/ui/card";
import { COUNTRIES } from "@/lib/constants";
import { useCountryStore } from "@/stores/countryStore";
import { Country } from "@/types";
import { cn } from "@/lib/utils";

export function CountrySelector() {
  const { selectedCountry, setCountry } = useCountryStore();

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {COUNTRIES.map((country) => (
        <Card
          key={country.code}
          className={cn(
            "cursor-pointer transition-all hover:shadow-lg",
            selectedCountry === country.code
              ? "ring-2 ring-primary bg-blue-50"
              : "hover:shadow-md"
          )}
          onClick={() => setCountry(country.code as Country)}
        >
          <CardContent className="p-6 text-center">
            <div className="text-4xl mb-2">{country.flag}</div>
            <h3 className="text-lg font-semibold text-gray-900">{country.name}</h3>
            <p className="text-sm text-gray-600 mt-1">
              Search properties in {country.name}
            </p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
