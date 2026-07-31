import type { LucideIcon } from "lucide-react";
import { ArrowRight } from "lucide-react";

interface Props {
  title: string;
  subtitle: string;
  icon: LucideIcon;
  color: string;
  onClick: () => void;
}

export default function QuickActionCard({
  title,
  subtitle,
  icon: Icon,
  color,
  onClick,
}: Props) {
  return (
    <button
      onClick={onClick}
      className="
      group
      w-full
      rounded-3xl
      border
      border-gray-200
      bg-white
      p-6
      text-left
      transition-all
      duration-300
      hover:-translate-y-1
      hover:border-violet-300
      hover:shadow-xl
      "
    >
      <div
        className={`mb-5 flex h-14 w-14 items-center justify-center rounded-2xl ${color}`}
      >
        <Icon size={24} />
      </div>

      <h3 className="text-lg font-semibold text-gray-900">
        {title}
      </h3>

      <p className="mt-2 text-sm text-gray-500">
        {subtitle}
      </p>

      <div className="mt-6 flex justify-end">

        <ArrowRight
          size={18}
          className="transition group-hover:translate-x-1"
        />

      </div>
    </button>
  );
}