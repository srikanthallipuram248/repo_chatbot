import {
  Check,
  Copy,
  FileText,
  Loader2,
  X,
} from "lucide-react";
import { useEffect, useState } from "react";

import { getAccessToken } from "@/api/apiClient";
import type { ChatSource } from "@/types/chat.types";

interface Props {
  open: boolean;
  source: ChatSource | null;
  onClose: () => void;
}

interface ChunkPreviewResponse {
  document_id: number;
  chunk_id: number;
  page: number | null;
  chunk_index: number;
  content: string;
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

export default function DocumentPreviewModal({
  open,
  source,
  onClose,
}: Props) {
  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [copied, setCopied] =
    useState(false);

  const [chunk, setChunk] =
    useState<ChunkPreviewResponse | null>(
      null,
    );

  useEffect(() => {
    if (!open || !source?.chunk_id) {
      return;
    }

    const loadChunk = async () => {
      try {
        setLoading(true);
        setError("");
        setChunk(null);

        const response = await fetch(
          `${API_BASE_URL}/documents/chunks/${source.chunk_id}`,
          {
            headers: {
              Authorization: `Bearer ${getAccessToken()}`,
            },
          },
        );

        if (!response.ok) {
          throw new Error(
            "Unable to load document content.",
          );
        }

        const data =
          (await response.json()) as ChunkPreviewResponse;

        setChunk(data);
      } catch (err) {
        if (err instanceof Error) {
          setError(err.message);
        } else {
          setError(
            "Unable to load document content.",
          );
        }
      } finally {
        setLoading(false);
      }
    };

    loadChunk();
  }, [open, source]);

  const handleCopy = async () => {
    if (!chunk) {
      return;
    }

    await navigator.clipboard.writeText(
      chunk.content,
    );

    setCopied(true);

    setTimeout(() => {
      setCopied(false);
    }, 2000);
  };

  if (!open || !source) {
    return null;
  }
  return (
  <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/70 backdrop-blur-md">

    <div className="flex h-[90vh] w-[94vw] max-w-7xl overflow-hidden rounded-3xl bg-white shadow-2xl">

      {/* ============================================
          Left Information Panel
      ============================================ */}

      <aside className="hidden w-80 shrink-0 border-r bg-gradient-to-b from-slate-50 to-white xl:block">

        <div className="border-b px-6 py-6">

          <div className="flex items-center gap-3">

            <div className="rounded-xl bg-violet-100 p-3">

              <FileText
                size={22}
                className="text-violet-700"
              />

            </div>

            <div>

              <h3 className="font-semibold text-slate-900">
                Source Document
              </h3>

              <p className="text-sm text-slate-500">
                Original knowledge source
              </p>

            </div>

          </div>

        </div>

        <div className="space-y-5 p-6">

          <div className="rounded-2xl border bg-white p-5 shadow-sm">

            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Document
            </p>

            <p className="mt-2 break-words font-medium text-slate-800">
              {source.filename ??
                source.title ??
                "-"}
            </p>

          </div>

          <div className="grid grid-cols-2 gap-4">

            <div className="rounded-xl border bg-white p-4 text-center shadow-sm">

              <p className="text-xs uppercase text-slate-500">
                Page
              </p>

              <p className="mt-2 text-2xl font-bold text-blue-600">
                {chunk?.page ?? "-"}
              </p>

            </div>

            <div className="rounded-xl border bg-white p-4 text-center shadow-sm">

              <p className="text-xs uppercase text-slate-500">
                Chunk
              </p>

              <p className="mt-2 text-2xl font-bold text-violet-600">
                {chunk?.chunk_index ?? "-"}
              </p>

            </div>

          </div>

          {source.score && (

            <div className="rounded-2xl bg-gradient-to-r from-emerald-500 to-green-600 p-5 text-white shadow">

              <p className="text-sm opacity-90">
                Retrieval Confidence
              </p>

              <h2 className="mt-2 text-4xl font-bold">
                {Math.round(
                  source.score * 100,
                )}
                %
              </h2>

            </div>

          )}

          <div className="rounded-2xl border border-violet-200 bg-violet-50 p-5">

            <h4 className="font-semibold text-violet-700">
              AI Evidence
            </h4>

            <p className="mt-2 text-sm leading-6 text-violet-600">

              This content is the original
              text retrieved from your
              knowledge base before the AI
              generated its response.

            </p>

          </div>

        </div>

      </aside>

      {/* ============================================
          Right Panel
      ============================================ */}

      <div className="flex flex-1 flex-col">

        {/* Header */}

        <div className="sticky top-0 z-10 border-b bg-white px-8 py-6">

          <div className="flex items-start justify-between">

            <div>

              <h2 className="flex items-center gap-3 text-2xl font-bold text-slate-900">

                <FileText
                  size={24}
                  className="text-violet-600"
                />

                Document Evidence

              </h2>

              <p className="mt-2 text-sm text-slate-500">

                Original extracted content
                used during Retrieval-Augmented
                Generation (RAG).

              </p>

            </div>

            <button
              onClick={onClose}
              className="rounded-xl p-2 transition hover:bg-slate-100"
            >
              <X size={22} />
            </button>

          </div>

        </div>

        {/* Body */}

        <div className="flex-1 overflow-auto bg-slate-100 p-8">

          {loading && (

            <div className="flex h-full items-center justify-center">

              <Loader2
                size={46}
                className="animate-spin text-violet-600"
              />

            </div>

          )}

          {!loading &&
            error && (

              <div className="rounded-2xl border border-red-200 bg-red-50 p-8">

                <h3 className="font-semibold text-red-600">
                  Preview Failed
                </h3>

                <p className="mt-2 text-red-500">
                  {error}
                </p>

              </div>

            )}

          {!loading &&
            !error &&
            chunk && (

              <div className="mx-auto max-w-5xl space-y-6">

                <div className="rounded-2xl border border-violet-200 bg-violet-50 p-5">

                  <h3 className="font-semibold text-violet-700">
                    📌 Original Source Content
                  </h3>

                  <p className="mt-2 text-sm leading-6 text-violet-600">

                    The following content is the
                    exact chunk retrieved from
                    the vector database before
                    the AI generated the answer.

                  </p>

                </div>

                <div className="rounded-3xl border bg-white shadow">

                  <div className="border-b bg-slate-50 px-8 py-5">

                    <h3 className="font-semibold text-slate-800">

                      Retrieved Chunk

                    </h3>

                  </div>

                  <div className="max-h-[58vh] overflow-auto p-10">

                    <article
                      className="
                        whitespace-pre-wrap
                        break-words
                        font-sans
                        text-[16px]
                        leading-9
                        tracking-wide
                        text-slate-700
                      "
                    >
                      {chunk.content}
                    </article>

                  </div>

                </div>

              </div>

            )}

        </div>
                {/* ============================================
            Footer
        ============================================ */}

        {!loading &&
          !error &&
          chunk && (
            <div className="border-t bg-white px-8 py-5">

              <div className="flex items-center justify-between">

                {/* Left */}

                <div>

                  <p className="text-sm font-medium text-slate-700">
                    Source Evidence
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    Original content retrieved from your knowledge base.
                  </p>

                </div>

                {/* Right */}

                <div className="flex items-center gap-3">

                  <button
                    onClick={handleCopy}
                    className="
                      flex
                      items-center
                      gap-2
                      rounded-xl
                      border
                      border-slate-200
                      bg-white
                      px-5
                      py-2.5
                      text-sm
                      font-medium
                      text-slate-700
                      transition-all
                      hover:border-violet-300
                      hover:bg-violet-50
                      hover:text-violet-700
                    "
                  >

                    {copied ? (
                      <>
                        <Check
                          size={17}
                          className="text-emerald-600"
                        />

                        Copied
                      </>
                    ) : (
                      <>
                        <Copy size={17} />

                        Copy Content
                      </>
                    )}

                  </button>

                  <button
                    onClick={onClose}
                    className="
                      rounded-xl
                      bg-violet-600
                      px-6
                      py-2.5
                      text-sm
                      font-medium
                      text-white
                      shadow
                      transition-all
                      hover:bg-violet-700
                    "
                  >
                    Close
                  </button>

                </div>

              </div>

            </div>
          )}

      </div>

    </div>

  </div>
);
}