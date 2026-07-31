import {
  Database,
  Folder,
  Globe,
  HardDrive,
  Search,
  X,
} from "lucide-react";
import {
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { useNavigate } from "react-router-dom";

import KnowledgeSourceCard from "./KnowledgeSourceCard";

type Props = {
  open: boolean;
  onClose: () => void;
};

const sources = [
  {
    title: "Google Drive",
    description:
      "Connect and sync Google Workspace files.",
    icon: (
      <HardDrive
        size={26}
        className="text-violet-600"
      />
    ),
    status: "Connected" as const,
    route: "/connections/google-drive",
  },
  {
    title: "Local Documents",
    description:
      "Manage uploaded PDFs, DOCX and Excel files.",
    icon: (
      <Folder
        size={26}
        className="text-blue-600"
      />
    ),
    status: "Active" as const,
    route: "/documents",
  },
  {
    title: "SQL Database",
    description:
      "PostgreSQL, MySQL and SQL Server.",
    icon: (
      <Database
        size={26}
        className="text-gray-600"
      />
    ),
    status: "Coming Soon" as const,
    route: "/connections/sql",
  },
  {
    title: "MongoDB",
    description:
      "Enterprise document database.",
    icon: (
      <Database
        size={26}
        className="text-green-600"
      />
    ),
    status: "Coming Soon" as const,
    route: "/connections/mongodb",
  },
  {
    title: "Website",
    description:
      "Index websites for AI search.",
    icon: (
      <Globe
        size={26}
        className="text-sky-600"
      />
    ),
    status: "Coming Soon" as const,
    route: "/connections/website",
  },
  {
    title: "OneDrive",
    description:
      "Microsoft OneDrive integration.",
    icon: (
      <HardDrive
        size={26}
        className="text-blue-500"
      />
    ),
    status: "Coming Soon" as const,
    route: "/connections/onedrive",
  },
];

export default function KnowledgeSourcesModal({
  open,
  onClose,
}: Props) {
  const navigate = useNavigate();

  const [search, setSearch] = useState("");

  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!open) return;

    document.body.style.overflow = "hidden";

    setTimeout(() => {
        inputRef.current?.focus();
    }, 100);

    const handleKeyDown = (
      event: KeyboardEvent
    ) => {
      if (event.key === "Escape") {
        onClose();
      }
    };

    window.addEventListener(
      "keydown",
      handleKeyDown
    );

    return () => {
      document.body.style.overflow = "";

      window.removeEventListener(
        "keydown",
        handleKeyDown
      );
    };
  }, [open, onClose]);

  const filteredSources = useMemo(() => {
    if (!search.trim()) {
        return sources;
    }

    const keyword = search.toLowerCase();

    return sources.filter((item) =>
        `${item.title} ${item.description}`
        .toLowerCase()
        .includes(keyword)
    );
    }, [search]);

  const handleNavigate = (
    route: string
  ) => {
    onClose();
    navigate(route);
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-[999]">

      {/* Overlay */}

      <div
        onClick={onClose}
        className="absolute inset-0 bg-slate-900/40 backdrop-blur-sm"
      />

      {/* Modal */}

      <div
        className="
          absolute
          left-1/2
          top-1/2
          w-full
          max-w-[980px]
          -translate-x-1/2
          -translate-y-1/2
          overflow-hidden
          rounded-3xl
          bg-white
          shadow-[0_30px_80px_rgba(0,0,0,0.18)]
        "
      >

        {/* Header */}

        <div className="flex items-center justify-between border-b border-gray-200 px-6 py-5">

          <div>

            <h2 className="text-2xl font-bold">
            Knowledge Sources

            <span className="ml-2 text-base font-medium text-gray-400">
                ({sources.length})
            </span>
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Connect your enterprise
              knowledge sources for AI.
            </p>

          </div>

          <div className="flex items-center gap-3">

            <button
            onClick={onClose}
            type="button"
              className="
                rounded-xl
                border
                border-violet-300
                px-4
                py-2
                text-sm
                font-medium
                text-violet-600
                transition
                hover:bg-violet-50
              "
            >
              Request Integration
            </button>

            <button
              onClick={onClose}
              type="button"
              className="
                rounded-xl
                p-2
                transition
                hover:bg-gray-100
              "
            >
              <X size={20} />
            </button>

          </div>

        </div>

        {/* Search */}

        <div className="border-b border-gray-100 px-6 py-4">

          <div className="relative">

            <Search
              size={18}
              className="absolute left-4 top-3.5 text-gray-400"
            />

            <input
              type="text"
              ref={inputRef}
              placeholder="Search knowledge sources..."
              value={search}
              onChange={(e) =>
                setSearch(e.target.value)
              }
              className="
                w-full
                rounded-xl
                border
                border-gray-200
                py-3
                pl-11
                pr-4
                text-sm
                outline-none
                transition
                focus:border-violet-500
              "
            />

          </div>

        </div>

        {/* Card Grid starts here in */}

        <div className="max-h-[520px] overflow-y-auto p-6">

          {filteredSources.length === 0 ? (

            <div className="flex h-72 flex-col items-center justify-center">

              <Search
                size={40}
                className="text-gray-300"
              />

                <div className="flex h-72 flex-col items-center justify-center">

                    <Search
                        size={48}
                        className="text-gray-300"
                    />

                    <h3 className="mt-5 text-lg font-semibold text-gray-900">
                        No matching integrations
                    </h3>

                    <p className="mt-2 max-w-xs text-center text-sm text-gray-500">
                        We couldn't find any integrations matching your search.
                    </p>

                </div>

              <p className="mt-2 text-sm text-gray-500">
                Try searching with another keyword.
              </p>

            </div>

          ) : (

            <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3">

              {filteredSources.map((item) => (

                <KnowledgeSourceCard
                key={item.title}
                title={item.title}
                description={item.description}
                icon={item.icon}
                status={item.status}
                disabled={item.status === "Coming Soon"}
                onClick={() => handleNavigate(item.route)}
                />

              ))}

            </div>

          )}

        </div>

      </div>

    </div>
  );
}