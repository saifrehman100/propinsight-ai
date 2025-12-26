"use client";

import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useSavedProperties } from "@/hooks/useSavedProperties";
import { formatCurrency, formatBedBath } from "@/lib/formatters";
import { Heart, MapPin, Trash2 } from "lucide-react";

export function SavedProperties() {
  const { savedProperties, loading, removeSavedProperty } = useSavedProperties();

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Saved Properties</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-32 w-full" />
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  if (savedProperties.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Saved Properties</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-12">
            <Heart className="h-12 w-12 mx-auto text-gray-300 mb-4" />
            <p className="text-gray-600 mb-4">No saved properties yet</p>
            <Button asChild>
              <Link href="/">Search Properties</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Saved Properties ({savedProperties.length})</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {savedProperties.map((saved) => (
            <div
              key={saved.id}
              className="border rounded-lg p-4 hover:shadow-md transition-shadow"
            >
              <div className="flex justify-between items-start mb-3">
                <div className="flex-1">
                  <Link
                    href={`/property/${saved.property.id}`}
                    className="text-lg font-semibold text-gray-900 hover:text-primary"
                  >
                    {formatCurrency(saved.property.price, saved.property.country)}
                  </Link>
                  <div className="flex items-center space-x-2 mt-1">
                    <Badge variant="outline">{saved.property.status}</Badge>
                    <span className="text-sm text-gray-600">
                      {formatBedBath(saved.property.bedrooms, saved.property.bathrooms)}
                    </span>
                    {saved.property.squareFeet && saved.property.squareFeet > 0 && (
                      <span className="text-sm text-gray-600">
                        {saved.property.squareFeet.toLocaleString()} sq ft
                      </span>
                    )}
                  </div>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => removeSavedProperty(saved.propertyId)}
                >
                  <Trash2 className="h-4 w-4 text-red-600" />
                </Button>
              </div>

              <div className="flex items-start space-x-2 text-sm text-gray-600">
                <MapPin className="h-4 w-4 mt-0.5 flex-shrink-0" />
                <span>
                  {saved.property.address}, {saved.property.city}, {saved.property.state}
                </span>
              </div>

              {saved.notes && (
                <p className="mt-2 text-sm text-gray-600 italic">{saved.notes}</p>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
