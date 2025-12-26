import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DollarSign, TrendingUp, MessageSquare, Bell, Globe, Zap } from "lucide-react";

const features = [
  {
    icon: DollarSign,
    title: "Instant Valuations",
    description: "Get accurate property valuations powered by AI and real market data.",
  },
  {
    icon: TrendingUp,
    title: "Market Comparables",
    description: "Compare properties with similar homes sold in the same area.",
  },
  {
    icon: MessageSquare,
    title: "AI Chat Assistant",
    description: "Ask questions about any property and get instant AI-powered answers.",
  },
  {
    icon: Bell,
    title: "Price Alerts",
    description: "Get notified when property prices change or match your criteria.",
  },
  {
    icon: Globe,
    title: "Multi-Country Support",
    description: "Search properties across the US and Canada.",
  },
  {
    icon: Zap,
    title: "Real-Time Data",
    description: "Access up-to-date property listings and market trends.",
  },
];

export function Features() {
  return (
    <section className="py-20 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            Everything You Need to Make Smart Property Decisions
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Powerful features to help you research, analyze, and track properties with confidence.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <Card key={index} className="card-hover">
                <CardHeader>
                  <div className="h-12 w-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                    <Icon className="h-6 w-6 text-blue-600" />
                  </div>
                  <CardTitle>{feature.title}</CardTitle>
                  <CardDescription>{feature.description}</CardDescription>
                </CardHeader>
              </Card>
            );
          })}
        </div>
      </div>
    </section>
  );
}
