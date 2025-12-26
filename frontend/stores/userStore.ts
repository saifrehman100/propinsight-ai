import { create } from "zustand";
import { User, UserProfile, UserPreferences } from "@/types";
import apiClient from "@/lib/api";

interface UserState {
  user: User | null;
  profile: UserProfile | null;
  loading: boolean;
  error: string | null;
  setUser: (user: User | null) => void;
  setProfile: (profile: UserProfile | null) => void;
  fetchProfile: () => Promise<void>;
  updatePreferences: (preferences: Partial<UserPreferences>) => Promise<void>;
  clearError: () => void;
  reset: () => void;
}

export const useUserStore = create<UserState>((set, get) => ({
  user: null,
  profile: null,
  loading: false,
  error: null,

  setUser: (user) => {
    set({ user, error: null });
  },

  setProfile: (profile) => {
    set({ profile, error: null });
  },

  fetchProfile: async () => {
    const { user } = get();
    if (!user) {
      set({ error: "No user logged in" });
      return;
    }

    set({ loading: true, error: null });

    try {
      const data = await apiClient.getUserProfile();
      set({
        profile: data.profile,
        loading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || "Failed to fetch profile",
        loading: false,
      });
    }
  },

  updatePreferences: async (preferences: Partial<UserPreferences>) => {
    const { profile } = get();
    if (!profile) {
      set({ error: "No profile loaded" });
      return;
    }

    set({ loading: true, error: null });

    try {
      const updatedPreferences = {
        ...profile.preferences,
        ...preferences,
      };

      await apiClient.updateUserPreferences(updatedPreferences);

      set({
        profile: {
          ...profile,
          preferences: updatedPreferences,
        },
        loading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || "Failed to update preferences",
        loading: false,
      });
    }
  },

  clearError: () => {
    set({ error: null });
  },

  reset: () => {
    set({
      user: null,
      profile: null,
      loading: false,
      error: null,
    });
  },
}));
