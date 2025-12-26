"use client";

import { ReactNode } from "react";

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  // The auth state is managed by useAuth hook and Firebase
  // This is just a wrapper component for future enhancements
  return <>{children}</>;
}
