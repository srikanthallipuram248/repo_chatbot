import type { RootState } from "../store";

/**
 * Root Google Drive State
 */
export const selectGoogleDriveState = (state: RootState) =>
    state.googleDrive;

/**
 * Connected Accounts
 */
export const selectGoogleDriveAccounts = (state: RootState) =>
    state.googleDrive.accounts;

/**
 * Selected Account
 */
export const selectSelectedGoogleDriveAccount = (state: RootState) =>
    state.googleDrive.selectedAccount;

/**
 * Connection Status
 */
export const selectGoogleDriveConnected = (state: RootState) =>
    state.googleDrive.selectedAccount !== null;

/**
 * Files
 */
export const selectGoogleDriveFiles = (state: RootState) =>
    state.googleDrive.files;

/**
 * Loading
 */
export const selectGoogleDriveLoading = (state: RootState) =>
    state.googleDrive.loading;

/**
 * Connecting
 */
export const selectGoogleDriveConnecting = (state: RootState) =>
    state.googleDrive.connecting;

/**
 * Import Progress
 */
export const selectGoogleDriveImporting = (state: RootState) =>
    state.googleDrive.importing;

/**
 * Error
 */
export const selectGoogleDriveError = (state: RootState) =>
    state.googleDrive.error;

/**
 * Dashboard Summary
 */
export const selectGoogleDriveDashboard = (state: RootState) => ({
    accounts: state.googleDrive.accounts,

    selectedAccount: state.googleDrive.selectedAccount,

    files: state.googleDrive.files,

    loading: state.googleDrive.loading,

    connecting: state.googleDrive.connecting,

    importing: state.googleDrive.importing,

    error: state.googleDrive.error,
});

/**
 * Statistics
 */
export const selectGoogleDriveStatistics = (state: RootState) => ({
    totalAccounts: state.googleDrive.accounts.length,

    totalFiles: state.googleDrive.files.length,

    selectedAccount:
        state.googleDrive.selectedAccount?.email ?? null,
});