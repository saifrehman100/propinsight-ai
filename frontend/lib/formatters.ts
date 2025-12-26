import { Country } from "@/types";
import { COUNTRIES } from "./constants";

export function formatCurrency(
  amount: number,
  country: Country = "US",
  options?: Intl.NumberFormatOptions
): string {
  const countryConfig = COUNTRIES.find((c) => c.code === country);
  const currency = countryConfig?.currency || "USD";

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
    ...options,
  }).format(amount);
}

export function formatNumber(
  value: number,
  options?: Intl.NumberFormatOptions
): string {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
    ...options,
  }).format(value);
}

export function formatPercentage(
  value: number,
  decimals: number = 1
): string {
  return `${value >= 0 ? "+" : ""}${value.toFixed(decimals)}%`;
}

export function formatSquareFeet(sqft: number): string {
  return `${formatNumber(sqft)} sq ft`;
}

export function formatLotSize(acres: number): string {
  if (acres < 1) {
    return `${formatNumber(acres * 43560)} sq ft`;
  }
  return `${formatNumber(acres)} acres`;
}

export function formatDistance(miles: number): string {
  if (miles < 0.1) {
    return `${formatNumber(miles * 5280)} ft`;
  }
  return `${formatNumber(miles, { maximumFractionDigits: 1 })} mi`;
}

export function formatBedBath(
  bedrooms: number | null | undefined,
  bathrooms: number | null | undefined
): string {
  const bedText = bedrooms != null ? `${bedrooms} bed` : "-- bed";
  const bathText = bathrooms != null ? `${bathrooms} bath` : "-- bath";
  return `${bedText}, ${bathText}`;
}

export function formatPropertyType(type: string): string {
  return type
    .split(/[-_]/)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}

export function formatAddress(
  address: string,
  city: string,
  state: string,
  zipCode?: string
): string {
  const parts = [address, city, state];
  if (zipCode) parts.push(zipCode);
  return parts.join(", ");
}

export function formatShortAddress(
  address: string,
  city: string,
  state: string
): string {
  return `${address}, ${city}, ${state}`;
}

export function formatRelativeTime(date: string | Date): string {
  const d = new Date(date);
  const now = new Date();
  const diffInSeconds = Math.floor((now.getTime() - d.getTime()) / 1000);

  const intervals = {
    year: 31536000,
    month: 2592000,
    week: 604800,
    day: 86400,
    hour: 3600,
    minute: 60,
  };

  for (const [unit, seconds] of Object.entries(intervals)) {
    const interval = Math.floor(diffInSeconds / seconds);
    if (interval >= 1) {
      return `${interval} ${unit}${interval === 1 ? "" : "s"} ago`;
    }
  }

  return "just now";
}

export function formatDaysOnMarket(days: number): string {
  if (days === 0) return "Listed today";
  if (days === 1) return "1 day on market";
  return `${days} days on market`;
}

export function formatPriceRange(min: number, max: number, country: Country): string {
  return `${formatCurrency(min, country)} - ${formatCurrency(max, country)}`;
}

export function formatCompactNumber(value: number): string {
  if (value >= 1000000) {
    return `${(value / 1000000).toFixed(1)}M`;
  }
  if (value >= 1000) {
    return `${(value / 1000).toFixed(1)}K`;
  }
  return value.toString();
}

export function formatMonthYear(date: string | Date): string {
  const d = new Date(date);
  return d.toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
  });
}

export function formatFullDate(date: string | Date): string {
  const d = new Date(date);
  return d.toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export function formatPhoneNumber(phone: string): string {
  const cleaned = phone.replace(/\D/g, "");
  if (cleaned.length === 10) {
    return `(${cleaned.slice(0, 3)}) ${cleaned.slice(3, 6)}-${cleaned.slice(6)}`;
  }
  return phone;
}

export function formatConfidence(confidence: number): string {
  if (confidence >= 0.9) return "Very High";
  if (confidence >= 0.7) return "High";
  if (confidence >= 0.5) return "Medium";
  if (confidence >= 0.3) return "Low";
  return "Very Low";
}
