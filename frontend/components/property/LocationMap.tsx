import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MapPin } from "lucide-react";

interface LocationMapProps {
  latitude: number | null;
  longitude: number | null;
  address: string;
}

export function LocationMap({ latitude, longitude, address }: LocationMapProps) {
  const hasCoordinates = latitude != null && longitude != null;
  const mapUrl = hasCoordinates
    ? `https://www.google.com/maps/embed/v1/place?key=YOUR_GOOGLE_MAPS_API_KEY&q=${latitude},${longitude}`
    : `https://www.google.com/maps/embed/v1/place?key=YOUR_GOOGLE_MAPS_API_KEY&q=${encodeURIComponent(address)}`;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <MapPin className="h-5 w-5 mr-2" />
          Location
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="w-full h-64 bg-gray-200 rounded-lg flex items-center justify-center">
          <div className="text-center text-gray-600">
            <MapPin className="h-12 w-12 mx-auto mb-2" />
            <p className="font-semibold">{address}</p>
            {hasCoordinates ? (
              <p className="text-sm mt-1">
                Coordinates: {latitude.toFixed(6)}, {longitude.toFixed(6)}
              </p>
            ) : (
              <p className="text-sm mt-1 text-gray-500">
                Coordinates not available
              </p>
            )}
            <p className="text-xs text-gray-500 mt-2">
              Map integration requires Google Maps API key
            </p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
