import { Card, CardContent } from "@/components/ui/card";

const steps = [
  {
    number: "01",
    title: "Select Your Country",
    description: "Choose from US or Canada to start your property search.",
  },
  {
    number: "02",
    title: "Enter an Address",
    description: "Type in any property address to get instant insights and valuations.",
  },
  {
    number: "03",
    title: "Explore Insights",
    description: "View property details, comparables, price history, and AI insights.",
  },
  {
    number: "04",
    title: "Chat with AI",
    description: "Ask questions about the property and get expert AI-powered answers.",
  },
];

export function HowItWorks() {
  return (
    <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gray-50">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">How It Works</h2>
          <p className="text-xl text-gray-600">
            Get property insights in four simple steps
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {steps.map((step, index) => (
            <Card key={index} className="relative card-hover">
              <CardContent className="p-6">
                <div className="text-6xl font-bold text-blue-100 mb-4">
                  {step.number}
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {step.title}
                </h3>
                <p className="text-gray-600">{step.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}
