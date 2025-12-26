/**
 * Firebase authentication through backend API
 * This file provides auth functions that call the backend instead of using Firebase client SDK
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface User {
  uid: string;
  email: string;
  displayName: string;
}

export interface AuthResponse {
  user: User;
  token: string;
}

/**
 * Sign up a new user
 */
export async function signUp(
  email: string,
  password: string,
  displayName?: string
): Promise<User> {
  const response = await fetch(`${API_URL}/api/v1/auth/signup`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email,
      password,
      display_name: displayName,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Failed to sign up");
  }

  const data: AuthResponse = await response.json();
  
  // Store token in localStorage
  if (typeof window !== "undefined") {
    localStorage.setItem("auth_token", data.token);
  }

  return data.user;
}

/**
 * Sign in with email and password
 */
export async function signIn(email: string, password: string): Promise<User> {
  const response = await fetch(`${API_URL}/api/v1/auth/signin`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email,
      password,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Failed to sign in");
  }

  const data: AuthResponse = await response.json();
  
  // Store token in localStorage
  if (typeof window !== "undefined") {
    localStorage.setItem("auth_token", data.token);
  }

  return data.user;
}

/**
 * Sign out current user
 */
export async function signOut(): Promise<void> {
  if (typeof window !== "undefined") {
    localStorage.removeItem("auth_token");
  }
}

/**
 * Get current user from token
 */
export async function getCurrentUser(): Promise<User | null> {
  if (typeof window === "undefined") {
    return null;
  }

  const token = localStorage.getItem("auth_token");
  if (!token) {
    return null;
  }

  try {
    const response = await fetch(`${API_URL}/api/v1/auth/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      localStorage.removeItem("auth_token");
      return null;
    }

    const data = await response.json();
    return {
      uid: data.uid,
      email: data.email,
      displayName: data.display_name || "",
    };
  } catch (error) {
    localStorage.removeItem("auth_token");
    return null;
  }
}

/**
 * Verify current token
 */
export async function verifyToken(): Promise<boolean> {
  if (typeof window === "undefined") {
    return false;
  }

  const token = localStorage.getItem("auth_token");
  if (!token) {
    return false;
  }

  try {
    const response = await fetch(`${API_URL}/api/v1/auth/verify`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    return response.ok;
  } catch (error) {
    return false;
  }
}

/**
 * Get auth token from localStorage
 */
export function getAuthToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }
  return localStorage.getItem("auth_token");
}

// Placeholder for compatibility (not implemented via backend)
export async function resetPassword(email: string): Promise<void> {
  throw new Error("Password reset not implemented yet");
}

export function onAuthChange(callback: (user: User | null) => void) {
  // Check auth status on mount
  getCurrentUser().then(callback);
  
  // Return cleanup function
  return () => {};
}
