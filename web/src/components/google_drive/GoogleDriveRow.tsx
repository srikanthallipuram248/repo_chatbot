import { ExternalLink, MoreVertical } from "lucide-react";

import FileIcon from "./FileIcon";

export type GoogleDriveFile = {
    id: string;
    name: string;
    mime_type: string;
    size: number | null;
    modified_time: string | null;
    web_view_link?: string | null;
    is_folder: boolean;
};

type Props = {
    file: GoogleDriveFile;
    checked: boolean;
    onSelect: (id: string) => void;
    onOpen?: (file: GoogleDriveFile) => void;
};

function formatFileSize(size: number | null) {
    if (!size) return "-";

    const units = ["B", "KB", "MB", "GB", "TB"];

    let value = size;
    let index = 0;

    while (value >= 1024 && index < units.length - 1) {
        value /= 1024;
        index++;
    }

    return `${value.toFixed(1)} ${units[index]}`;
}

function formatDate(date: string | null) {
    if (!date) return "-";

    return new Date(date).toLocaleString();
}

export default function GoogleDriveRow({
    file,
    checked,
    onSelect,
    onOpen,
}: Props) {
    return (
        <tr className="border-b border-gray-100 transition-colors hover:bg-gray-50">
            {/* Checkbox */}

            <td className="w-14 px-6 py-4">
                <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => onSelect(file.id)}
                    className="h-4 w-4 rounded border-gray-300"
                />
            </td>

            {/* File */}

            <td className="px-6 py-4">
                <button
                    onClick={() => onOpen?.(file)}
                    className="flex items-center gap-3 text-left"
                >
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-gray-50">
                        <FileIcon fileName={file.name} />
                    </div>

                    <div>
                        <p className="font-medium text-slate-900">
                            {file.name}
                        </p>

                        <p className="text-xs text-gray-500">
                            {file.is_folder ? "Folder" : file.mime_type}
                        </p>
                    </div>
                </button>
            </td>

            {/* Size */}

            <td className="px-6 py-4 text-sm text-gray-600">
                {file.is_folder ? "-" : formatFileSize(file.size)}
            </td>

            {/* Modified */}

            <td className="px-6 py-4 text-sm text-gray-600">
                {formatDate(file.modified_time)}
            </td>

            {/* Open */}

            <td className="px-6 py-4">
                {file.web_view_link ? (
                    <a
                        href={file.web_view_link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-sm text-blue-600 hover:text-blue-700"
                    >
                        <ExternalLink size={16} />
                        Open
                    </a>
                ) : (
                    "-"
                )}
            </td>

            {/* Menu */}

            <td className="w-16 px-6 py-4 text-right">
                <button className="rounded-lg p-2 transition hover:bg-gray-100">
                    <MoreVertical
                        size={18}
                        className="text-gray-500"
                    />
                </button>
            </td>
        </tr>
    );
}