"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { SearchHistory } from "@/types";
import { formatRelativeTime } from "@/lib/formatters";
import { Clock, MapPin } from "lucide-react";
import apiClient from "@/lib/api";

export function RecentSearches() {
  const [searches, setSearches] = useState<SearchHistory[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSearchHistory = async () => {
      try {
        const data = await apiClient.getSearchHistory();
        setSearches(data.searchHistory || []);
      } catch (error) {
        console.error("Failed to fetch search history:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchSearchHistory();
  }, []);

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Recent Searches</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-16 w-full" />
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  if (searches.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Recent Searches</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <Clock className="h-12 w-12 mx-auto text-gray-300 mb-4" />
            <p className="text-gray-600">No recent searches</p>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent Searches</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {searches.slice(0, 5).map((search) => (
            <div
              key={search.id}
              className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50 transition-colors"
            >
              <div className="flex-1">
                {search.propertyId ? (
                  <Link
                    href={`/property/${search.propertyId}`}
                    className="font-medium text-gray-900 hover:text-primary"
                  >
                    {search.address}
                  </Link>
                ) : (
                  <p className="font-medium text-gray-900">{search.address}</p>
                )}
                <div className="flex items-center space-x-2 mt-1">
                  <Badge variant="outline" className="text-xs">
                    {search.country}
                  </Badge>
                  <span className="text-xs text-gray-500">
                    {formatRelativeTime(search.timestamp)}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
