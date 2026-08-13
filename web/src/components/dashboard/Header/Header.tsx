import {
  Link2,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  X,
} from "lucide-react";

import { useState } from "react";

import AIModeToggle from "./AIModeToggle";
import KnowledgeSourcesModal from "./KnowledgeSourcesModal";


interface HeaderProps {
  sidebarCollapsed: boolean;
  onToggleSidebar: () => void;

  onToggleMobileSidebar: () => void;
  mobileSidebarOpen: boolean;
}


export default function Header({
  sidebarCollapsed,
  onToggleSidebar,
  onToggleMobileSidebar,
  mobileSidebarOpen,
}: HeaderProps) {
  const [
    showKnowledgeSources,
    setShowKnowledgeSources,
  ] = useState(false);


  return (
    <>
      <header
        className="
          sticky
          top-0
          z-30
          flex
          h-16
          shrink-0
          items-center
          justify-between
          border-b
          border-violet-100
          bg-white/95
          px-4
          shadow-[0_1px_12px_rgba(109,40,217,0.06)]
          backdrop-blur-xl
          sm:h-[72px]
          sm:px-6
          lg:h-20
          lg:px-8
        "
      >

        {/* =====================================================
            LEFT SIDE
        ===================================================== */}

        <div
          className="
            flex
            min-w-0
            items-center
            gap-3
          "
        >

          {/* ===================================================
              DESKTOP SIDEBAR TOGGLE
          =================================================== */}

          <button
            type="button"
            onClick={onToggleSidebar}
            aria-label={
              sidebarCollapsed
                ? "Expand sidebar"
                : "Collapse sidebar"
            }
            aria-expanded={!sidebarCollapsed}
            title={
              sidebarCollapsed
                ? "Expand sidebar"
                : "Collapse sidebar"
            }
            className="
              hidden
              h-10
              w-10
              shrink-0
              items-center
              justify-center
              rounded-xl
              border
              border-violet-100
              bg-white
              text-slate-600
              shadow-sm
              transition-all
              duration-200
              hover:border-violet-300
              hover:bg-violet-50
              hover:text-violet-700
              hover:shadow-md
              focus:outline-none
              focus:ring-2
              focus:ring-violet-500/20
              lg:flex
            "
          >
            {sidebarCollapsed ? (
              <PanelLeftOpen
                size={20}
                strokeWidth={2.2}
              />
            ) : (
              <PanelLeftClose
                size={20}
                strokeWidth={2.2}
              />
            )}
          </button>


          {/* ===================================================
              MOBILE SIDEBAR TOGGLE
          =================================================== */}

          <button
            type="button"
            onClick={onToggleMobileSidebar}
            aria-label={
              mobileSidebarOpen
                ? "Close navigation"
                : "Open navigation"
            }
            aria-expanded={mobileSidebarOpen}
            title={
              mobileSidebarOpen
                ? "Close navigation"
                : "Open navigation"
            }
            className="
              flex
              h-10
              w-10
              shrink-0
              items-center
              justify-center
              rounded-xl
              border
              border-violet-100
              bg-white
              text-slate-600
              shadow-sm
              transition-all
              duration-200
              hover:border-violet-300
              hover:bg-violet-50
              hover:text-violet-700
              hover:shadow-md
              focus:outline-none
              focus:ring-2
              focus:ring-violet-500/20
              lg:hidden
            "
          >
            {mobileSidebarOpen ? (
              <X
                size={20}
                strokeWidth={2.2}
              />
            ) : (
              <Menu
                size={20}
                strokeWidth={2.2}
              />
            )}
          </button>


          {/* ===================================================
              MOBILE BRAND
          =================================================== */}

          <div
            className="
              min-w-0
              lg:hidden
            "
          >
            <p
              className="
                truncate
                text-sm
                font-bold
                leading-5
                text-slate-900
                sm:text-base
              "
            >
              Enterprise AI
            </p>

            <p
              className="
                text-[10px]
                font-medium
                leading-4
                text-violet-600
                sm:text-xs
              "
            >
              Workspace
            </p>
          </div>

        </div>


        {/* =====================================================
            RIGHT SIDE
        ===================================================== */}

        <div
          className="
            flex
            shrink-0
            items-center
            gap-2
            sm:gap-3
            lg:gap-5
          "
        >

          {/* ===================================================
              KNOWLEDGE SOURCES
          =================================================== */}

          <button
            type="button"
            onClick={() =>
              setShowKnowledgeSources(true)
            }
            title="Knowledge Sources"
            className="
              group
              inline-flex
              h-10
              items-center
              gap-2
              rounded-xl
              border
              border-violet-100
              bg-white
              px-3
              text-xs
              font-semibold
              text-slate-700
              shadow-sm
              transition-all
              duration-200
              hover:border-violet-300
              hover:bg-violet-50
              hover:text-violet-700
              hover:shadow-md
              focus:outline-none
              focus:ring-2
              focus:ring-violet-500/20
              sm:h-11
              sm:px-4
              sm:text-sm
              lg:px-5
            "
          >
            <Link2
              size={17}
              strokeWidth={2.2}
              className="
                shrink-0
                text-violet-600
                transition-transform
                duration-200
                group-hover:scale-105
              "
            />

            <span className="hidden sm:inline">
              Knowledge Sources
            </span>
          </button>


          {/* ===================================================
              AI MODE
          =================================================== */}

          <AIModeToggle />

        </div>

      </header>


      {/* =====================================================
          KNOWLEDGE SOURCES MODAL
      ===================================================== */}

      <KnowledgeSourcesModal
        open={showKnowledgeSources}
        onClose={() =>
          setShowKnowledgeSources(false)
        }
      />
    </>
  );
}