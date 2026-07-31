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
        selectSelectedGoogleDriveAccount
    );

    const files = useAppSelector(selectGoogleDriveFiles);

    const loading = useAppSelector(
        selectGoogleDriveLoading
    );

    const [search, setSearch] = useState("");

    const [selected, setSelected] = useState<string[]>([]);

    const [currentPage, setCurrentPage] =
        useState(1);

    const pageSize = 10;

    useEffect(() => {
        if (!account) return;

        dispatch(
            loadFiles({
                accountId: account.id,
            })
        );
    }, [dispatch, account]);

    useEffect(() => {
        if (!account) return;

        const keyword = search.trim();

        if (keyword.length === 0) {
            dispatch(
                loadFiles({
                    accountId: account.id,
                })
            );
        } else {
            dispatch(
                searchFiles({
                    accountId: account.id,
                    keyword,
                })
            );
        }
    }, [dispatch, account, search]);

    const filteredFiles = useMemo(() => {
        return files;
    }, [files]);

    const paginatedFiles = useMemo(() => {
        const start =
            (currentPage - 1) * pageSize;

        return filteredFiles.slice(
            start,
            start + pageSize
        );
    }, [filteredFiles, currentPage]);

    const allSelected =
        paginatedFiles.length > 0 &&
        paginatedFiles.every((file) =>
            selected.includes(file.id)
        );

    const toggleAll = () => {
        if (allSelected) {
            setSelected([]);
            return;
        }

        setSelected(
            paginatedFiles.map((file) => file.id)
        );
    };

    const toggleRow = (id: string) => {
        setSelected((prev) =>
            prev.includes(id)
                ? prev.filter(
                      (item) => item !== id
                  )
                : [...prev, id]
        );
    };

    const clearSelection = () => {
        setSelected([]);
    };

    const handleRefresh = () => {
        if (!account) return;

        dispatch(
            loadFiles({
                accountId: account.id,
            })
        );
    };

    const handleImport = async () => {
        if (!account || selected.length === 0) return;

        try {
            const result = await dispatch(
                importFiles({
                    accountId: account.id,
                    fileIds: selected,
                })
            ).unwrap();

            toast.success(result.message);

            setSelected([]);

            dispatch(
                loadFiles({
                    accountId: account.id,
                })
            );

            // Later we'll also refresh the Documents page here.
        } catch (error: any) {
            toast.error(
                typeof error === "string"
                    ? error
                    : "Failed to import files."
            );
        }
    };

        return (
        <div className="overflow-hidden rounded-3xl border border-gray-200 bg-white shadow-sm">
            <GoogleDriveToolbar
                search={search}
                selectedCount={selected.length}
                loading={loading}
                onSearchChange={setSearch}
                onRefresh={handleRefresh}
                onFilter={() => {}}
                onClearSelection={clearSelection}
                onIndexSelected={handleImport}
            />

            <div className="overflow-x-auto">
                <table className="min-w-full">
                    <thead className="border-b bg-gray-50">
                        <tr>
                            <th className="w-14 px-6 py-4">
                                <input
                                    type="checkbox"
                                    checked={allSelected}
                                    onChange={toggleAll}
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

                            <th className="w-16 px-6 py-4"></th>
                        </tr>
                    </thead>

                    <tbody>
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
                                            Connect a Google Drive account to
                                            browse your files.
                                        </p>

                                    </div>
                                </td>
                            </tr>
                        ) : paginatedFiles.length === 0 ? (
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
                        ) : (
                            paginatedFiles.map((file) => (
                                <GoogleDriveRow
                                    key={file.id}
                                    file={file as GoogleDriveFile}
                                    checked={selected.includes(file.id)}
                                    onSelect={toggleRow}
                                />
                            ))
                        )}
                    </tbody>
                </table>
            </div>
                        <GoogleDrivePagination
                currentPage={currentPage}
                totalItems={filteredFiles.length}
                pageSize={pageSize}
                onPageChange={setCurrentPage}
            />
        </div>
    );
}