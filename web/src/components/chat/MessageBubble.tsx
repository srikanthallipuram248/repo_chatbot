interface MessageBubbleProps {
  role: "user" | "assistant";
  message: string;
}

export default function MessageBubble({
  role,
  message,
}: MessageBubbleProps) {
  const isUser = role === "user";

  if (!isUser) {
    return (
      <div className="whitespace-pre-wrap break-words">
        {message}
      </div>
    );
  }

  return (
    <div className="flex justify-end">
      <div
        className="
          w-fit
          max-w-[80%]
          lg:max-w-[70%]

          whitespace-pre-wrap
          break-words

          rounded-[28px]
          rounded-tr-lg

          bg-gradient-to-br
          from-violet-600
          via-violet-500
          to-purple-500

          px-5
          py-3.5

          text-[15px]
          leading-6
          font-medium
          text-white

          shadow-lg
          shadow-violet-500/20

          transition-all
          duration-200

          hover:-translate-y-0.5
          hover:shadow-xl
        "
      >
        {message}
      </div>
    </div>
  );
}