import { Property } from "@/types";
import { Badge } from "@/components/ui/badge";
import { formatCurrency, formatBedBath } from "@/lib/formatters";
import { Home, MapPin } from "lucide-react";

interface PropertyHeaderProps {
  property: Property;
}

export function PropertyHeader({ property }: PropertyHeaderProps) {
  return (
    <div className="bg-white border-b">
      <div className="px-4 py-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <div className="flex items-center space-x-2 mb-2">
              <Badge variant={property.status === "For Sale" ? "default" : "secondary"}>
                {property.status}
              </Badge>
              <Badge variant="outline">{property.propertyType}</Badge>
            </div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              {formatCurrency(property.price, property.country)}
            </h1>
            <div className="flex items-center text-gray-600 space-x-4">
              <span className="flex items-center">
                <Home className="h-4 w-4 mr-1" />
                {formatBedBath(property.bedrooms, property.bathrooms)}
              </span>
              {property.squareFeet && property.squareFeet > 0 && (
                <span>{property.squareFeet.toLocaleString()} sq ft</span>
              )}
              {property.yearBuilt && <span>Built {property.yearBuilt}</span>}
            </div>
          </div>
        </div>
        <div className="flex items-start space-x-2 text-gray-700">
          <MapPin className="h-5 w-5 mt-0.5 flex-shrink-0" />
          <div>
            <p className="font-medium">{property.address}</p>
            <p className="text-sm text-gray-600">
              {property.city}, {property.state} {property.zipCode}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
