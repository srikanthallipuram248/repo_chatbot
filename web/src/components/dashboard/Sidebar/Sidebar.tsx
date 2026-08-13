import {
  Home,
  MessageSquare,
  FolderOpen,
  FileText,
  Settings,
  History,
  CircleHelp,
  ChevronDown,
  Bot,
} from "lucide-react";

import {
  useEffect,
  useRef,
  useState,
} from "react";

import SidebarItem from "./SidebarItem";
import ProfileMenu from "./ProfileMenu";


interface SidebarProps {
  collapsed?: boolean;
  onNavigate?: () => void;
}


export default function Sidebar({
  collapsed = false,
  onNavigate,
}: SidebarProps) {
  const [
    openProfile,
    setOpenProfile,
  ] = useState(false);

  const profileRef =
    useRef<HTMLDivElement>(null);


  /* =========================================================
     CLOSE PROFILE MENU WHEN CLICKING OUTSIDE
  ========================================================= */

  useEffect(() => {
    function handleClickOutside(
      event: MouseEvent,
    ) {
      if (
        profileRef.current &&
        !profileRef.current.contains(
          event.target as Node,
        )
      ) {
        setOpenProfile(false);
      }
    }


    document.addEventListener(
      "mousedown",
      handleClickOutside,
    );


    return () => {
      document.removeEventListener(
        "mousedown",
        handleClickOutside,
      );
    };
  }, []);


  /* =========================================================
     CLOSE PROFILE WHEN SIDEBAR COLLAPSES
  ========================================================= */

  useEffect(() => {
    if (collapsed) {
      setOpenProfile(false);
    }
  }, [collapsed]);


  return (
    <aside
      className={`
        relative
        flex
        h-[100dvh]
        shrink-0
        flex-col
        overflow-hidden
        border-r
        border-violet-100
        bg-white
        transition-[width]
        duration-300
        ease-in-out

        ${
          collapsed
            ? "w-[82px]"
            : "w-[290px]"
        }
      `}
    >

      {/* =====================================================
          BRAND / LOGO
      ===================================================== */}

      <div
        className={`
          flex
          h-20
          shrink-0
          items-center
          border-b
          border-violet-100
          transition-all
          duration-300

          ${
            collapsed
              ? "justify-center px-2"
              : "px-6"
          }
        `}
      >
        <div
          className={`
            flex
            min-w-0
            items-center
            transition-all
            duration-300

            ${
              collapsed
                ? "justify-center"
                : "gap-4"
            }
          `}
        >

          {/* Logo */}

          <div
            className="
              flex
              h-12
              w-12
              shrink-0
              items-center
              justify-center
              rounded-2xl
              bg-gradient-to-br
              from-violet-700
              via-indigo-600
              to-purple-700
              shadow-[0_8px_24px_rgba(109,40,217,0.25)]
            "
          >
            <Bot
              size={25}
              strokeWidth={2.1}
              className="text-white"
            />
          </div>


          {/* Brand text */}

          {!collapsed && (
            <div
              className="
                min-w-0
                whitespace-nowrap
                opacity-100
                transition-opacity
                duration-200
              "
            >
              <h2
                className="
                  text-xl
                  font-bold
                  tracking-tight
                  text-slate-900
                "
              >
                Enterprise AI
              </h2>

              <p
                className="
                  text-xs
                  font-medium
                  text-violet-600
                "
              >
                Workspace
              </p>
            </div>
          )}

        </div>
      </div>


      {/* =====================================================
          NAVIGATION
      ===================================================== */}

      <nav
        className="
          sidebar-scroll
          min-h-0
          flex-1
          overflow-x-hidden
          overflow-y-auto
          px-3
          py-6
        "
      >

        {/* ===================================================
            WORKSPACE
        =================================================== */}

        {!collapsed && (
          <p
            className="
              mb-3
              px-3
              text-[11px]
              font-bold
              uppercase
              tracking-wider
              text-slate-400
            "
          >
            Workspace
          </p>
        )}


        <div className="space-y-1">

          <SidebarItem
            icon={Home}
            title="Dashboard"
            path="/dashboard"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

          <SidebarItem
            icon={MessageSquare}
            title="AI Chat"
            path="/chat"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

          <SidebarItem
            icon={FolderOpen}
            title="Documents"
            path="/documents"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

          <SidebarItem
            icon={FileText}
            title="Reports"
            path="/reports"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

        </div>


        {/* ===================================================
            LIBRARY DIVIDER
        =================================================== */}

        <div
          className="
            my-6
            border-t
            border-violet-100
          "
        />


        {!collapsed && (
          <p
            className="
              mb-3
              px-3
              text-[11px]
              font-bold
              uppercase
              tracking-wider
              text-slate-400
            "
          >
            Library
          </p>
        )}


        <div className="space-y-1">

          <SidebarItem
            icon={History}
            title="History"
            path="/history"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

        </div>


        {/* ===================================================
            SYSTEM DIVIDER
        =================================================== */}

        <div
          className="
            my-6
            border-t
            border-violet-100
          "
        />


        {!collapsed && (
          <p
            className="
              mb-3
              px-3
              text-[11px]
              font-bold
              uppercase
              tracking-wider
              text-slate-400
            "
          >
            System
          </p>
        )}


        <div className="space-y-1">

          <SidebarItem
            icon={Settings}
            title="Settings"
            path="/settings"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

          <SidebarItem
            icon={CircleHelp}
            title="Help"
            path="/support"
            collapsed={collapsed}
            onNavigate={onNavigate}
          />

        </div>

      </nav>


      {/* =====================================================
          PROFILE
      ===================================================== */}

      <div
        ref={profileRef}
        className={`
          relative
          shrink-0
          border-t
          border-violet-100
          bg-white
          transition-all
          duration-300

          ${
            collapsed
              ? "p-3"
              : "p-4"
          }
        `}
      >

        <button
          type="button"
          onClick={() =>
            setOpenProfile(
              (current) => !current,
            )
          }
          aria-expanded={openProfile}
          aria-label={
            collapsed
              ? "Open profile menu"
              : undefined
          }
          title={
            collapsed
              ? "Srikanth"
              : undefined
          }
          className={`
            flex
            items-center
            rounded-2xl
            border
            border-transparent
            bg-gradient-to-br
            from-violet-50
            to-indigo-50
            transition-all
            duration-200
            hover:border-violet-200
            hover:from-violet-100
            hover:to-indigo-100
            focus:outline-none
            focus:ring-2
            focus:ring-violet-500/20

            ${
              collapsed
                ? "mx-auto h-12 w-12 justify-center"
                : "w-full gap-3 p-3"
            }
          `}
        >

          {/* Avatar */}

          <img
            src="https://i.pravatar.cc/150?img=12"
            alt="Srikanth"
            className="
              h-10
              w-10
              shrink-0
              rounded-full
              object-cover
              ring-2
              ring-white
              shadow-sm
            "
          />


          {/* User information */}

          {!collapsed && (
            <>
              <div
                className="
                  min-w-0
                  flex-1
                  text-left
                "
              >
                <h3
                  className="
                    truncate
                    text-sm
                    font-bold
                    text-slate-900
                  "
                >
                  Srikanth
                </h3>

                <p
                  className="
                    truncate
                    text-xs
                    text-slate-500
                  "
                >
                  Administrator
                </p>
              </div>


              <ChevronDown
                size={17}
                className={`
                  shrink-0
                  text-slate-400
                  transition-transform
                  duration-200

                  ${
                    openProfile
                      ? "rotate-180"
                      : ""
                  }
                `}
              />
            </>
          )}

        </button>


        {/* ===================================================
            PROFILE MENU
        =================================================== */}

        <ProfileMenu
          open={openProfile}
          onClose={() =>
            setOpenProfile(false)
          }
        />

      </div>

    </aside>
  );
}