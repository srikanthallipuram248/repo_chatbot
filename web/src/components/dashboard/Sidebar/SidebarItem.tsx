import type { LucideIcon } from "lucide-react";
import { NavLink } from "react-router-dom";


interface SidebarItemProps {
  icon: LucideIcon;
  title: string;
  path: string;
  collapsed?: boolean;
  onNavigate?: () => void;
}


export default function SidebarItem({
  icon: Icon,
  title,
  path,
  collapsed = false,
  onNavigate,
}: SidebarItemProps) {
  return (
    <NavLink
      to={path}
      end
      onClick={onNavigate}
      title={collapsed ? title : undefined}
      className={({ isActive }) => `
        group
        relative
        flex
        min-h-[46px]
        items-center
        rounded-xl
        transition-all
        duration-200

        ${
          collapsed
            ? "justify-center px-2"
            : "gap-3.5 px-4"
        }

        ${
          isActive
            ? `
              bg-gradient-to-r
              from-violet-50
              to-indigo-50
              text-violet-700
              shadow-sm
            `
            : `
              text-slate-600
              hover:bg-violet-50/70
              hover:text-violet-700
            `
        }
      `}
    >
      {({ isActive }) => (
        <>
          {/* =================================================
              ACTIVE INDICATOR
          ================================================= */}

          {isActive && (
            <span
              className="
                absolute
                left-0
                top-2
                bottom-2
                w-1
                rounded-r-full
                bg-gradient-to-b
                from-violet-700
                via-indigo-600
                to-purple-700
              "
            />
          )}


          {/* =================================================
              ICON
          ================================================= */}

          <Icon
            size={20}
            strokeWidth={
              isActive
                ? 2.4
                : 2
            }
            className={`
              shrink-0
              transition-all
              duration-200

              ${
                isActive
                  ? "text-violet-600"
                  : "text-slate-400 group-hover:text-violet-600"
              }
            `}
          />


          {/* =================================================
              NORMAL LABEL
          ================================================= */}

          {!collapsed && (
            <span
              className={`
                min-w-0
                flex-1
                truncate
                text-sm

                ${
                  isActive
                    ? "font-semibold text-violet-700"
                    : "font-medium text-slate-600"
                }
              `}
            >
              {title}
            </span>
          )}


          {/* =================================================
              ACTIVE DOT
          ================================================= */}

          {!collapsed && isActive && (
            <span
              className="
                h-1.5
                w-1.5
                shrink-0
                rounded-full
                bg-violet-600
              "
            />
          )}


          {/* =================================================
              COLLAPSED TOOLTIP
              
              Appears when mouse enters the icon.
          ================================================= */}

          {collapsed && (
            <span
              role="tooltip"
              className="
                pointer-events-none
                absolute
                left-[calc(100%+12px)]
                top-1/2
                z-[100]
                -translate-y-1/2
                translate-x-[-4px]
                whitespace-nowrap
                rounded-xl
                border
                border-violet-100
                bg-white
                px-3
                py-2
                text-sm
                font-semibold
                text-slate-800
                opacity-0
                shadow-[0_10px_30px_rgba(109,40,217,0.15)]
                transition-all
                duration-150

                group-hover:pointer-events-auto
                group-hover:translate-x-0
                group-hover:opacity-100

                before:absolute
                before:left-[-5px]
                before:top-1/2
                before:h-2.5
                before:w-2.5
                before:-translate-y-1/2
                before:rotate-45
                before:border-l
                before:border-b
                before:border-violet-100
                before:bg-white
              "
            >
              {title}

              {/* Active indicator inside tooltip */}

              {isActive && (
                <span
                  className="
                    ml-2
                    inline-block
                    h-1.5
                    w-1.5
                    -translate-y-px
                    rounded-full
                    bg-gradient-to-r
                    from-violet-700
                    to-indigo-600
                  "
                />
              )}
            </span>
          )}

        </>
      )}
    </NavLink>
  );
}