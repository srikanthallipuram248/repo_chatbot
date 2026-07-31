import { ArrowUp, Mic, Paperclip } from "lucide-react";
import { useState } from "react";

interface PromptBoxProps {
  onSend: (message: string) => void;
}

export default function PromptBox({
  onSend,
}: PromptBoxProps) {
  const [prompt, setPrompt] = useState("");

  const handleSend = () => {
    const message = prompt.trim();

    if (!message) return;

    onSend(message);

    setPrompt("");
  };

  return (
    <div className="mx-auto mt-12 max-w-5xl">

      <div className="rounded-[32px] border border-gray-200 bg-white p-6 shadow-xl">

        <textarea
          rows={5}
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder="Ask anything about your documents..."
          className="
            w-full
            resize-none
            border-none
            bg-transparent
            text-lg
            outline-none
            placeholder:text-gray-400
          "
        />

        <div className="mt-6 flex items-center justify-between">

          <div className="flex items-center gap-3">

            <button className="flex h-12 w-12 items-center justify-center rounded-xl hover:bg-gray-100 transition">

              <Paperclip size={20} />

            </button>

            <button className="flex h-12 w-12 items-center justify-center rounded-xl hover:bg-gray-100 transition">

              <Mic size={20} />

            </button>

          </div>

          <button
            onClick={handleSend}
            className="
              flex
              h-12
              w-12
              items-center
              justify-center
              rounded-full
              bg-violet-600
              text-white
              transition
              hover:bg-violet-700
              hover:scale-105
            "
          >
            <ArrowUp size={20} />
          </button>

        </div>

      </div>

    </div>
  );
}