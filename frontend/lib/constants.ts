import { CountryConfig, SuggestedQuestion } from "@/types";

export const COUNTRIES: CountryConfig[] = [
  {
    code: "US",
    name: "United States",
    currency: "USD",
    currencySymbol: "$",
    flag: "🇺🇸",
  },
  {
    code: "CA",
    name: "Canada",
    currency: "CAD",
    currencySymbol: "$",
    flag: "🇨🇦",
  },
];

export const PROPERTY_TYPES = [
  "Single Family",
  "Condo",
  "Townhouse",
  "Multi-Family",
  "Apartment",
  "Land",
  "Commercial",
  "Other",
];

export const PROPERTY_STATUS = [
  "For Sale",
  "For Rent",
  "Sold",
  "Off Market",
];

export const SUGGESTED_QUESTIONS: SuggestedQuestion[] = [
  {
    id: "1",
    question: "What's the estimated market value of this property?",
    category: "valuation",
  },
  {
    id: "2",
    question: "How does this property compare to similar homes in the area?",
    category: "comparison",
  },
  {
    id: "3",
    question: "What are the market trends in this neighborhood?",
    category: "market",
  },
  {
    id: "4",
    question: "What are the best schools nearby?",
    category: "neighborhood",
  },
  {
    id: "5",
    question: "Is this a good investment opportunity?",
    category: "investment",
  },
  {
    id: "6",
    question: "What are the property taxes for this home?",
    category: "valuation",
  },
  {
    id: "7",
    question: "How long has this property been on the market?",
    category: "market",
  },
  {
    id: "8",
    question: "What renovations would add the most value?",
    category: "investment",
  },
];

export const API_ENDPOINTS = {
  SEARCH: "/api/search",
  PROPERTY: "/api/property",
  CHAT: "/api/chat",
  INSIGHTS: "/api/insights",
  COMPARABLES: "/api/comparables",
  SAVED_PROPERTIES: "/api/saved-properties",
  PRICE_ALERTS: "/api/price-alerts",
  USER_PROFILE: "/api/user/profile",
};

export const MORTGAGE_DEFAULTS = {
  INTEREST_RATE: 6.5,
  LOAN_TERM: 30,
  DOWN_PAYMENT_PERCENTAGE: 20,
  PROPERTY_TAX_RATE: 1.2,
  INSURANCE_RATE: 0.5,
};

export const MAP_DEFAULTS = {
  ZOOM: 15,
  CENTER: {
    lat: 40.7128,
    lng: -74.006,
  },
};

export const CHART_COLORS = {
  primary: "#3b82f6",
  secondary: "#8b5cf6",
  success: "#10b981",
  danger: "#ef4444",
  warning: "#f59e0b",
  info: "#06b6d4",
};

export const ANIMATION_DURATIONS = {
  fast: 150,
  normal: 300,
  slow: 500,
};

export const DEBOUNCE_DELAYS = {
  search: 300,
  resize: 150,
  scroll: 100,
};

export const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
export const ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];
export const MAX_IMAGES_PER_UPLOAD = 5;

export const TOAST_DURATION = 3000;

export const ROUTES = {
  HOME: "/",
  PROPERTY: "/property",
  DASHBOARD: "/dashboard",
  SAVED: "/saved",
  LOGIN: "/login",
  SIGNUP: "/signup",
};
