import {
  FileText,
  MessageSquare,
  BarChart3,
  HardDrive,
  TrendingUp,
  Clock,
} from "lucide-react";

import StatCard from "../../components/dashboard/StatCard";
import RecentChats from "../../components/dashboard/RecentActivity/RecentChats";
import RecentDocuments from "../../components/dashboard/RecentActivity/RecentDocuments";

export default function Dashboard() {
  return (
    <div className="space-y-8">

      {/* Welcome */}

      <div>

        <h1 className="text-4xl font-bold text-gray-900">
          Welcome back, Srikanth 👋
        </h1>

        <p className="mt-2 text-gray-500">
          Here's what's happening in your AI Workspace today.
        </p>

      </div>

      {/* KPI Cards */}

      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">

        <StatCard
          title="Documents"
          value="145"
          subtitle="+12 this week"
          icon={<FileText size={24} />}
        />

        <StatCard
          title="AI Chats"
          value="328"
          subtitle="+24 today"
          icon={<MessageSquare size={24} />}
        />

        <StatCard
          title="Reports"
          value="56"
          subtitle="Generated"
          icon={<BarChart3 size={24} />}
        />

        <StatCard
          title="Storage"
          value="72%"
          subtitle="18 GB / 25 GB"
          icon={<HardDrive size={24} />}
        />

      </div>

      {/* Analytics */}

      <div className="grid gap-6 lg:grid-cols-3">

        <div className="rounded-3xl bg-white p-8 shadow-sm lg:col-span-2">

          <div className="flex items-center justify-between">

            <h2 className="text-xl font-semibold">
              AI Usage
            </h2>

            <TrendingUp className="text-violet-600" />

          </div>

          <div className="mt-10 flex h-64 items-center justify-center rounded-2xl border-2 border-dashed border-gray-200">

            <p className="text-gray-400">
              Chart will be connected later
            </p>

          </div>

        </div>

        <div className="rounded-3xl bg-white p-8 shadow-sm">

          <div className="flex items-center justify-between">

            <h2 className="text-xl font-semibold">
              Storage
            </h2>

            <HardDrive className="text-violet-600" />

          </div>

          <div className="mt-8">

            <div className="h-3 rounded-full bg-gray-200">

              <div className="h-3 w-[72%] rounded-full bg-violet-600"></div>

            </div>

            <p className="mt-4 text-sm text-gray-500">

              18 GB of 25 GB used

            </p>

          </div>

        </div>

      </div>

      {/* Activity */}

      <div className="grid gap-6 lg:grid-cols-2">

        <div className="rounded-3xl bg-white p-8 shadow-sm">

          <div className="mb-6 flex items-center gap-2">

            <Clock size={20} />

            <h2 className="text-xl font-semibold">
              Recent Chats
            </h2>

          </div>

          <RecentChats />

        </div>

        <div className="rounded-3xl bg-white p-8 shadow-sm">

          <div className="mb-6 flex items-center gap-2">

            <FileText size={20} />

            <h2 className="text-xl font-semibold">
              Recent Documents
            </h2>

          </div>

          <RecentDocuments />

        </div>

      </div>

    </div>
  );
}