import { Skeleton } from "@/components/ui/skeleton";
import { Bot } from "lucide-react";

export function ChatLoading() {
  return (
    <div className="flex justify-start">
      <div className="flex max-w-[80%] space-x-2">
        <div className="h-8 w-8 rounded-full bg-gray-200 text-gray-700 flex items-center justify-center flex-shrink-0">
          <Bot className="h-4 w-4" />
        </div>
        <div className="space-y-2">
          <div className="bg-gray-100 rounded-lg px-4 py-2">
            <div className="flex space-x-1">
              <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
              <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
              <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
