"use client";

import { Property } from "@/types";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Heart, Share2 } from "lucide-react";
import { useSavedProperties } from "@/hooks/useSavedProperties";
import { toast } from "sonner";

interface PropertyActionsProps {
  property: Property;
}

export function PropertyActions({ property }: PropertyActionsProps) {
  const { isSaved, saveProperty, removeSavedProperty, getSavedProperty } = useSavedProperties();
  const saved = isSaved(property.id);

  const handleSave = async () => {
    if (saved) {
      await removeSavedProperty(property.id);
    } else {
      await saveProperty(property.id);
    }
  };

  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: property.address,
        text: `Check out this property: ${property.address}`,
        url: window.location.href,
      });
    } else {
      navigator.clipboard.writeText(window.location.href);
      toast.success("Link copied to clipboard");
    }
  };

  return (
    <Card>
      <CardContent className="p-4 space-y-2">
        <Button
          variant={saved ? "default" : "outline"}
          className="w-full"
          onClick={handleSave}
        >
          <Heart className={`h-4 w-4 mr-2 ${saved ? "fill-current" : ""}`} />
          {saved ? "Saved" : "Save Property"}
        </Button>
        <Button variant="outline" className="w-full" onClick={handleShare}>
          <Share2 className="h-4 w-4 mr-2" />
          Share
        </Button>
      </CardContent>
    </Card>
  );
}
