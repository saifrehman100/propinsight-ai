"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { PriceAlert } from "@/types";
import { formatCurrency } from "@/lib/formatters";
import { Bell, BellOff, Trash2 } from "lucide-react";
import apiClient from "@/lib/api";
import { toast } from "sonner";

export function PriceAlerts() {
  const [alerts, setAlerts] = useState<PriceAlert[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = async () => {
    try {
      const data = await apiClient.getPriceAlerts();
      setAlerts(data.priceAlerts || []);
    } catch (error) {
      console.error("Failed to fetch price alerts:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteAlert = async (alertId: string) => {
    try {
      await apiClient.deletePriceAlert(alertId);
      setAlerts(alerts.filter((a) => a.id !== alertId));
      toast.success("Alert deleted");
    } catch (error) {
      toast.error("Failed to delete alert");
    }
  };

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Price Alerts</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[1, 2].map((i) => (
              <Skeleton key={i} className="h-20 w-full" />
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  if (alerts.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Price Alerts</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <Bell className="h-12 w-12 mx-auto text-gray-300 mb-4" />
            <p className="text-gray-600 text-sm">No price alerts set</p>
            <p className="text-gray-500 text-xs mt-2">
              Set alerts to get notified about price changes
            </p>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Bell className="h-5 w-5 mr-2" />
          Price Alerts ({alerts.length})
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className="border rounded-lg p-3 space-y-2"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <Link
                    href={`/property/${alert.propertyId}`}
                    className="font-medium text-sm text-gray-900 hover:text-primary line-clamp-1"
                  >
                    {alert.property.address}
                  </Link>
                  <p className="text-xs text-gray-600 mt-1">
                    Current: {formatCurrency(alert.currentPrice, alert.property.country)}
                  </p>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-8 w-8"
                  onClick={() => handleDeleteAlert(alert.id)}
                >
                  <Trash2 className="h-3 w-3 text-red-600" />
                </Button>
              </div>

              <div className="flex items-center space-x-2">
                <Badge variant={alert.triggered ? "destructive" : "secondary"} className="text-xs">
                  {alert.alertType.replace("_", " ")}
                </Badge>
                {alert.targetPrice && (
                  <span className="text-xs text-gray-600">
                    Target: {formatCurrency(alert.targetPrice, alert.property.country)}
                  </span>
                )}
                {alert.percentageChange && (
                  <span className="text-xs text-gray-600">
                    {alert.percentageChange}% change
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
