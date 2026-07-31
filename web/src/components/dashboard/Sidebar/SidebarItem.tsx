import type { LucideIcon } from "lucide-react";
import { NavLink } from "react-router-dom";

interface SidebarItemProps {
  icon: LucideIcon;
  title: string;
  path: string;
}

export default function SidebarItem({
  icon: Icon,
  title,
  path,
}: SidebarItemProps) {
  return (
    <NavLink
      to={path}
      end
      className={({ isActive }) =>
        `
        relative
        flex
        items-center
        gap-4
        rounded-2xl
        px-5
        py-3.5
        transition-all
        duration-200

        ${
          isActive
            ? "bg-violet-50 text-violet-700 shadow-sm"
            : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
        }
        `
      }
    >
      {({ isActive }) => (
        <>
          {/* Active Indicator */}

          {isActive && (
            <div className="absolute left-0 top-2 bottom-2 w-1 rounded-r-full bg-violet-600" />
          )}

          <Icon
            size={21}
            strokeWidth={2.2}
            className={`
              transition-colors
              ${
                isActive
                  ? "text-violet-600"
                  : "text-slate-500"
              }
            `}
          />

          <span className="flex-1 text-[15px] font-medium">
            {title}
          </span>
        </>
      )}
    </NavLink>
  );
}