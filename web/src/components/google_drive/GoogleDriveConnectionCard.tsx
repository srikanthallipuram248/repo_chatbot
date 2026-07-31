import {
    CheckCircle2,
    HardDrive,
    Loader2,
    Star,
    Unplug,
} from "lucide-react";

import Button from "../ui/button";

import { useAppDispatch, useAppSelector } from "@/redux/hooks";

import {
    connectGoogleDrive,
    disconnectGoogleDrive,
    setDefaultAccount,
} from "@/redux/google_drive";

import {
    selectGoogleDriveAccounts,
    selectGoogleDriveConnecting,
    selectSelectedGoogleDriveAccount,
} from "@/redux/google_drive";

export default function GoogleDriveConnectionCard() {
    const dispatch = useAppDispatch();

    const accounts = useAppSelector(selectGoogleDriveAccounts);

    const selectedAccount = useAppSelector(
        selectSelectedGoogleDriveAccount
    );

    const connecting = useAppSelector(
        selectGoogleDriveConnecting
    );

    const handleConnect = async () => {
        try {
            const authorizationUrl: string = await dispatch(
                connectGoogleDrive()
            ).unwrap();

            window.location.href = authorizationUrl;
        } catch (error) {
            console.error(
                "Unable to connect Google Drive",
                error
            );
        }
    };

    const handleDisconnect = async (
        accountId: number
    ) => {
        try {
            await dispatch(
                disconnectGoogleDrive(accountId)
            ).unwrap();
        } catch (error) {
            console.error(error);
        }
    };

    const handleSetDefault = async (
        accountId: number
    ) => {
        try {
            await dispatch(
                setDefaultAccount(accountId)
            ).unwrap();
        } catch (error) {
            console.error(error);
        }
    };

    if (accounts.length === 0) {
        return (
            <div className="rounded-3xl border border-dashed border-gray-300 bg-white px-10 py-16 shadow-sm">
                <div className="mx-auto flex max-w-3xl flex-col items-center text-center">

                    <img
                        src="https://upload.wikimedia.org/wikipedia/commons/d/da/Google_Drive_logo.png"
                        alt="Google Drive"
                        className="h-16 w-16"
                    />

                    <h2 className="mt-6 text-3xl font-bold text-slate-900">
                        Connect Google Drive
                    </h2>

                    <p className="mt-4 text-lg leading-8 text-gray-500">
                        Connect your Google Workspace account
                        to import Google Docs, Sheets,
                        Slides, PDFs and Office documents
                        into your AI Knowledge Platform.
                    </p>

                    <Button
                        className="mt-10"
                        onClick={handleConnect}
                        disabled={connecting}
                    >
                        {connecting ? (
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

    return (
        <div className="rounded-3xl border border-gray-200 bg-white shadow-sm">
            <div className="border-b border-gray-200 p-6">
                <div className="flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-semibold text-slate-900">
                            Connected Google Accounts
                        </h2>

                        <p className="mt-1 text-gray-500">
                            Select the default account used
                            for browsing and importing files.
                        </p>
                    </div>

                    <Button
                        onClick={handleConnect}
                        disabled={connecting}
                    >
                        {connecting ? (
                            <Loader2
                                size={18}
                                className="animate-spin"
                            />
                        ) : (
                            <>
                                <HardDrive size={18} />
                                Connect Another Account
                            </>
                        )}
                    </Button>
                </div>
            </div>

            <div className="divide-y divide-gray-100">

                            {accounts.map((account) => {
                    const isSelected =
                        selectedAccount?.id === account.id;

                    return (
                        <div
                            key={account.id}
                            className="flex flex-col gap-5 p-6 lg:flex-row lg:items-center lg:justify-between"
                        >
                            <div className="flex items-center gap-5">
                                <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gray-100">
                                    <img
                                        src="https://upload.wikimedia.org/wikipedia/commons/d/da/Google_Drive_logo.png"
                                        alt="Google Drive"
                                        className="h-8 w-8"
                                    />
                                </div>

                                <div>
                                    <div className="flex flex-wrap items-center gap-3">
                                        <h3 className="text-lg font-semibold text-slate-900">
                                            {account.display_name ??
                                                account.email}
                                        </h3>

                                        {account.is_default && (
                                            <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-3 py-1 text-xs font-medium text-amber-700">
                                                <Star size={14} />
                                                Default
                                            </span>
                                        )}

                                        {account.is_active && (
                                            <span className="inline-flex items-center gap-1 rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-700">
                                                <CheckCircle2 size={14} />
                                                Connected
                                            </span>
                                        )}
                                    </div>

                                    <p className="mt-2 text-sm text-gray-600">
                                        {account.email}
                                    </p>

                                    <p className="mt-1 text-xs text-gray-400">
                                        Connected on{" "}
                                        {new Date(
                                            account.created_at
                                        ).toLocaleDateString()}
                                    </p>
                                </div>
                            </div>

                            <div className="flex flex-wrap items-center gap-3">
                                {!account.is_default && (
                                    <Button
                                        variant="outline"
                                        onClick={() =>
                                            handleSetDefault(
                                                account.id
                                            )
                                        }
                                    >
                                        <Star size={16} />
                                        Make Default
                                    </Button>
                                )}

                                <Button
                                    variant="outline"
                                    onClick={() =>
                                        handleDisconnect(
                                            account.id
                                        )
                                    }
                                >
                                    <Unplug size={16} />
                                    Disconnect
                                </Button>
                            </div>

                            {isSelected && (
                                <div className="w-full rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-3">
                                    <p className="text-sm font-medium text-indigo-700">
                                        This account is currently selected for
                                        browsing and importing Google Drive
                                        files.
                                    </p>
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
}