import {
    CheckCircle2,
    HardDrive,
    Loader2,
    RefreshCw,
    Unplug,
} from "lucide-react";

import Button from "../ui/button";

import { useAppDispatch, useAppSelector } from "@/redux/hooks";
import {
    connectGoogleDrive,
    disconnectGoogleDrive,
    syncNow,
} from "@/redux/google_drive";
import {
    selectGoogleDriveAccount,
    selectGoogleDriveLoading,
    selectGoogleDriveSyncing,
} from "@/redux/google_drive";

export default function GoogleDriveOverview() {
    const dispatch = useAppDispatch();

    const account = useAppSelector(selectGoogleDriveAccount);
    const loading = useAppSelector(selectGoogleDriveLoading);
    const syncing = useAppSelector(selectGoogleDriveSyncing);

    const handleConnect = async () => {
        try {
            const result = await dispatch(
                connectGoogleDrive()
            ).unwrap();

            if (result.authorization_url) {
                window.location.href = result.authorization_url;
            }
        } catch (err) {
            console.error(err);
        }
    };

    const handleSync = async () => {
        try {
            await dispatch(syncNow()).unwrap();
        } catch (err) {
            console.error(err);
        }
    };

    const handleDisconnect = async () => {
        try {
            await dispatch(
                disconnectGoogleDrive()
            ).unwrap();
        } catch (err) {
            console.error(err);
        }
    };

    // ----------------------------
    // Not Connected
    // ----------------------------

    if (!account) {
        return (
            <div className="rounded-2xl border border-dashed border-gray-300 bg-white px-10 py-14 shadow-sm">

                <div className="flex flex-col items-center text-center">

                    <img
                        src="https://upload.wikimedia.org/wikipedia/commons/d/da/Google_Drive_logo.png"
                        alt="Google Drive"
                        className="h-16 w-16"
                    />

                    <h2 className="mt-6 text-2xl font-semibold text-slate-900">
                        Connect Google Drive
                    </h2>

                    <p className="mt-3 max-w-2xl text-gray-500">
                        Connect your Google Workspace account to securely
                        synchronize Google Docs, Sheets, Slides, PDFs and
                        Microsoft Office documents with your AI Knowledge
                        Platform.
                    </p>

                    <Button
                        className="mt-8"
                        onClick={handleConnect}
                        disabled={loading}
                    >
                        {loading ? (
                            <Loader2
                                size={18}
                                className="animate-spin"
                            />
                        ) : (
                            <>
                                <HardDrive size={18} />
                                Connect Google Drive
                            </>
                        )}
                    </Button>

                </div>

            </div>
        );
    }

    // ----------------------------
    // Connected
    // ----------------------------

    return (
        <div className="rounded-2xl border border-gray-200 bg-white shadow-sm">

            <div className="flex flex-col gap-6 p-6 lg:flex-row lg:items-center lg:justify-between">

                {/* Left */}

                <div className="flex items-center gap-5">

                    <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-gray-50">

                        <img
                            src="https://upload.wikimedia.org/wikipedia/commons/d/da/Google_Drive_logo.png"
                            alt="Google Drive"
                            className="h-9 w-9"
                        />

                    </div>

                    <div>

                        <div className="flex flex-wrap items-center gap-3">

                            <h2 className="text-xl font-semibold text-slate-900">
                                Google Drive
                            </h2>

                            <span className="inline-flex items-center gap-1 rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-700">

                                <CheckCircle2 size={14} />

                                Connected

                            </span>

                        </div>

                        <p className="mt-2 font-medium text-slate-700">
                            {account.email}
                        </p>

                        <p className="text-sm text-gray-500">
                            Google Workspace Account
                        </p>

                    </div>

                </div>

                {/* Right */}

                <div className="flex flex-wrap gap-3">

                    <Button
                        onClick={handleSync}
                        disabled={syncing}
                    >
                        {syncing ? (
                            <Loader2
                                size={18}
                                className="animate-spin"
                            />
                        ) : (
                            <RefreshCw size={18} />
                        )}

                        Sync Now
                    </Button>

                    <Button
                        variant="outline"
                        onClick={handleDisconnect}
                        disabled={loading}
                    >
                        <Unplug size={18} />

                        Disconnect
                    </Button>

                </div>

            </div>

        </div>
    );
}