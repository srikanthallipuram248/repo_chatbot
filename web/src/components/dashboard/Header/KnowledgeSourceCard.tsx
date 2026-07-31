import { ChevronRight } from "lucide-react";

type Props = {
  title: string;
  description: string;
  icon: React.ReactNode;
  status: "Connected" | "Active" | "Coming Soon";
  onClick: () => void;
  disabled?: boolean;
};

const statusStyles = {
  Connected:
    "bg-green-100 text-green-700 border border-green-200",
  Active:
    "bg-blue-100 text-blue-700 border border-blue-200",
  "Coming Soon":
    "bg-gray-100 text-gray-600 border border-gray-200",
};

export default function KnowledgeSourceCard({
  title,
  description,
  icon,
  status,
  onClick,
  disabled = false,
}: Props) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={!disabled ? onClick : undefined}
      className={`
        group
        w-full
        rounded-2xl
        border
        border-gray-200
        bg-white
        p-5
        text-left
        transition-all
        duration-200
        ${
          disabled
            ? "cursor-not-allowed opacity-70"
            : "hover:-translate-y-1 hover:border-violet-400 hover:shadow-lg"
        }
      `}
    >
      {/* Top */}

      <div className="flex items-start justify-between">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-violet-50">
          {icon}
        </div>

        {!disabled && (
          <ChevronRight
            size={18}
            className="
              text-gray-400
              transition-all
              duration-200
              group-hover:translate-x-1
              group-hover:text-violet-600
            "
          />
        )}
      </div>

      {/* Title */}

      <h3 className="mt-4 text-base font-semibold text-gray-900">
        {title}
      </h3>

      {/* Description */}

      <p className="mt-2 min-h-[40px] text-sm leading-5 text-gray-500">
        {description}
      </p>

      {/* Status */}

      <div className="mt-5">
        <span
          className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-semibold ${statusStyles[status]}`}
        >
          {status}
        </span>
      </div>
    </button>
  );
}