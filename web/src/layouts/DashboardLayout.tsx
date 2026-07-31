import { Outlet } from "react-router-dom";

import Sidebar from "../components/dashboard/Sidebar";
import Header from "../components/dashboard/Header";

export default function DashboardLayout() {
  return (
    <div className="flex h-screen overflow-hidden bg-[#F6F8FC]">

      {/* Sidebar */}
      <Sidebar />

      {/* Right Side */}
      <div className="flex flex-1 flex-col overflow-hidden">

        {/* Header */}
        <Header />

        {/* Page */}
        <main className="flex-1 overflow-y-auto px-9 py-8">
          <div className="mx-auto max-w-[1400px]">
            <Outlet />
          </div>
        </main>

      </div>

    </div>
  );
}