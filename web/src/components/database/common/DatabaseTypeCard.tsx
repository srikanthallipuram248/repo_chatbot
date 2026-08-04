import {
  CheckCircle2,
} from "lucide-react";

interface Props {
  title: string;

  logo: React.ReactNode;

  selected: boolean;

  onClick: () => void;
}

export default function DatabaseTypeCard({
  title,
  logo,
  selected,
  onClick,
}: Props) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={[
        "group",
        "relative",
        "flex",
        "h-40",
        "flex-col",
        "items-center",
        "justify-center",
        "rounded-3xl",
        "border",
        "bg-white",
        "transition-all",
        "duration-300",
        "hover:-translate-y-1",
        "hover:shadow-xl",
        selected
          ? "border-violet-500 ring-4 ring-violet-100"
          : "border-slate-200 hover:border-violet-300",
      ].join(" ")}
    >
      {selected && (
        <div className="absolute right-4 top-4 text-violet-600">
          <CheckCircle2 size={22} />
        </div>
      )}

      <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-50 transition group-hover:scale-110">
        {logo}
      </div>

      <h3 className="text-lg font-semibold text-slate-800">
        {title}
      </h3>
    </button>
  );
}