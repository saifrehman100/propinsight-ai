import { useState, useEffect, useCallback } from "react";
import { ChatMessage } from "@/types";
import { useChatStore } from "@/stores/chatStore";

export function useChat(propertyId: string) {
  const {
    sessions,
    activeSessionId,
    loading,
    error,
    sendMessage: storeSendMessage,
    loadSession,
    clearSession,
  } = useChatStore();

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isOpen, setIsOpen] = useState(false);

  const session = sessions[propertyId];

  useEffect(() => {
    if (propertyId && !session) {
      loadSession(propertyId);
    }
  }, [propertyId, session, loadSession]);

  useEffect(() => {
    if (session) {
      setMessages(session.messages);
    }
  }, [session]);

  const sendMessage = useCallback(
    async (message: string, images?: string[]) => {
      await storeSendMessage(propertyId, message, images);
    },
    [propertyId, storeSendMessage]
  );

  const clearMessages = useCallback(() => {
    clearSession(propertyId);
  }, [propertyId, clearSession]);

  const toggleChat = useCallback(() => {
    setIsOpen((prev) => !prev);
  }, []);

  const openChat = useCallback(() => {
    setIsOpen(true);
  }, []);

  const closeChat = useCallback(() => {
    setIsOpen(false);
  }, []);

  return {
    messages,
    loading,
    error,
    isOpen,
    sendMessage,
    clearMessages,
    toggleChat,
    openChat,
    closeChat,
  };
}
