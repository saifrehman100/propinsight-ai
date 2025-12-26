import { useState, useEffect } from "react";
import { User } from "@/types";
import { useUserStore } from "@/stores/userStore";
import {
  signIn as backendSignIn,
  signUp as backendSignUp,
  signOut as backendSignOut,
  getCurrentUser,
  User as AuthUser,
} from "@/lib/firebase";
import { toast } from "sonner";

export function useAuth() {
  const { user, setUser, fetchProfile, reset } = useUserStore();
  const [loading, setLoading] = useState(true);
  const [authError, setAuthError] = useState<string | null>(null);

  useEffect(() => {
    // Check for existing user on mount
    getCurrentUser().then((authUser: AuthUser | null) => {
      if (authUser) {
        const user: User = {
          uid: authUser.uid,
          email: authUser.email,
          displayName: authUser.displayName || undefined,
          createdAt: new Date().toISOString(),
        };
        setUser(user);
        fetchProfile();
      } else {
        setUser(null);
        reset();
      }
      setLoading(false);
    }).catch(() => {
      setUser(null);
      reset();
      setLoading(false);
    });
  }, [setUser, fetchProfile, reset]);

  const signIn = async (email: string, password: string) => {
    setAuthError(null);
    try {
      const authUser = await backendSignIn(email, password);
      const user: User = {
        uid: authUser.uid,
        email: authUser.email,
        displayName: authUser.displayName || undefined,
        createdAt: new Date().toISOString(),
      };
      setUser(user);
      await fetchProfile();
      toast.success("Signed in successfully");
    } catch (error: any) {
      const errorMessage = error.message || "Failed to sign in";
      setAuthError(errorMessage);
      toast.error(errorMessage);
      throw error;
    }
  };

  const signUp = async (email: string, password: string, displayName?: string) => {
    setAuthError(null);
    try {
      const authUser = await backendSignUp(email, password, displayName);
      const user: User = {
        uid: authUser.uid,
        email: authUser.email,
        displayName: authUser.displayName || undefined,
        createdAt: new Date().toISOString(),
      };
      setUser(user);
      await fetchProfile();
      toast.success("Account created successfully");
    } catch (error: any) {
      const errorMessage = error.message || "Failed to create account";
      setAuthError(errorMessage);
      toast.error(errorMessage);
      throw error;
    }
  };

  const signOut = async () => {
    setAuthError(null);
    try {
      await backendSignOut();
      setUser(null);
      reset();
      toast.success("Signed out successfully");
    } catch (error: any) {
      const errorMessage = error.message || "Failed to sign out";
      setAuthError(errorMessage);
      toast.error(errorMessage);
      throw error;
    }
  };

  return {
    user,
    loading,
    error: authError,
    signIn,
    signUp,
    signOut,
  };
}
