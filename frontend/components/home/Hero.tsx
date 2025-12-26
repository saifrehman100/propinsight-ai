export function Hero() {
  return (
    <section className="bg-gradient-to-br from-blue-50 to-purple-50 py-20 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto text-center">
        <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
          Discover Property Insights with{" "}
          <span className="gradient-text">AI Power</span>
        </h1>
        <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
          Get instant property valuations, market comparables, and AI-powered insights
          for properties across the United States and Canada.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <div className="flex items-center justify-center space-x-2 text-gray-700">
            <span className="text-2xl">🇺🇸</span>
            <span className="text-2xl">🇨🇦</span>
            <span className="ml-2">Multi-Country Support</span>
          </div>
        </div>
      </div>
    </section>
  );
}
