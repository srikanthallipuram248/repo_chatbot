import { Link2 } from "lucide-react";
import { useState } from "react";

import AIModeToggle from "./AIModeToggle";
import KnowledgeSourcesModal from "./KnowledgeSourcesModal";

export default function Header() {
  const [showKnowledgeSources, setShowKnowledgeSources] =
    useState(false);

  return (
    <>
      <header className="sticky top-0 z-40 flex h-20 items-center justify-end border-b border-gray-200 bg-white px-8">
        <div className="flex items-center gap-6">

          {/* Knowledge Sources */}

          <button
            type="button"
            onClick={() => setShowKnowledgeSources(true)}
            className="
              inline-flex
              items-center
              gap-2
              rounded-xl
              border
              border-gray-200
              bg-white
              px-5
              py-3
              text-sm
              font-semibold
              text-gray-700
              shadow-sm
              transition-all
              duration-200
              hover:border-violet-500
              hover:bg-violet-50
              hover:text-violet-600
            "
          >
            <Link2 size={18} />
            <span>Knowledge Sources</span>
          </button>

          {/* AI Mode */}

          <AIModeToggle />

        </div>
      </header>

      <KnowledgeSourcesModal
        open={showKnowledgeSources}
        onClose={() =>
          setShowKnowledgeSources(false)
        }
      />
    </>
  );
}