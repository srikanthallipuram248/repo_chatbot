import {
  MessageSquare,
  FolderOpen,
  FileText,
  BarChart3,
} from "lucide-react";

import { useNavigate } from "react-router-dom";

import QuickActionCard from "./QuickActionCard";

export default function QuickActions() {
  const navigate = useNavigate();

  const actions = [
    {
      title: "AI Chat",
      subtitle: "Ask AI anything",
      icon: MessageSquare,
      color: "bg-violet-100 text-violet-600",
      path: "/chat",
    },
    {
      title: "Documents",
      subtitle: "Upload & Manage",
      icon: FolderOpen,
      color: "bg-blue-100 text-blue-600",
      path: "/documents",
    },
    {
      title: "Reports",
      subtitle: "Generate Reports",
      icon: FileText,
      color: "bg-green-100 text-green-600",
      path: "/reports",
    },
    {
      title: "Analytics",
      subtitle: "Business Insights",
      icon: BarChart3,
      color: "bg-pink-100 text-pink-600",
      path: "/analytics",
    },
  ];

  return (
    <div className="mx-auto mt-12 max-w-6xl">

      <h2 className="mb-6 text-2xl font-bold">
        Quick Actions
      </h2>

      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">

        {actions.map((item) => (
          <QuickActionCard
            key={item.title}
            title={item.title}
            subtitle={item.subtitle}
            icon={item.icon}
            color={item.color}
            onClick={() => navigate(item.path)}
          />
        ))}

      </div>

    </div>
  );
}