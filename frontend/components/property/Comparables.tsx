import { Comparable } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatCurrency, formatBedBath, formatDistance } from "@/lib/formatters";
import { Badge } from "@/components/ui/badge";

interface ComparablesProps {
  comparables: Comparable[];
}

export function Comparables({ comparables }: ComparablesProps) {
  if (!comparables || comparables.length === 0) {
    return null;
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Comparable Properties</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {comparables.map((comp) => (
            <div
              key={comp.id}
              className="border rounded-lg p-4 hover:shadow-md transition-shadow"
            >
              <div className="flex justify-between items-start mb-2">
                <div className="flex-1">
                  <p className="font-semibold text-gray-900">{comp.address}</p>
                  <p className="text-sm text-gray-600">
                    {formatBedBath(comp.bedrooms, comp.bathrooms)}
                    {comp.squareFeet && comp.squareFeet > 0 && (
                      <> • {comp.squareFeet.toLocaleString()} sq ft</>
                    )}
                  </p>
                </div>
                <Badge variant="outline">{formatDistance(comp.distance)} away</Badge>
              </div>
              <div className="flex justify-between items-center">
                <p className="text-lg font-bold text-gray-900">
                  {formatCurrency(comp.price, "US")}
                </p>
                {comp.similarity && (
                  <p className="text-sm text-gray-600">
                    {(comp.similarity * 100).toFixed(0)}% similar
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
