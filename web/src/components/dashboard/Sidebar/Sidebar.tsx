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

import { useEffect, useRef, useState } from "react";

import SidebarItem from "./SidebarItem";
import ProfileMenu from "./ProfileMenu";

export default function Sidebar() {
  const [openProfile, setOpenProfile] = useState(false);

  const profileRef = useRef<HTMLDivElement>(null);

  // Close popup when clicking outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (
        profileRef.current &&
        !profileRef.current.contains(event.target as Node)
      ) {
        setOpenProfile(false);
      }
    }

    document.addEventListener("mousedown", handleClickOutside);

    return () =>
      document.removeEventListener(
        "mousedown",
        handleClickOutside
      );
  }, []);

  return (
    <aside className="relative flex h-screen w-[290px] flex-col border-r border-slate-200 bg-white">

      {/* Logo */}

      <div className="border-b border-slate-100 px-7 py-7">

        <div className="flex items-center gap-4">

          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-r from-violet-600 to-indigo-600 shadow-lg">

            <Bot
              className="text-white"
              size={28}
            />

          </div>

          <div>

            <h2 className="text-2xl font-bold text-slate-900">
              Enterprise AI
            </h2>

            <p className="text-sm text-slate-500">
              Workspace
            </p>

          </div>

        </div>

      </div>

      {/* Navigation */}

      <div className="sidebar-scroll flex-1 overflow-y-auto px-5 py-6">

        <p className="mb-3 px-4 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Workspace
        </p>

        <div className="space-y-1">

          <SidebarItem
            icon={Home}
            title="Dashboard"
            path="/dashboard"
          />

          <SidebarItem
            icon={MessageSquare}
            title="AI Chat"
            path="/chat"
          />

          <SidebarItem
            icon={FolderOpen}
            title="Documents"
            path="/documents"
          />

          <SidebarItem
            icon={FileText}
            title="Reports"
            path="/reports"
          />

        </div>

        <div className="my-8 border-t border-slate-200" />

        <p className="mb-3 px-4 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Library
        </p>

        <div className="space-y-1">

          <SidebarItem
            icon={History}
            title="History"
            path="/history"
          />

        </div>

        <div className="my-8 border-t border-slate-200" />

        <p className="mb-3 px-4 text-xs font-semibold uppercase tracking-wider text-slate-400">
          System
        </p>

        <div className="space-y-1">

          <SidebarItem
            icon={Settings}
            title="Settings"
            path="/settings"
          />

          <SidebarItem
            icon={CircleHelp}
            title="Help"
            path="/support"
          />

        </div>

      </div>

      {/* User */}

      <div
        ref={profileRef}
        className="relative border-t border-slate-200 p-5"
      >

        <button
          onClick={() => setOpenProfile(!openProfile)}
          className="
            flex
            w-full
            items-center
            gap-3
            rounded-2xl
            bg-slate-50
            p-3
            transition
            hover:bg-slate-100
          "
        >

          <img
            src="https://i.pravatar.cc/150?img=12"
            alt="avatar"
            className="h-12 w-12 rounded-full"
          />

          <div className="flex-1 text-left">

            <h3 className="font-semibold text-slate-900">
              Srikanth
            </h3>

            <p className="text-sm text-slate-500">
              Administrator
            </p>

          </div>

          <ChevronDown
            size={18}
            className={`text-slate-400 transition-transform ${
              openProfile ? "rotate-180" : ""
            }`}
          />

        </button>

        <ProfileMenu
          open={openProfile}
          onClose={() => setOpenProfile(false)}
        />

      </div>

    </aside>
  );
}