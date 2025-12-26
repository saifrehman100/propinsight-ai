import { create } from "zustand";
import { persist } from "zustand/middleware";
import { Country } from "@/types";

interface CountryState {
  selectedCountry: Country | null;
  setCountry: (country: Country) => void;
  clearCountry: () => void;
}

export const useCountryStore = create<CountryState>()(
  persist(
    (set) => ({
      selectedCountry: null,

      setCountry: (country: Country) => {
        set({ selectedCountry: country });
      },

      clearCountry: () => {
        set({ selectedCountry: null });
      },
    }),
    {
      name: "country-storage",
    }
  )
);
