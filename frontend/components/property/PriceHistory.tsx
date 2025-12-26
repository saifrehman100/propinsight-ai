"use client";

import { PriceHistory as PriceHistoryType } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatCurrency } from "@/lib/formatters";
import { formatDate } from "@/lib/utils";
import { TrendingUp, TrendingDown } from "lucide-react";

interface PriceHistoryProps {
  priceHistory: PriceHistoryType[];
}

export function PriceHistory({ priceHistory }: PriceHistoryProps) {
  if (!priceHistory || priceHistory.length === 0) {
    return null;
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Price History</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {priceHistory.map((entry, index) => {
            const previousEntry = priceHistory[index + 1];
            const priceChange = previousEntry
              ? ((entry.price - previousEntry.price) / previousEntry.price) * 100
              : 0;

            return (
              <div
                key={index}
                className="flex items-center justify-between py-3 border-b last:border-b-0"
              >
                <div className="flex-1">
                  <p className="font-semibold text-gray-900">{entry.event}</p>
                  <p className="text-sm text-gray-600">{formatDate(entry.date)}</p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-gray-900">
                    {formatCurrency(entry.price, "US")}
                  </p>
                  {previousEntry && priceChange !== 0 && (
                    <div
                      className={`flex items-center text-sm ${
                        priceChange > 0 ? "text-green-600" : "text-red-600"
                      }`}
                    >
                      {priceChange > 0 ? (
                        <TrendingUp className="h-3 w-3 mr-1" />
                      ) : (
                        <TrendingDown className="h-3 w-3 mr-1" />
                      )}
                      {Math.abs(priceChange).toFixed(1)}%
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
