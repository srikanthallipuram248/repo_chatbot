import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import type {
    DriveAccount,
    DriveFile,
} from "@/types/googleDrive.types";

import {
    connectGoogleDrive,
    disconnectGoogleDrive,
    importFiles,
    loadAccounts,
    loadFiles,
    refreshGoogleDrive,
    searchFiles,
    setDefaultAccount,
} from "./googleDriveThunks";

export interface GoogleDriveState {
    accounts: DriveAccount[];
    selectedAccount: DriveAccount | null;
    files: DriveFile[];
    loading: boolean;
    connecting: boolean;
    importing: boolean;
    error: string | null;
}

const initialState: GoogleDriveState = {
    accounts: [],
    selectedAccount: null,
    files: [],
    loading: false,
    connecting: false,
    importing: false,
    error: null,
};

const googleDriveSlice = createSlice({
    name: "googleDrive",

    initialState,

    reducers: {
        resetState: () => initialState,

        clearError(state) {
            state.error = null;
        },

        setSelectedAccount(
            state,
            action: PayloadAction<DriveAccount | null>
        ) {
            state.selectedAccount = action.payload;
        },
    },

    extraReducers: (builder) => {
        // -------------------------------------------------
        // Connect
        // -------------------------------------------------

        builder
            .addCase(connectGoogleDrive.pending, (state) => {
                state.connecting = true;
                state.error = null;
            })

            .addCase(connectGoogleDrive.fulfilled, (state) => {
                state.connecting = false;
            })

            .addCase(connectGoogleDrive.rejected, (state, action) => {
                state.connecting = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Accounts
        // -------------------------------------------------

        builder
            .addCase(loadAccounts.pending, (state) => {
                state.loading = true;
                state.error = null;
            })

            .addCase(loadAccounts.fulfilled, (state, action) => {
                state.loading = false;

                const accounts = action.payload as DriveAccount[];

                state.accounts = accounts;

                state.selectedAccount =
                    accounts.find(
                        (account: DriveAccount) => account.is_default
                    ) ??
                    accounts[0] ??
                    null;
            })

            .addCase(loadAccounts.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Default Account
        // -------------------------------------------------

        builder.addCase(
            setDefaultAccount.fulfilled,
            (state, action) => {
                const updated = action.payload;

                state.accounts = state.accounts.map((account) => ({
                    ...account,
                    is_default: account.id === updated.id,
                }));

                state.selectedAccount = updated;
            }
        );

        // -------------------------------------------------
        // Disconnect
        // -------------------------------------------------

        builder.addCase(
            disconnectGoogleDrive.fulfilled,
            (state, action) => {
                state.accounts = state.accounts.filter(
                    (account) => account.id !== action.payload
                );

                if (
                    state.selectedAccount?.id === action.payload
                ) {
                    state.selectedAccount =
                        state.accounts[0] ?? null;
                }

                state.files = [];
            }
        );

        // -------------------------------------------------
        // Files
        // -------------------------------------------------

        builder
            .addCase(loadFiles.pending, (state) => {
                state.loading = true;
                state.error = null;
            })

            .addCase(loadFiles.fulfilled, (state, action) => {
                state.loading = false;
                state.files = action.payload.files;
            })

            .addCase(loadFiles.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Search
        // -------------------------------------------------

        builder
            .addCase(searchFiles.pending, (state) => {
                state.loading = true;
                state.error = null;
            })

            .addCase(searchFiles.fulfilled, (state, action) => {
                state.loading = false;
                state.files = action.payload.files;
            })

            .addCase(searchFiles.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Import
        // -------------------------------------------------

        builder
            .addCase(importFiles.pending, (state) => {
                state.importing = true;
                state.error = null;
            })

            .addCase(importFiles.fulfilled, (state) => {
                state.importing = false;
            })

            .addCase(importFiles.rejected, (state, action) => {
                state.importing = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Refresh
        // -------------------------------------------------

        builder.addCase(refreshGoogleDrive.fulfilled, () => {});
    },
});

export const {
    resetState,
    clearError,
    setSelectedAccount,
} = googleDriveSlice.actions;

export default googleDriveSlice.reducer;