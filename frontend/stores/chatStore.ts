import { create } from "zustand";
import { ChatSession, ChatMessage } from "@/types";
import apiClient from "@/lib/api";
import { generateId } from "@/lib/utils";

interface ChatState {
  sessions: Record<string, ChatSession>;
  activeSessionId: string | null;
  loading: boolean;
  error: string | null;
  sendMessage: (
    propertyId: string,
    message: string,
    images?: string[]
  ) => Promise<void>;
  loadSession: (propertyId: string) => Promise<void>;
  clearSession: (propertyId: string) => void;
  setActiveSession: (sessionId: string | null) => void;
  reset: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  sessions: {},
  activeSessionId: null,
  loading: false,
  error: null,

  sendMessage: async (propertyId: string, message: string, images?: string[]) => {
    const { sessions } = get();
    const sessionId = propertyId;

    // Create user message
    const userMessage: ChatMessage = {
      id: generateId(),
      role: "user",
      content: message,
      timestamp: new Date().toISOString(),
      images,
    };

    // Get or create session
    let session = sessions[sessionId];
    if (!session) {
      session = {
        id: sessionId,
        propertyId,
        messages: [],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      };
    }

    // Add user message to session
    const updatedSession = {
      ...session,
      messages: [...session.messages, userMessage],
      updatedAt: new Date().toISOString(),
    };

    set({
      sessions: {
        ...sessions,
        [sessionId]: updatedSession,
      },
      loading: true,
      error: null,
    });

    try {
      // Send message to API
      const response = await apiClient.sendChatMessage(propertyId, message, images);

      // Create assistant message
      const assistantMessage: ChatMessage = {
        id: generateId(),
        role: "assistant",
        content: response.message?.content || response.response || "No response",
        timestamp: new Date().toISOString(),
      };

      // Update session with assistant response
      const finalSession = {
        ...updatedSession,
        messages: [...updatedSession.messages, assistantMessage],
        updatedAt: new Date().toISOString(),
      };

      set({
        sessions: {
          ...get().sessions,
          [sessionId]: finalSession,
        },
        loading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || "Failed to send message",
        loading: false,
      });

      // Add error message
      const errorMessage: ChatMessage = {
        id: generateId(),
        role: "assistant",
        content: "Sorry, I encountered an error. Please try again.",
        timestamp: new Date().toISOString(),
      };

      const errorSession = {
        ...updatedSession,
        messages: [...updatedSession.messages, errorMessage],
        updatedAt: new Date().toISOString(),
      };

      set({
        sessions: {
          ...get().sessions,
          [sessionId]: errorSession,
        },
      });
    }
  },

  loadSession: async (propertyId: string) => {
    const { sessions } = get();
    const sessionId = propertyId;

    // Return if session already loaded
    if (sessions[sessionId]) {
      set({ activeSessionId: sessionId });
      return;
    }

    set({ loading: true, error: null });

    try {
      const data = await apiClient.getChatHistory(propertyId);

      const session: ChatSession = {
        id: sessionId,
        propertyId,
        messages: data.messages || [],
        createdAt: data.createdAt || new Date().toISOString(),
        updatedAt: data.updatedAt || new Date().toISOString(),
      };

      set({
        sessions: {
          ...sessions,
          [sessionId]: session,
        },
        activeSessionId: sessionId,
        loading: false,
      });
    } catch (error: any) {
      // Create empty session if loading fails
      const session: ChatSession = {
        id: sessionId,
        propertyId,
        messages: [],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      };

      set({
        sessions: {
          ...sessions,
          [sessionId]: session,
        },
        activeSessionId: sessionId,
        loading: false,
        error: null, // Don't show error for empty chat
      });
    }
  },

  clearSession: (propertyId: string) => {
    const { sessions } = get();
    const newSessions = { ...sessions };
    delete newSessions[propertyId];
    set({ sessions: newSessions });
  },

  setActiveSession: (sessionId: string | null) => {
    set({ activeSessionId: sessionId });
  },

  reset: () => {
    set({
      sessions: {},
      activeSessionId: null,
      loading: false,
      error: null,
    });
  },
}));
