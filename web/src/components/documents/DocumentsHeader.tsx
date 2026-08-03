import {
  FolderOpen,
  Upload,
} from "lucide-react";

interface Props {
  onUpload?: () => void;
}

export default function DocumentsHeader({
  onUpload,
}: Props) {
  return (
    <div className="mb-8 flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">

      <div className="flex items-center gap-4">

        <div
          className="
            flex
            h-16
            w-16
            items-center
            justify-center
            rounded-2xl
            bg-gradient-to-br
            from-violet-600
            to-indigo-600
            text-white
            shadow-lg
          "
        >
          <FolderOpen size={30} />
        </div>

        <div>
          <h1 className="text-4xl font-bold text-slate-900">
            Documents
          </h1>

          <p className="mt-2 text-slate-500">
            Upload, organize and chat with your enterprise knowledge.
          </p>
        </div>

      </div>

      <button
        onClick={onUpload}
        className="
          inline-flex
          items-center
          gap-2
          rounded-xl
          bg-gradient-to-r
          from-violet-600
          to-indigo-600
          px-6
          py-3
          font-semibold
          text-white
          shadow-lg
          transition-all
          hover:scale-105
        "
      >
        <Upload size={18} />
        Upload Documents
      </button>

    </div>
  );
}