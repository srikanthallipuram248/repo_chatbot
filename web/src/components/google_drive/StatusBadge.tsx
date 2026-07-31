import {
    AlertCircle,
    CheckCircle2,
    Clock3,
    Upload,
    XCircle,
} from "lucide-react";

type Status =
    | "Uploaded"
    | "Indexed"
    | "Indexing"
    | "Failed";

type Props = {
    status: Status;
};

export default function StatusBadge({
    status,
}: Props) {
    switch (status) {
        case "Indexed":
            return (
                <span className="inline-flex items-center gap-2 rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-700">
                    <CheckCircle2 size={14} />
                    Indexed
                </span>
            );

        case "Uploaded":
            return (
                <span className="inline-flex items-center gap-2 rounded-full bg-blue-100 px-3 py-1 text-xs font-medium text-blue-700">
                    <Upload size={14} />
                    Uploaded
                </span>
            );

        case "Indexing":
            return (
                <span className="inline-flex items-center gap-2 rounded-full bg-amber-100 px-3 py-1 text-xs font-medium text-amber-700">
                    <Clock3 size={14} />
                    Indexing
                </span>
            );

        case "Failed":
            return (
                <span className="inline-flex items-center gap-2 rounded-full bg-red-100 px-3 py-1 text-xs font-medium text-red-700">
                    <XCircle size={14} />
                    Failed
                </span>
            );

        default:
            return (
                <span className="inline-flex items-center gap-2 rounded-full bg-gray-100 px-3 py-1 text-xs font-medium text-gray-700">
                    <AlertCircle size={14} />
                    Unknown
                </span>
            );
    }
}