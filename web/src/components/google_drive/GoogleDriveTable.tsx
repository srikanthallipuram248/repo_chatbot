import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";

import GoogleDriveToolbar from "./GoogleDriveToolbar";
import GoogleDriveRow from "./GoogleDriveRow";
import type { GoogleDriveFile } from "./GoogleDriveRow";
import GoogleDrivePagination from "./GoogleDrivePagination";

import { useAppDispatch, useAppSelector } from "@/redux/hooks";

import {
  importFiles,
  loadFiles,
  searchFiles,
} from "@/redux/google_drive";

import {
  selectGoogleDriveFiles,
  selectGoogleDriveLoading,
  selectSelectedGoogleDriveAccount,
} from "@/redux/google_drive";

export default function GoogleDriveTable() {
  const dispatch = useAppDispatch();

  const account = useAppSelector(
    selectSelectedGoogleDriveAccount,
  );

  const files = useAppSelector(
    selectGoogleDriveFiles,
  );

  const loading = useAppSelector(
    selectGoogleDriveLoading,
  );

  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<string[]>([]);
  const [currentPage, setCurrentPage] = useState(1);

  const pageSize = 10;

  // ==========================================================
  // Load Google Drive Files
  // ==========================================================

  useEffect(() => {
    if (!account) {
      return;
    }

    dispatch(
      loadFiles({
        accountId: account.id,
      }),
    );
  }, [dispatch, account]);

  // ==========================================================
  // Search Google Drive Files
  // ==========================================================

  useEffect(() => {
    if (!account) {
      return;
    }

    const keyword = search.trim();

    if (!keyword) {
      dispatch(
        loadFiles({
          accountId: account.id,
        }),
      );
      return;
    }

    dispatch(
      searchFiles({
        accountId: account.id,
        keyword,
      }),
    );
  }, [dispatch, account, search]);

  // ==========================================================
  // Reset Pagination When Search Changes
  // ==========================================================

  useEffect(() => {
    setCurrentPage(1);
  }, [search]);

  // ==========================================================
  // Files
  // ==========================================================

  const filteredFiles = useMemo(() => {
    return files;
  }, [files]);

  // ==========================================================
  // Pagination
  // ==========================================================

  const paginatedFiles = useMemo(() => {
    const start =
      (currentPage - 1) * pageSize;

    return filteredFiles.slice(
      start,
      start + pageSize,
    );
  }, [
    filteredFiles,
    currentPage,
  ]);

  // ==========================================================
  // Selection
  // ==========================================================

  const allSelected =
    paginatedFiles.length > 0 &&
    paginatedFiles.every((file) =>
      selected.includes(file.id),
    );

  const toggleAll = () => {
    if (allSelected) {
      setSelected((previous) =>
        previous.filter(
          (id) =>
            !paginatedFiles.some(
              (file) => file.id === id,
            ),
        ),
      );

      return;
    }

    setSelected((previous) => {
      const next = new Set(previous);

      paginatedFiles.forEach((file) => {
        next.add(file.id);
      });

      return Array.from(next);
    });
  };

  const toggleRow = (id: string) => {
    setSelected((previous) =>
      previous.includes(id)
        ? previous.filter(
            (item) => item !== id,
          )
        : [...previous, id],
    );
  };

  const clearSelection = () => {
    setSelected([]);
  };

  // ==========================================================
  // Refresh
  // ==========================================================

  const handleRefresh = () => {
    if (!account) {
      return;
    }

    dispatch(
      loadFiles({
        accountId: account.id,
      }),
    );
  };

  // ==========================================================
  // Import Selected Files
  //
  // forceUpload is ALWAYS a boolean.
  //
  // Important:
  // Do not pass handleImport directly to a button because
  // React may pass the click event as the first argument.
  // ==========================================================

  const handleImport = async (
    forceUpload: boolean = false,
  ) => {
    if (!account) {
      toast.error(
        "Please select a Google Drive account.",
      );
      return;
    }

    if (selected.length === 0) {
      toast.error(
        "Please select at least one file.",
      );
      return;
    }

    // Defensive protection against accidental
    // React SyntheticEvent values.
    if (typeof forceUpload !== "boolean") {
      forceUpload = false;
    }

    try {
      const result = await dispatch(
        importFiles({
          accountId: account.id,
          fileIds: selected,
          forceUpload,
        }),
      ).unwrap();

      toast.success(
        result?.message ??
          "Files imported successfully.",
      );

      setSelected([]);

      dispatch(
        loadFiles({
          accountId: account.id,
        }),
      );
    } catch (error: unknown) {
      // ======================================================
      // Normalize API error
      // ======================================================

      const apiError =
        error as {
          detail?: {
            code?: string;
            message?: string;
            document_id?: number;
            document_title?: string;
            uploaded_at?: string;
          };
          message?: string;
          status?: number;
          response?: {
            data?: {
              detail?:
                | {
                    code?: string;
                    message?: string;
                    document_id?: number;
                    document_title?: string;
                    uploaded_at?: string;
                  }
                | string;
              message?: string;
            };
          };
        };

      const detail =
        apiError?.detail ??
        apiError?.response?.data?.detail;

      // ======================================================
      // Duplicate Document
      // ======================================================

      if (
        typeof detail === "object" &&
        detail?.code ===
          "DUPLICATE_DOCUMENT"
      ) {
        const documentTitle =
          detail.document_title ??
          "this document";

        const message =
          detail.message ??
          "This document has already been uploaded.";

        const confirmed = window.confirm(
          `${message}\n\n` +
            `Document: ${documentTitle}\n\n` +
            `Do you want to upload it again?`,
        );

        if (confirmed) {
          await handleImport(true);
        }

        return;
      }

      // ======================================================
      // Backend String Error
      // ======================================================

      if (typeof detail === "string") {
        toast.error(detail);
        return;
      }

      // ======================================================
      // Generic Error
      // ======================================================

      const errorMessage =
        typeof detail === "object"
          ? detail?.message
          : undefined;

      toast.error(
        errorMessage ??
          apiError?.message ??
          apiError?.response?.data?.message ??
          "Failed to import files.",
      );
    }
  };

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <div className="w-full">
      {/* ======================================================
          Toolbar
          ====================================================== */}

      <GoogleDriveToolbar
        search={search}
        selectedCount={selected.length}
        loading={loading}
        onSearchChange={setSearch}
        onRefresh={handleRefresh}
        onFilter={() => {}}
        onClearSelection={clearSelection}

        /*
         * IMPORTANT:
         *
         * Do NOT use:
         *
         * onIndexSelected={handleImport}
         *
         * because the button click event can become
         * forceUpload.
         *
         * Always call the function explicitly.
         */
        onIndexSelected={() =>
          handleImport(false)
        }
      />

      {/* ======================================================
          Table
          ====================================================== */}

      <div className="overflow-x-auto">
        <table className="min-w-full">
          <thead className="border-b bg-gray-50">
            <tr>
              <th className="w-14 px-6 py-4">
                <input
                  type="checkbox"
                  checked={allSelected}
                  onChange={toggleAll}
                  disabled={
                    loading ||
                    paginatedFiles.length === 0
                  }
                  aria-label="Select all files"
                />
              </th>

              <th className="px-6 py-4 text-left text-sm font-semibold text-slate-700">
                File Name
              </th>

              <th className="px-6 py-4 text-left text-sm font-semibold text-slate-700">
                Size
              </th>

              <th className="px-6 py-4 text-left text-sm font-semibold text-slate-700">
                Modified
              </th>

              <th className="px-6 py-4 text-left text-sm font-semibold text-slate-700">
                Open
              </th>

              <th className="w-16 px-6 py-4" />
            </tr>
          </thead>

          <tbody>
            {/* ==================================================
                No Account
                ================================================== */}

            {!account ? (
              <tr>
                <td
                  colSpan={6}
                  className="px-6 py-20"
                >
                  <div className="flex flex-col items-center justify-center text-center">
                    <h3 className="text-lg font-semibold text-slate-900">
                      No Google Account Selected
                    </h3>

                    <p className="mt-2 max-w-md text-sm text-gray-500">
                      Connect a Google Drive
                      account to browse your
                      files.
                    </p>
                  </div>
                </td>
              </tr>
            ) : /* ==================================================
                 Loading
                 ================================================== */

            loading &&
              paginatedFiles.length === 0 ? (
              <tr>
                <td
                  colSpan={6}
                  className="px-6 py-20"
                >
                  <div className="flex flex-col items-center justify-center text-center">
                    <div className="mb-4 h-8 w-8 animate-spin rounded-full border-2 border-slate-200 border-t-blue-600" />

                    <h3 className="text-sm font-medium text-slate-700">
                      Loading Google Drive
                      files...
                    </h3>
                  </div>
                </td>
              </tr>
            ) : /* ==================================================
                 Empty
                 ================================================== */

            paginatedFiles.length === 0 ? (
              <tr>
                <td
                  colSpan={6}
                  className="px-6 py-20"
                >
                  <div className="flex flex-col items-center justify-center text-center">
                    <div className="mb-5 rounded-full bg-gray-100 p-5">
                      <svg
                        xmlns="http://www.w3.org/2000/svg"
                        width="42"
                        height="42"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.75"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        className="text-gray-400"
                      >
                        <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />

                        <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
                      </svg>
                    </div>

                    <h3 className="text-lg font-semibold text-slate-900">
                      No files found
                    </h3>

                    <p className="mt-2 max-w-md text-sm text-gray-500">
                      {search.trim()
                        ? "No files matched your search."
                        : "No Google Drive files were found for this account."}
                    </p>
                  </div>
                </td>
              </tr>
            ) : /* ==================================================
                 Files
                 ================================================== */

            (
              paginatedFiles.map((file) => (
                <GoogleDriveRow
                  key={file.id}
                  file={
                    file as GoogleDriveFile
                  }
                  checked={selected.includes(
                    file.id,
                  )}
                  onSelect={toggleRow}
                />
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* ======================================================
          Pagination
          ====================================================== */}

      <GoogleDrivePagination
        currentPage={currentPage}
        totalItems={filteredFiles.length}
        pageSize={pageSize}
        onPageChange={setCurrentPage}
      />
    </div>
  );
}