"use client";

import { useState } from "react";
import Image from "next/image";
import { Dialog, DialogContent } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { ChevronLeft, ChevronRight, ImageOff } from "lucide-react";

interface PropertyGalleryProps {
  images: string[];
}

export function PropertyGallery({ images }: PropertyGalleryProps) {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [isOpen, setIsOpen] = useState(false);
  const [imageErrors, setImageErrors] = useState<Record<number, boolean>>({});

  const handleImageError = (index: number) => {
    setImageErrors((prev) => ({ ...prev, [index]: true }));
  };

  if (!images || images.length === 0) {
    return (
      <div className="w-full h-96 bg-gray-200 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <ImageOff className="h-12 w-12 mx-auto text-gray-400 mb-2" />
          <p className="text-gray-500">No images available</p>
        </div>
      </div>
    );
  }

  const handlePrevious = () => {
    setSelectedIndex((prev) => (prev === 0 ? images.length - 1 : prev - 1));
  };

  const handleNext = () => {
    setSelectedIndex((prev) => (prev === images.length - 1 ? 0 : prev + 1));
  };

  return (
    <>
      <div className="space-y-4">
        <div
          className="relative w-full h-96 bg-gray-100 rounded-lg overflow-hidden cursor-pointer"
          onClick={() => setIsOpen(true)}
        >
          {imageErrors[selectedIndex] ? (
            <div className="w-full h-full flex items-center justify-center bg-gray-200">
              <div className="text-center">
                <ImageOff className="h-12 w-12 mx-auto text-gray-400 mb-2" />
                <p className="text-gray-500 text-sm">Image not available</p>
              </div>
            </div>
          ) : (
            <Image
              src={images[selectedIndex]}
              alt="Property image"
              fill
              className="object-cover"
              onError={() => handleImageError(selectedIndex)}
              unoptimized
            />
          )}
          <div className="absolute bottom-4 right-4 bg-black/50 text-white px-3 py-1 rounded-full text-sm">
            {selectedIndex + 1} / {images.length}
          </div>
        </div>

        {images.length > 1 && (
          <div className="grid grid-cols-4 gap-2">
            {images.slice(0, 4).map((image, index) => (
              <div
                key={index}
                className={`relative h-20 bg-gray-100 rounded-lg overflow-hidden cursor-pointer border-2 ${
                  index === selectedIndex ? "border-primary" : "border-transparent"
                }`}
                onClick={() => setSelectedIndex(index)}
              >
                {imageErrors[index] ? (
                  <div className="w-full h-full flex items-center justify-center bg-gray-200">
                    <ImageOff className="h-4 w-4 text-gray-400" />
                  </div>
                ) : (
                  <Image
                    src={image}
                    alt={`Thumbnail ${index + 1}`}
                    fill
                    className="object-cover"
                    onError={() => handleImageError(index)}
                    unoptimized
                  />
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogContent className="max-w-4xl">
          <div className="relative w-full h-[600px]">
            {imageErrors[selectedIndex] ? (
              <div className="w-full h-full flex items-center justify-center bg-gray-200">
                <div className="text-center">
                  <ImageOff className="h-16 w-16 mx-auto text-gray-400 mb-4" />
                  <p className="text-gray-500">Image not available</p>
                </div>
              </div>
            ) : (
              <Image
                src={images[selectedIndex]}
                alt="Property image"
                fill
                className="object-contain"
                onError={() => handleImageError(selectedIndex)}
                unoptimized
              />
            )}
            {images.length > 1 && (
              <>
                <Button
                  variant="outline"
                  size="icon"
                  className="absolute left-4 top-1/2 -translate-y-1/2"
                  onClick={handlePrevious}
                >
                  <ChevronLeft className="h-4 w-4" />
                </Button>
                <Button
                  variant="outline"
                  size="icon"
                  className="absolute right-4 top-1/2 -translate-y-1/2"
                  onClick={handleNext}
                >
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
