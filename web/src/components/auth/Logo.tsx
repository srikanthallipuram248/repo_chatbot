export default function Logo() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-violet-600 text-white font-bold">
        AI
      </div>

      <div>
        <h2 className="text-xl font-bold text-white">
          AI Chatbot
        </h2>

        <p className="text-sm text-violet-100">
          Enterprise Assistant
        </p>
      </div>
    </div>
  );
}