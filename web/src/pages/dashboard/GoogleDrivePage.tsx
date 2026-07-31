import { useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { toast } from "sonner";

import GoogleDriveConnectionCard from "@/components/google_drive/GoogleDriveConnectionCard";
import GoogleDriveTable from "@/components/google_drive/GoogleDriveTable";

import { useAppDispatch } from "@/redux/hooks";
import { loadAccounts } from "@/redux/google_drive";

export default function GoogleDrivePage() {
    const dispatch = useAppDispatch();

    const [searchParams] = useSearchParams();

    // Load connected Google accounts
    useEffect(() => {
        dispatch(loadAccounts());
    }, [dispatch]);

    // Handle OAuth callback status
    useEffect(() => {
        const status = searchParams.get("status");

        if (!status) return;

        switch (status) {
            case "success":
                toast.success(
                    "Google Drive connected successfully."
                );
                break;

            case "already_connected":
                toast.info(
                    "This Google Drive account is already connected."
                );
                break;

            case "access_denied":
                toast.error(
                    "Google Drive access was denied."
                );
                break;

            case "error":
                toast.error(
                    "Failed to connect Google Drive."
                );
                break;

            default:
                break;
        }

        // Remove query parameter after showing the toast
        window.history.replaceState(
            {},
            "",
            "/connections/google-drive"
        );
    }, [searchParams]);

    return (
        <div className="mx-auto w-full max-w-screen-2xl space-y-6 px-8 py-6">
            {/* Header */}
            <div>
                <h1 className="text-3xl font-bold text-slate-900">
                    Google Drive
                </h1>

                <p className="mt-2 text-gray-500">
                    Connect and manage your Google Drive documents to build your
                    AI Knowledge Platform.
                </p>
            </div>

            {/* Connected Accounts */}
            <GoogleDriveConnectionCard />

            {/* Google Drive Files */}
            <GoogleDriveTable />
        </div>
    );
}