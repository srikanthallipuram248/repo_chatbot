import {
  ArrowUpRight,
  MessageCircle,
} from "lucide-react";

interface Props {
  questions: string[];
  onQuestionClick?: (
    question: string,
  ) => void;
}

export default function SuggestedQuestions({
  questions,
  onQuestionClick,
}: Props) {
  if (!questions.length) return null;

  return (
    <div className="mb-8">

      {/* Header */}

      <div className="mb-5 flex items-center gap-3">

        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-100">

          <MessageCircle
            size={18}
            className="text-violet-600"
          />

        </div>

        <div>

          <h3 className="text-lg font-semibold text-slate-900">
            Suggested Questions
          </h3>

          <p className="text-sm text-slate-500">
            Continue exploring with AI
          </p>

        </div>

      </div>

      {/* Questions */}

      <div className="flex flex-wrap gap-3">

        {questions.map((question) => (

          <button
            key={question}
            onClick={() =>
              onQuestionClick?.(
                question,
              )
            }
            className="
              group
              flex
              items-center
              gap-2
              rounded-full
              border
              border-slate-200
              bg-white
              px-5
              py-3
              text-sm
              font-medium
              text-slate-700
              shadow-sm
              transition-all
              duration-200
              hover:-translate-y-0.5
              hover:border-violet-300
              hover:bg-violet-50
              hover:text-violet-700
            "
          >

            <span>{question}</span>

            <ArrowUpRight
              size={16}
              className="
                opacity-0
                transition
                group-hover:opacity-100
              "
            />

          </button>

        ))}

      </div>

    </div>
  );
}