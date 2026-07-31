import { FileText, Download } from "lucide-react";

const documents = [
  {
    name: "Sustainability_Report_2026.pdf",
    size: "2.4 MB",
    time: "2 mins ago",
  },
  {
    name: "Financial_Report.xlsx",
    size: "1.8 MB",
    time: "10 mins ago",
  },
  {
    name: "Project_Presentation.pptx",
    size: "4.1 MB",
    time: "25 mins ago",
  },
  {
    name: "Customer_Master.csv",
    size: "890 KB",
    time: "Yesterday",
  },
];

export default function RecentDocuments() {
  return (
    <div className="rounded-3xl bg-white p-6 shadow-sm">

      <div className="mb-6 flex items-center justify-between">

        <h2 className="text-xl font-semibold">
          Recent Documents
        </h2>

        <button className="text-sm text-violet-600">
          View All
        </button>

      </div>

      <div className="space-y-4">

        {documents.map((doc) => (
          <div
            key={doc.name}
            className="flex items-center justify-between rounded-2xl border border-gray-100 p-4 hover:bg-gray-50"
          >
            <div className="flex items-center gap-4">

              <div className="rounded-xl bg-violet-100 p-3 text-violet-600">
                <FileText size={20} />
              </div>

              <div>

                <h4 className="font-medium">
                  {doc.name}
                </h4>

                <p className="text-sm text-gray-500">
                  {doc.size} • {doc.time}
                </p>

              </div>

            </div>

            <Download
              className="cursor-pointer text-gray-400 hover:text-violet-600"
              size={18}
            />

          </div>
        ))}

      </div>

    </div>
  );
}