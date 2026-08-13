import { useEffect, useState } from "react";
import { Outlet } from "react-router-dom";

import Sidebar from "../components/dashboard/Sidebar";
import Header from "../components/dashboard/Header";


export default function DashboardLayout() {
  /* =========================================================
     DESKTOP SIDEBAR
     false = expanded
     true  = collapsed / icons only
  ========================================================= */

  const [sidebarCollapsed, setSidebarCollapsed] =
    useState(false);


  /* =========================================================
     MOBILE SIDEBAR
  ========================================================= */

  const [mobileSidebarOpen, setMobileSidebarOpen] =
    useState(false);


  /* =========================================================
     DESKTOP TOGGLE
  ========================================================= */

  const toggleSidebar = () => {
    setSidebarCollapsed(
      (current) => !current,
    );
  };


  /* =========================================================
     MOBILE TOGGLE
  ========================================================= */

  const toggleMobileSidebar = () => {
    setMobileSidebarOpen(
      (current) => !current,
    );
  };


  const closeMobileSidebar = () => {
    setMobileSidebarOpen(false);
  };


  /* =========================================================
     CLOSE MOBILE SIDEBAR WHEN SCREEN BECOMES DESKTOP
  ========================================================= */

  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth >= 1024) {
        setMobileSidebarOpen(false);
      }
    };


    window.addEventListener(
      "resize",
      handleResize,
    );


    return () => {
      window.removeEventListener(
        "resize",
        handleResize,
      );
    };
  }, []);


  /* =========================================================
     PREVENT BODY SCROLL WHEN MOBILE SIDEBAR IS OPEN
  ========================================================= */

  useEffect(() => {
    if (!mobileSidebarOpen) {
      document.body.style.overflow = "";
      return;
    }


    document.body.style.overflow = "hidden";


    return () => {
      document.body.style.overflow = "";
    };
  }, [mobileSidebarOpen]);


  return (
    <div
      className="
        flex
        h-[100dvh]
        min-h-0
        w-full
        overflow-hidden
        bg-gradient-to-br
        from-violet-50
        via-white
        to-indigo-50/40
      "
    >

      {/* =====================================================
          DESKTOP SIDEBAR
      ===================================================== */}

      <aside
        className={`
          hidden
          h-full
          shrink-0
          overflow-hidden
          transition-[width]
          duration-300
          ease-in-out
          lg:block

          ${
            sidebarCollapsed
              ? "w-[82px]"
              : "w-[290px]"
          }
        `}
      >
        <Sidebar
          collapsed={sidebarCollapsed}
        />
      </aside>


      {/* =====================================================
          MOBILE BACKDROP + SIDEBAR
      ===================================================== */}

      {mobileSidebarOpen && (
        <>
          {/* Backdrop */}

          <button
            type="button"
            aria-label="Close navigation"
            onClick={closeMobileSidebar}
            className="
              fixed
              inset-0
              z-40
              cursor-default
              bg-slate-950/35
              backdrop-blur-[2px]
              lg:hidden
            "
          />


          {/* Mobile Sidebar */}

          <aside
            className="
              fixed
              inset-y-0
              left-0
              z-50
              h-[100dvh]
              w-[290px]
              overflow-hidden
              shadow-2xl
              lg:hidden
            "
          >
            <Sidebar
              collapsed={false}
              onNavigate={closeMobileSidebar}
            />
          </aside>
        </>
      )}


      {/* =====================================================
          MAIN APPLICATION
      ===================================================== */}

      <div
        className="
          flex
          min-w-0
          flex-1
          flex-col
          overflow-hidden
        "
      >

        {/* ===================================================
            HEADER
        =================================================== */}

        <Header
          sidebarCollapsed={sidebarCollapsed}
          onToggleSidebar={toggleSidebar}
          onToggleMobileSidebar={
            toggleMobileSidebar
          }
          mobileSidebarOpen={
            mobileSidebarOpen
          }
        />


        {/* ===================================================
            PAGE CONTENT

            IMPORTANT:
            Only this area scrolls.
            The application itself does NOT scroll.
        =================================================== */}

        <main
          className="
            min-h-0
            flex-1
            overflow-x-hidden
            overflow-y-auto
            overscroll-contain
            bg-transparent
            px-4
            py-5
            sm:px-6
            sm:py-6
            lg:px-7
            lg:py-7
            xl:px-9
            xl:py-8
          "
        >

          <div
            className="
              mx-auto
              w-full
              max-w-[1400px]
            "
          >
            <Outlet />
          </div>

        </main>

      </div>

    </div>
  );
}