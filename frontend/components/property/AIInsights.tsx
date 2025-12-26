import { Property } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Sparkles, TrendingUp, AlertCircle } from "lucide-react";

interface AIInsightsProps {
  property: Property;
}

export function AIInsights({ property }: AIInsightsProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Sparkles className="h-5 w-5 mr-2 text-purple-600" />
          AI Insights
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {property.marketValue && (
          <div className="p-4 bg-blue-50 rounded-lg">
            <div className="flex items-start justify-between mb-2">
              <p className="text-sm font-medium text-gray-700">Estimated Value</p>
              <Badge variant="secondary">AI Estimated</Badge>
            </div>
            <p className="text-2xl font-bold text-gray-900">
              ${property.marketValue.toLocaleString()}
            </p>
            {property.price && (
              <p className="text-sm text-gray-600 mt-1">
                {property.marketValue > property.price ? (
                  <span className="text-green-600">
                    ${(property.marketValue - property.price).toLocaleString()} above asking
                  </span>
                ) : (
                  <span className="text-red-600">
                    ${(property.price - property.marketValue).toLocaleString()} below asking
                  </span>
                )}
              </p>
            )}
          </div>
        )}

        <div className="space-y-3">
          <div className="flex items-start space-x-3">
            <TrendingUp className="h-5 w-5 text-green-600 mt-0.5" />
            <div>
              <p className="font-medium text-gray-900">Market Trend</p>
              <p className="text-sm text-gray-600">
                Property values in this area have increased by 5.2% over the last year
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <AlertCircle className="h-5 w-5 text-blue-600 mt-0.5" />
            <div>
              <p className="font-medium text-gray-900">Investment Potential</p>
              <p className="text-sm text-gray-600">
                Strong rental demand in this neighborhood with average yields of 4.5%
              </p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
