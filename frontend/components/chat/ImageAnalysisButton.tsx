"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Image as ImageIcon } from "lucide-react";
import { toast } from "sonner";

interface ImageAnalysisButtonProps {
  onAnalyze: (imageUrl: string) => void;
}

export function ImageAnalysisButton({ onAnalyze }: ImageAnalysisButtonProps) {
  const [uploading, setUploading] = useState(false);

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      toast.error("Please select an image file");
      return;
    }

    setUploading(true);

    try {
      // In a real app, upload to storage and get URL
      const reader = new FileReader();
      reader.onloadend = () => {
        const imageUrl = reader.result as string;
        onAnalyze(imageUrl);
      };
      reader.readAsDataURL(file);
    } catch (error) {
      toast.error("Failed to upload image");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <input
        type="file"
        accept="image/*"
        className="hidden"
        id="image-upload"
        onChange={handleImageUpload}
        disabled={uploading}
      />
      <Button
        variant="outline"
        size="icon"
        asChild
        disabled={uploading}
      >
        <label htmlFor="image-upload" className="cursor-pointer">
          <ImageIcon className="h-4 w-4" />
        </label>
      </Button>
    </div>
  );
}
