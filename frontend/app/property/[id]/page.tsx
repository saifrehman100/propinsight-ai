"use client";

import { useEffect } from "react";
import { useParams } from "next/navigation";
import { Navbar } from "@/components/layout/Navbar";
import { Footer } from "@/components/layout/Footer";
import { PropertyHeader } from "@/components/property/PropertyHeader";
import { PropertyGallery } from "@/components/property/PropertyGallery";
import { PropertyDetails } from "@/components/property/PropertyDetails";
import { PriceHistory } from "@/components/property/PriceHistory";
import { Comparables } from "@/components/property/Comparables";
import { LocationMap } from "@/components/property/LocationMap";
import { AIInsights } from "@/components/property/AIInsights";
import { PropertyActions } from "@/components/property/PropertyActions";
import { MortgageCalculator } from "@/components/property/MortgageCalculator";
import { ChatWindow } from "@/components/chat/ChatWindow";
import { Skeleton } from "@/components/ui/skeleton";
import { useProperty } from "@/hooks/useProperty";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle } from "lucide-react";

export default function PropertyPage() {
  const params = useParams();
  const propertyId = params.id as string;
  const { property, loading, error, fetchProperty } = useProperty();

  useEffect(() => {
    if (propertyId) {
      fetchProperty(propertyId);
    }
  }, [propertyId, fetchProperty]);

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col">
        <Navbar />
        <main className="flex-1 py-8 px-4 sm:px-6 lg:px-8">
          <div className="max-w-7xl mx-auto space-y-6">
            <Skeleton className="h-64 w-full" />
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <Skeleton className="h-96 w-full" />
                <Skeleton className="h-64 w-full" />
              </div>
              <div className="space-y-6">
                <Skeleton className="h-48 w-full" />
                <Skeleton className="h-48 w-full" />
              </div>
            </div>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  if (error || !property) {
    return (
      <div className="min-h-screen flex flex-col">
        <Navbar />
        <main className="flex-1 py-8 px-4 sm:px-6 lg:px-8">
          <div className="max-w-4xl mx-auto">
            <Alert variant="destructive">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                {error || "Property not found. Please try searching again."}
              </AlertDescription>
            </Alert>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1 py-8 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto space-y-6">
          <PropertyHeader property={property} />

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Content */}
            <div className="lg:col-span-2 space-y-6">
              <PropertyGallery images={property.images} />
              <PropertyDetails property={property} />
              <PriceHistory priceHistory={property.priceHistory} />
              <Comparables comparables={property.comparables} />
              <LocationMap
                latitude={property.latitude}
                longitude={property.longitude}
                address={property.address}
              />
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              <PropertyActions property={property} />
              <AIInsights property={property} />
              <MortgageCalculator price={property.price} />
            </div>
          </div>
        </div>
      </main>

      {/* Chat Window */}
      <ChatWindow propertyId={propertyId} />

      <Footer />
    </div>
  );
}
