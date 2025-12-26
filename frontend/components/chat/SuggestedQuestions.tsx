import { Button } from "@/components/ui/button";
import { SUGGESTED_QUESTIONS } from "@/lib/constants";

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void;
}

export function SuggestedQuestions({ onSelect }: SuggestedQuestionsProps) {
  return (
    <div className="space-y-2">
      {SUGGESTED_QUESTIONS.slice(0, 3).map((q) => (
        <Button
          key={q.id}
          variant="outline"
          className="w-full text-left justify-start h-auto py-2 px-3 whitespace-normal"
          onClick={() => onSelect(q.question)}
        >
          <span className="text-sm break-words">{q.question}</span>
        </Button>
      ))}
    </div>
  );
}
