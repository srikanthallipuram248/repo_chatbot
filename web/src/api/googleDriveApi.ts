import apiClient from "./apiClient";

import type { ApiResponse } from "@/types/api.types";

import type {
    DriveAccount,
    DriveFile,
    DriveFilesResponse,
    GoogleDriveMessageResponse,
    ImportFilesResponse,
} from "@/types/googleDrive.types";

export const googleDriveApi = {
    /**
     * Start Google OAuth Login
     */
    login: () =>
        apiClient.get<ApiResponse<string>>(
            "/google-drive/login"
        ),

    /**
     * OAuth Callback
     */
    callback: (code: string) =>
        apiClient.get<ApiResponse<GoogleDriveMessageResponse>>(
            "/google-drive/callback",
            {
                params: { code },
            }
        ),

    /**
     * Connected Accounts
     */
    getAccounts: () =>
        apiClient.get<ApiResponse<DriveAccount[]>>(
            "/google-drive/accounts"
        ),

    /**
     * Google Drive Files
     */
    getFiles: (
        accountId: number,
        params?: {
            folder_id?: string;
            page_size?: number;
            page_token?: string;
        }
    ) =>
        apiClient.get<ApiResponse<DriveFilesResponse>>(
            "/google-drive/files",
            {
                params: {
                    account_id: accountId,
                    ...params,
                },
            }
        ),

    /**
     * Search Files
     */
    searchFiles: (
        accountId: number,
        keyword: string,
        pageSize = 100
    ) =>
        apiClient.get<ApiResponse<DriveFilesResponse>>(
            "/google-drive/search",
            {
                params: {
                    account_id: accountId,
                    keyword,
                    page_size: pageSize,
                },
            }
        ),

    /**
     * File Details
     */
    getFile: (
        accountId: number,
        fileId: string
    ) =>
        apiClient.get<ApiResponse<DriveFile>>(
            `/google-drive/files/${fileId}`,
            {
                params: {
                    account_id: accountId,
                },
            }
        ),

    /**
     * Set Default Account
     */
    setDefaultAccount: (accountId: number) =>
        apiClient.patch<ApiResponse<DriveAccount>>(
            `/google-drive/accounts/${accountId}/default`
        ),

    /**
     * Disconnect Account
     */
    disconnect: (accountId: number) =>
        apiClient.delete<ApiResponse<GoogleDriveMessageResponse>>(
            `/google-drive/accounts/${accountId}`
        ),

    /**
     * Import Files
     */
    importFiles: (
        accountId: number,
        fileIds: string[]
    ) =>
        apiClient.post<ApiResponse<ImportFilesResponse>>(
            "/google-drive/import",
            {
                account_id: accountId,
                file_ids: fileIds,
            }
        ),
};