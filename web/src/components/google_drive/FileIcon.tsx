import {
    File,
    FileSpreadsheet,
    FileText,
    FileType2,
    Image,
} from "lucide-react";

type Props = {
    fileName: string;
    className?: string;
};

export default function FileIcon({
    fileName,
    className = "",
}: Props) {
    const extension = fileName
        .split(".")
        .pop()
        ?.toLowerCase();

    switch (extension) {
        case "pdf":
            return (
                <FileText
                    size={20}
                    className={`text-red-500 ${className}`}
                />
            );

        case "doc":
        case "docx":
            return (
                <FileText
                    size={20}
                    className={`text-blue-600 ${className}`}
                />
            );

        case "xls":
        case "xlsx":
        case "csv":
            return (
                <FileSpreadsheet
                    size={20}
                    className={`text-green-600 ${className}`}
                />
            );

        case "ppt":
        case "pptx":
            return (
                <FileType2
                    size={20}
                    className={`text-orange-500 ${className}`}
                />
            );

        case "jpg":
        case "jpeg":
        case "png":
        case "gif":
        case "webp":
        case "svg":
            return (
                <Image
                    size={20}
                    className={`text-purple-500 ${className}`}
                />
            );

        case "txt":
        case "md":
        case "json":
        case "xml":
        case "yaml":
        case "yml":
            return (
                <File
                    size={20}
                    className={`text-slate-500 ${className}`}
                />
            );

        default:
            return (
                <File
                    size={20}
                    className={`text-gray-500 ${className}`}
                />
            );
    }
}