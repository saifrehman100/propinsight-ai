// Country types
export type Country = "US" | "CA";

export interface CountryConfig {
  code: Country;
  name: string;
  currency: string;
  currencySymbol: string;
  flag: string;
}

// Property types
export interface Property {
  id: string;
  address: string;
  city: string;
  state: string;
  zipCode: string;
  country: Country;
  price: number;
  bedrooms: number | null;
  bathrooms: number | null;
  squareFeet: number | null;
  propertyType: string;
  yearBuilt: number | null;
  lotSize?: number | null;
  description: string | null;
  images: string[];
  latitude: number | null;
  longitude: number | null;
  listingDate: string;
  status: "For Sale" | "For Rent" | "Sold" | "Off Market";
  priceHistory: PriceHistory[];
  comparables: Comparable[];
  features: string[];
  marketValue?: number | null;
  daysOnMarket?: number | null;
  pricePerSquareFoot?: number | null;
}

export interface PriceHistory {
  date: string;
  price: number;
  event: string;
}

export interface Comparable {
  id: string;
  address: string;
  price: number;
  bedrooms: number | null;
  bathrooms: number | null;
  squareFeet: number | null;
  distance: number;
  soldDate?: string;
  similarity: number;
  image?: string;
}

// Search types
export interface SearchSuggestion {
  address: string;
  city: string;
  state: string;
  zipCode: string;
  country: Country;
}

export interface SearchHistory {
  id: string;
  address: string;
  country: Country;
  timestamp: string;
  propertyId?: string;
}

// Chat types
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  images?: string[];
  propertyContext?: {
    propertyId: string;
    address: string;
  };
}

export interface ChatSession {
  id: string;
  propertyId: string;
  messages: ChatMessage[];
  createdAt: string;
  updatedAt: string;
}

export interface SuggestedQuestion {
  id: string;
  question: string;
  category: "valuation" | "market" | "neighborhood" | "investment" | "comparison";
}

// AI Insights types
export interface AIInsight {
  id: string;
  type: "valuation" | "market_trend" | "investment" | "comparison";
  title: string;
  content: string;
  confidence: number;
  createdAt: string;
}

export interface ValuationInsight extends AIInsight {
  type: "valuation";
  estimatedValue: number;
  valueRange: {
    min: number;
    max: number;
  };
  factors: {
    factor: string;
    impact: "positive" | "negative" | "neutral";
    weight: number;
  }[];
}

export interface MarketTrendInsight extends AIInsight {
  type: "market_trend";
  trend: "increasing" | "decreasing" | "stable";
  percentageChange: number;
  timeframe: string;
}

// User types
export interface User {
  uid: string;
  email: string;
  displayName?: string;
  photoURL?: string;
  createdAt: string;
}

export interface UserProfile extends User {
  savedProperties: string[];
  searchHistory: SearchHistory[];
  priceAlerts: PriceAlert[];
  preferences: UserPreferences;
}

export interface UserPreferences {
  defaultCountry: Country;
  currency: string;
  notifications: {
    priceAlerts: boolean;
    marketUpdates: boolean;
    newsletter: boolean;
  };
}

// Saved property types
export interface SavedProperty {
  id: string;
  userId: string;
  propertyId: string;
  property: Property;
  savedAt: string;
  notes?: string;
  tags?: string[];
  priceAlert?: {
    enabled: boolean;
    targetPrice?: number;
    percentageChange?: number;
  };
}

// Price alert types
export interface PriceAlert {
  id: string;
  userId: string;
  propertyId: string;
  property: Property;
  alertType: "price_drop" | "price_increase" | "target_price";
  targetPrice?: number;
  percentageChange?: number;
  currentPrice: number;
  createdAt: string;
  triggered: boolean;
  triggeredAt?: string;
}

// Mortgage calculator types
export interface MortgageCalculation {
  loanAmount: number;
  interestRate: number;
  loanTerm: number;
  downPayment: number;
  monthlyPayment: number;
  totalPayment: number;
  totalInterest: number;
  propertyTax?: number;
  homeInsurance?: number;
  hoa?: number;
  totalMonthlyPayment: number;
}

// API types
export interface ApiResponse<T> {
  data: T;
  message?: string;
  success: boolean;
}

export interface ApiError {
  message: string;
  code: string;
  details?: any;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

// Form types
export interface LoginFormData {
  email: string;
  password: string;
}

export interface SignupFormData {
  email: string;
  password: string;
  confirmPassword: string;
  displayName?: string;
}

export interface AddressSearchFormData {
  address: string;
  country: Country;
}

// Store types
export interface PropertyState {
  currentProperty: Property | null;
  properties: Property[];
  loading: boolean;
  error: string | null;
  setCurrentProperty: (property: Property | null) => void;
  addProperty: (property: Property) => void;
  clearError: () => void;
}

export interface ChatState {
  sessions: Record<string, ChatSession>;
  activeSessionId: string | null;
  loading: boolean;
  error: string | null;
  sendMessage: (propertyId: string, message: string, images?: string[]) => Promise<void>;
  loadSession: (propertyId: string) => void;
  clearSession: (propertyId: string) => void;
}

export interface CountryState {
  selectedCountry: Country | null;
  setCountry: (country: Country) => void;
}

export interface UserState {
  user: User | null;
  profile: UserProfile | null;
  loading: boolean;
  setUser: (user: User | null) => void;
  setProfile: (profile: UserProfile | null) => void;
  updatePreferences: (preferences: Partial<UserPreferences>) => void;
}

// Component prop types
export interface PropertyCardProps {
  property: Property;
  onSave?: (propertyId: string) => void;
  onRemove?: (propertyId: string) => void;
  isSaved?: boolean;
  showActions?: boolean;
}

export interface ChatWindowProps {
  propertyId: string;
  initialMessages?: ChatMessage[];
  onClose?: () => void;
}

export interface MortgageCalculatorProps {
  price: number;
  onCalculate?: (calculation: MortgageCalculation) => void;
}

// Map types
export interface MapLocation {
  latitude: number;
  longitude: number;
  address: string;
}

export interface MapMarker extends MapLocation {
  id: string;
  type: "property" | "comparable" | "poi";
  data?: any;
}

// Chart types
export interface ChartDataPoint {
  date: string;
  value: number;
  label?: string;
}

export interface PriceChartData {
  data: ChartDataPoint[];
  trend: "up" | "down" | "stable";
  percentageChange: number;
}

// Export utility types
export type DeepPartial<T> = {
  [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P];
};

export type Nullable<T> = T | null;

export type AsyncState<T> = {
  data: T | null;
  loading: boolean;
  error: string | null;
};
