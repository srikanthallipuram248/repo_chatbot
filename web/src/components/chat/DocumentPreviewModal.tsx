import { X, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";

import { getAccessToken } from "@/api/apiClient";
import type { ChatSource } from "@/types/chat.types";

interface Props {
  open: boolean;
  source: ChatSource | null;
  onClose: () => void;
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

export default function DocumentPreviewModal({
  open,
  source,
  onClose,
}: Props) {
  const [loading, setLoading] = useState(false);
  const [blobUrl, setBlobUrl] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (!open || !source?.document_id) {
      return;
    }

    const currentSource = source;
    let objectUrl = "";

    const loadPreview = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await fetch(
          `${API_BASE_URL}/documents/${currentSource.document_id}/preview`,
          {
            headers: {
              Authorization: `Bearer ${getAccessToken()}`,
            },
          },
        );

        if (!response.ok) {
          throw new Error("Unable to load document preview.");
        }

        const blob = await response.blob();

        objectUrl = URL.createObjectURL(blob);

        setBlobUrl(objectUrl);
      } catch (err) {
        if (err instanceof Error) {
          setError(err.message);
        } else {
          setError("Unable to preview document.");
        }
      } finally {
        setLoading(false);
      }
    };

    loadPreview();

    return () => {
      if (objectUrl) {
        URL.revokeObjectURL(objectUrl);
      }

      setBlobUrl("");
      setError("");
    };
  }, [open, source]);

  if (!open || !source) {
    return null;
  }

  const currentSource = source;

  const fileType = (
    currentSource.mime_type ?? ""
  ).toLowerCase();

  return (
    <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/60 backdrop-blur-sm">
      <div className="relative flex h-[92vh] w-[95vw] max-w-7xl flex-col overflow-hidden rounded-2xl bg-white shadow-2xl">

        {/* Header */}

        <div className="flex items-center justify-between border-b px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold">
              {currentSource.filename ??
                currentSource.title ??
                "Document Preview"}
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              {currentSource.mime_type}
            </p>
          </div>

          <button
            onClick={onClose}
            className="rounded-lg p-2 hover:bg-gray-100"
          >
            <X size={22} />
          </button>
        </div>

        {/* Loading */}

        {loading && (
          <div className="flex flex-1 items-center justify-center">
            <Loader2
              size={40}
              className="animate-spin text-blue-600"
            />
          </div>
        )}

        {/* Error */}

        {!loading && error && (
          <div className="flex flex-1 items-center justify-center">
            <div className="text-center">
              <h3 className="text-lg font-semibold text-red-600">
                Preview Failed
              </h3>

              <p className="mt-2 text-gray-500">
                {error}
              </p>
            </div>
          </div>
        )}

        {/* Preview */}

        {!loading && !error && blobUrl && (
          <div className="flex-1 overflow-hidden bg-gray-100">

            {fileType.includes("pdf") && (
              <iframe
                src={blobUrl}
                title="PDF Preview"
                className="h-full w-full border-0"
              />
            )}

            {(fileType.includes("png") ||
              fileType.includes("jpg") ||
              fileType.includes("jpeg") ||
              fileType.includes("gif") ||
              fileType.includes("webp")) && (
              <div className="flex h-full items-center justify-center">
                <img
                  src={blobUrl}
                  alt="preview"
                  className="max-h-full max-w-full object-contain"
                />
              </div>
            )}

            {(fileType.includes("text") ||
              fileType.includes("markdown") ||
              fileType.includes("json")) && (
              <iframe
                src={blobUrl}
                title="Text Preview"
                className="h-full w-full bg-white"
              />
            )}

            {(fileType.includes("word") ||
              fileType.includes("officedocument") ||
              fileType.includes("excel") ||
              fileType.includes("spreadsheet") ||
              fileType.includes("presentation")) && (
              <div className="flex h-full flex-col items-center justify-center gap-5">
                <h3 className="text-xl font-semibold">
                  Preview not available
                </h3>

                <p className="text-gray-500">
                  This document cannot be displayed in the browser.
                </p>

                <a
                  href={blobUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="rounded-lg bg-blue-600 px-5 py-3 font-medium text-white hover:bg-blue-700"
                >
                  Open Document
                </a>
              </div>
            )}

            {!fileType && (
              <div className="flex h-full flex-col items-center justify-center gap-5">
                <h3 className="text-xl font-semibold">
                  Download Document
                </h3>

                <a
                  href={blobUrl}
                  download
                  className="rounded-lg bg-blue-600 px-5 py-3 text-white"
                >
                  Download
                </a>
              </div>
            )}
          </div>
        )}

      </div>
    </div>
  );
}