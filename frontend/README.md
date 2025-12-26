# PropInsight AI - Frontend

Next.js 14 frontend for the PropInsight AI real estate intelligence platform.

## Features

- **Multi-country support** with country selector (US & Canada)
- **Property search** with address autocomplete
- **Comprehensive property dashboard** with images, details, comparables
- **AI-powered chat** for property insights and analysis
- **User authentication** via Firebase (email/Google)
- **Saved properties** and price tracking
- **Responsive design** with mobile-first approach
- **Modern UI** with Tailwind CSS and shadcn/ui

## Tech Stack

- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- shadcn/ui + Radix UI
- Zustand (state management)
- Firebase Authentication
- Axios (API client)
- Recharts (charts)
- Leaflet (maps)
- Framer Motion (animations)
- Lucide React (icons)

## Project Structure

```
frontend/
├── app/                  # Next.js App Router pages
│   ├── layout.tsx       # Root layout
│   ├── page.tsx         # Homepage
│   ├── property/[id]/   # Property detail page
│   ├── dashboard/       # User dashboard
│   ├── saved/           # Saved properties
│   └── login|signup/    # Auth pages
├── components/
│   ├── ui/              # shadcn/ui components
│   ├── layout/          # Navbar, Footer, etc.
│   ├── home/            # Homepage components
│   ├── property/        # Property display components
│   ├── chat/            # AI chat interface
│   ├── dashboard/       # Dashboard components
│   └── auth/            # Auth components
├── lib/                 # Utilities and configs
├── hooks/               # Custom React hooks
├── store/               # Zustand stores
├── types/               # TypeScript types
└── public/              # Static assets
```

## Setup

### Prerequisites

- Node.js 18+
- npm or yarn
- Backend API running (see backend README)

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables:
```bash
cp .env.example .env.local
# Edit .env.local with your configuration
```

### Required Environment Variables

```env
# API
NEXT_PUBLIC_API_URL=http://localhost:8000

# Firebase
NEXT_PUBLIC_FIREBASE_API_KEY=your_api_key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_auth_domain
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id

# Google Maps (optional)
NEXT_PUBLIC_GOOGLE_MAPS_KEY=your_maps_key
```

## Running the App

### Development
```bash
npm run dev
```
Visit http://localhost:3000

### Build for Production
```bash
npm run build
npm start
```

### Docker
```bash
docker build -t propinsight-frontend .
docker run -p 3000:3000 propinsight-frontend
```

## Key Features

### 1. Country Selection
- Toggle between US and Canada markets
- Automatically routes to appropriate data sources
- Persisted selection in localStorage

### 2. Property Search
- Address autocomplete
- Real-time search suggestions
- Country-specific formatting

### 3. Property Dashboard
Features:
- High-resolution image gallery with lightbox
- Detailed property specifications
- Interactive price history chart
- Comparable properties carousel
- Location map with nearby amenities
- AI-generated quick insights
- Save/share functionality

### 4. AI Chat Interface
Ask questions like:
- "Is this property overpriced?"
- "What's my monthly payment with 20% down?"
- "What issues do you see in the photos?"
- "Compare this to similar homes"
- "What's the investment potential?"

Features:
- Suggested questions for quick start
- Conversation history
- Image analysis integration
- Real-time streaming responses
- Context-aware answers

### 5. User Features
- Firebase email/password authentication
- Google sign-in
- Save favorite properties
- Track price changes
- Recent search history
- Personalized dashboard

### 6. Investment Tools
- Mortgage calculator
- ROI calculator
- Rental yield estimator
- Affordability calculator

## Components

### UI Components (shadcn/ui)
All components are accessible, customizable, and follow Radix UI primitives:
- Button, Card, Input, Dialog
- Dropdown Menu, Sheet, Tabs
- Skeleton, Badge, Alert
- Toast notifications (Sonner)

### Custom Components

#### Layout
- `Navbar` - Responsive navigation with auth
- `Footer` - Links and info
- `MobileNav` - Mobile drawer menu

#### Home
- `Hero` - Landing section
- `CountrySelector` - US/Canada toggle
- `AddressSearch` - Autocomplete input
- `Features` - Feature highlights
- `HowItWorks` - Process explanation

#### Property
- `PropertyHeader` - Price, address, stats
- `PropertyGallery` - Image gallery
- `PropertyDetails` - Specifications
- `PriceHistory` - Chart visualization
- `Comparables` - Similar properties
- `LocationMap` - Leaflet map
- `AIInsights` - AI summary
- `MortgageCalculator` - Payment calculator

#### Chat
- `ChatWindow` - Main chat container
- `ChatMessage` - Message bubble
- `ChatInput` - Input with send
- `SuggestedQuestions` - Quick questions
- `ImageAnalysisButton` - Trigger analysis

## State Management

Using Zustand stores:

### propertyStore
```typescript
- currentProperty: Property | null
- fetchProperty(id: string)
- clearProperty()
```

### chatStore
```typescript
- messages: ChatMessage[]
- sendMessage(message: string)
- clearChat()
```

### countryStore
```typescript
- country: 'US' | 'CA'
- setCountry(country)
```

### userStore
```typescript
- user: User | null
- savedProperties: Property[]
- login() / logout()
```

## Styling

### Tailwind CSS
Custom configuration with:
- Extended color palette
- Custom animations
- Responsive breakpoints
- Dark mode support (planned)

### Global Styles
Located in `app/globals.css`:
- CSS variables for theming
- Custom animations
- Utility classes

## Deployment

### Vercel (Recommended)

1. Connect repository to Vercel
2. Configure environment variables
3. Deploy:
```bash
vercel deploy
```

### Manual Deployment

1. Build the application:
```bash
npm run build
```

2. Start production server:
```bash
npm start
```

### Docker Deployment

```bash
docker build -t propinsight-frontend .
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=https://api.propinsight.com \
  propinsight-frontend
```

## Environment-Specific Configs

### Development
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Production
```env
NEXT_PUBLIC_API_URL=https://api.propinsight.com
```

## Performance Optimizations

- **Image optimization** with Next.js Image component
- **Code splitting** via dynamic imports
- **Route prefetching** for instant navigation
- **API response caching** with SWR patterns
- **Lazy loading** for images and components

## Accessibility

- Semantic HTML throughout
- ARIA labels on interactive elements
- Keyboard navigation support
- Focus management
- Screen reader friendly

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Contributing

1. Follow the component structure
2. Use TypeScript for all new files
3. Follow the naming conventions
4. Add proper types for props
5. Write accessible components
6. Test on mobile devices

## License

MIT License - see LICENSE file
