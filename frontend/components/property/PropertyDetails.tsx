import { Property } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface PropertyDetailsProps {
  property: Property;
}

export function PropertyDetails({ property }: PropertyDetailsProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Property Details</CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        <div>
          <h3 className="font-semibold text-gray-900 mb-3">Description</h3>
          <p className="text-gray-700 leading-relaxed">{property.description}</p>
        </div>

        <div>
          <h3 className="font-semibold text-gray-900 mb-3">Key Facts</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {property.bedrooms && (
              <div>
                <p className="text-sm text-gray-600">Bedrooms</p>
                <p className="font-semibold text-gray-900">{property.bedrooms}</p>
              </div>
            )}
            {property.bathrooms && (
              <div>
                <p className="text-sm text-gray-600">Bathrooms</p>
                <p className="font-semibold text-gray-900">{property.bathrooms}</p>
              </div>
            )}
            {property.squareFeet && (
              <div>
                <p className="text-sm text-gray-600">Square Feet</p>
                <p className="font-semibold text-gray-900">{property.squareFeet.toLocaleString()}</p>
              </div>
            )}
            {property.yearBuilt && (
              <div>
                <p className="text-sm text-gray-600">Year Built</p>
                <p className="font-semibold text-gray-900">{property.yearBuilt}</p>
              </div>
            )}
            {property.lotSize && (
              <div>
                <p className="text-sm text-gray-600">Lot Size</p>
                <p className="font-semibold text-gray-900">{property.lotSize} acres</p>
              </div>
            )}
            {property.propertyType && (
              <div>
                <p className="text-sm text-gray-600">Property Type</p>
                <p className="font-semibold text-gray-900">{property.propertyType}</p>
              </div>
            )}
          </div>
        </div>

        {property.features && property.features.length > 0 && (
          <div>
            <h3 className="font-semibold text-gray-900 mb-3">Features</h3>
            <div className="flex flex-wrap gap-2">
              {property.features.map((feature, index) => (
                <Badge key={index} variant="secondary">
                  {feature}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
