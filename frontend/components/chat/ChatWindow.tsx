"use client";

import { useEffect, useRef } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ChatMessage } from "./ChatMessage";
import { ChatInput } from "./ChatInput";
import { SuggestedQuestions } from "./SuggestedQuestions";
import { ChatLoading } from "./ChatLoading";
import { useChat } from "@/hooks/useChat";
import { MessageSquare, X, Minus } from "lucide-react";
import { cn } from "@/lib/utils";

interface ChatWindowProps {
  propertyId: string;
}

export function ChatWindow({ propertyId }: ChatWindowProps) {
  const { messages, loading, isOpen, sendMessage, toggleChat, closeChat } = useChat(propertyId);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  if (!isOpen) {
    return (
      <div className="fixed bottom-6 right-6 z-50">
        <Button
          size="lg"
          className="h-16 w-16 rounded-full shadow-2xl hover:shadow-3xl transition-all hover:scale-110 bg-primary hover:bg-primary/90"
          onClick={toggleChat}
          aria-label="Open chat"
        >
          <MessageSquare className="h-7 w-7 text-primary-foreground" />
        </Button>
      </div>
    );
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 w-full max-w-md">
      <Card className="shadow-2xl">
        <CardHeader className="bg-primary text-primary-foreground rounded-t-lg">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg flex items-center">
              <MessageSquare className="h-5 w-5 mr-2" />
              Property Assistant
            </CardTitle>
            <div className="flex items-center space-x-2">
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8 text-primary-foreground hover:bg-primary/90"
                onClick={toggleChat}
              >
                <Minus className="h-4 w-4" />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8 text-primary-foreground hover:bg-primary/90"
                onClick={closeChat}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="h-96 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 && !loading && (
              <div className="text-center py-8">
                <MessageSquare className="h-12 w-12 mx-auto text-gray-300 mb-4" />
                <p className="text-gray-600 mb-4">
                  Ask me anything about this property!
                </p>
                <SuggestedQuestions onSelect={sendMessage} />
              </div>
            )}

            {messages.map((message) => (
              <ChatMessage key={message.id} message={message} />
            ))}

            {loading && <ChatLoading />}

            <div ref={messagesEndRef} />
          </div>

          <div className="border-t p-4">
            <ChatInput onSend={sendMessage} disabled={loading} />
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
