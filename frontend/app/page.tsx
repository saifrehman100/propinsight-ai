"use client";

import { Navbar } from "@/components/layout/Navbar";
import { Footer } from "@/components/layout/Footer";
import { Hero } from "@/components/home/Hero";
import { CountrySelector } from "@/components/home/CountrySelector";
import { AddressSearch } from "@/components/home/AddressSearch";
import { Features } from "@/components/home/Features";
import { HowItWorks } from "@/components/home/HowItWorks";
import { useCountryStore } from "@/stores/countryStore";

export default function HomePage() {
  const { selectedCountry } = useCountryStore();

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Hero />

        {/* Search Section */}
        <section className="py-16 px-4 sm:px-6 lg:px-8 bg-gray-50">
          <div className="max-w-4xl mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-gray-900 mb-4">
                Find Property Insights Instantly
              </h2>
              <p className="text-lg text-gray-600">
                Select your country and search for any property address
              </p>
            </div>

            <div className="space-y-6">
              <CountrySelector />
              {selectedCountry && <AddressSearch />}
            </div>
          </div>
        </section>

        <Features />
        <HowItWorks />
      </main>
      <Footer />
    </div>
  );
}
