import type { InputProps } from "./input.types";
import { cn } from "../../../utils/cn";

export default function Input({
  label,
  error,
  className,
  ...props
}: InputProps) {
  return (
    <div className="w-full space-y-2">
      {label && (
        <label className="text-sm font-medium text-gray-700">
          {label}
        </label>
      )}

      <input
        className={cn(
          "w-full rounded-xl border border-gray-300 bg-white px-4 py-3",
          "outline-none transition-all duration-200",
          "focus:border-violet-500 focus:ring-2 focus:ring-violet-200",
          error && "border-red-500 focus:ring-red-200",
          className
        )}
        {...props}
      />

      {error && (
        <p className="text-sm text-red-500">
          {error}
        </p>
      )}
    </div>
  );
}