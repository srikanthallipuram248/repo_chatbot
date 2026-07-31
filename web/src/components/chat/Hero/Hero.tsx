import { Sparkles } from "lucide-react";

export default function Hero() {
  return (
    <div className="flex flex-col items-center text-center">

      <div className="inline-flex items-center gap-2 rounded-full bg-violet-100 px-5 py-2 text-sm font-semibold text-violet-700">

        <Sparkles size={16} />

        Good Morning, Srikanth

      </div>

      <h1 className="mt-10 text-6xl font-bold tracking-tight text-gray-900">
        What would you like
        <br />
        to create today?
      </h1>

      <p className="mt-5 max-w-3xl text-lg text-gray-500">
        Upload documents, chat with AI, generate reports
        and analyze enterprise data.
      </p>

    </div>
  );
}