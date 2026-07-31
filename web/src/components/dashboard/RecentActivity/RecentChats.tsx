import { MessageSquare } from "lucide-react";

const chats = [
  "Summarize Sustainability Report",
  "Analyze Customer Data",
  "Generate AI Presentation",
  "Create Financial Dashboard",
];

export default function RecentChats() {
  return (
    <div className="rounded-3xl bg-white p-6 shadow-sm">

      <div className="mb-6 flex items-center justify-between">

        <h2 className="text-xl font-semibold">
          Recent AI Chats
        </h2>

        <button className="text-sm text-violet-600">
          View All
        </button>

      </div>

      <div className="space-y-4">

        {chats.map((chat) => (
          <div
            key={chat}
            className="flex items-center gap-4 rounded-2xl border border-gray-100 p-4 hover:bg-gray-50"
          >

            <div className="rounded-xl bg-violet-100 p-3 text-violet-600">
              <MessageSquare size={20} />
            </div>

            <div>

              <h4 className="font-medium">
                {chat}
              </h4>

              <p className="text-sm text-gray-500">
                Open conversation
              </p>

            </div>

          </div>
        ))}

      </div>

    </div>
  );
}