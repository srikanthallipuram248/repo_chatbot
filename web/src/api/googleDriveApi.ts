import apiClient from "./apiClient";

import type {
  ApiResponse,
  DriveAccount,
  DriveFile,
  DriveFilesResponse,
  ImportFilesResponse,
} from "@/types/googleDrive.types";

const googleDriveApi = {
  /**
   * Start Google OAuth Login
   */
  login() {
    return apiClient.get<ApiResponse<string>>(
      "/google-drive/login",
    );
  },

  /**
   * OAuth Callback
   */
  callback(
    code: string,
    state?: string,
  ) {
    return apiClient.get<ApiResponse<DriveAccount>>(
      "/google-drive/callback",
      {
        params: {
          code,
          ...(state ? { state } : {}),
        },
      },
    );
  },

  /**
   * Connected Accounts
   */
  getAccounts() {
    return apiClient.get<ApiResponse<DriveAccount[]>>(
      "/google-drive/accounts",
    );
  },

  /**
   * Browse Google Drive Files
   */
  getFiles(
    accountId: number,
    params?: {
      folder_id?: string;
      page_size?: number;
      page_token?: string;
    },
  ) {
    return apiClient.get<ApiResponse<DriveFilesResponse>>(
      "/google-drive/files",
      {
        params: {
          account_id: accountId,
          ...params,
        },
      },
    );
  },

  /**
   * Search Google Drive Files
   */
  searchFiles(
    accountId: number,
    keyword: string,
    pageSize = 100,
  ) {
    return apiClient.get<ApiResponse<DriveFilesResponse>>(
      "/google-drive/search",
      {
        params: {
          account_id: accountId,
          keyword,
          page_size: pageSize,
        },
      },
    );
  },

  /**
   * Get File Details
   */
  getFile(
    accountId: number,
    fileId: string,
  ) {
    return apiClient.get<ApiResponse<DriveFile>>(
      `/google-drive/files/${fileId}`,
      {
        params: {
          account_id: accountId,
        },
      },
    );
  },

  /**
   * Set Default Google Drive Account
   */
  setDefaultAccount(
    accountId: number,
  ) {
    return apiClient.patch<ApiResponse<null>>(
      `/google-drive/accounts/${accountId}/default`,
    );
  },

  /**
   * Disconnect Google Drive Account
   */
  disconnect(
    accountId: number,
  ) {
    return apiClient.delete<ApiResponse<null>>(
      `/google-drive/accounts/${accountId}`,
    );
  },

  /**
   * Import Google Drive Files
   *
   * Flow:
   *
   * Select files
   *      ↓
   * POST /google-drive/import
   *      ↓
   * Download from Google Drive
   *      ↓
   * Save locally
   *      ↓
   * Create Document
   *      ↓
   * DocumentProcessor
   *      ↓
   * Extract → Clean → Chunk → Embed → Qdrant
   */
  importFiles(
    accountId: number,
    fileIds: string[],
    forceUpload = false,
  ) {
    if (!fileIds.length) {
      throw new Error(
        "At least one Google Drive file must be selected.",
      );
    }

    const payload = {
      account_id: accountId,
      file_ids: fileIds,
      force_upload: forceUpload,
    };

    console.log(
      "========== GOOGLE DRIVE IMPORT REQUEST ==========",
    );

    console.log(
      "Account ID:",
      accountId,
    );

    console.log(
      "Selected File IDs:",
      fileIds,
    );

    console.log(
      "Selected File Count:",
      fileIds.length,
    );

    console.log(
      "Force Upload:",
      forceUpload,
    );

    console.log(
      "Payload:",
      payload,
    );

    console.log(
      "=================================================",
    );

    return apiClient
      .post<ImportFilesResponse>(
        "/google-drive/import",
        payload,
      )
      .then((response) => {
        console.log(
          "========== GOOGLE DRIVE IMPORT SUCCESS ==========",
        );

        console.log(
          "HTTP Status:",
          response.status,
        );

        console.log(
          "Response:",
          response.data,
        );

        console.log(
          "==================================================",
        );

        return response;
      })
      .catch((error) => {
        console.error(
          "========== GOOGLE DRIVE IMPORT ERROR ==========",
        );

        console.error(
          "Error:",
          error,
        );

        console.error(
          "Message:",
          error?.message,
        );

        console.error(
          "HTTP Status:",
          error?.response?.status,
        );

        console.error(
          "Response Data:",
          error?.response?.data,
        );

        console.error(
          "Response Headers:",
          error?.response?.headers,
        );

        console.error(
          "Request URL:",
          error?.config?.url,
        );

        console.error(
          "Request Method:",
          error?.config?.method,
        );

        console.error(
          "Request Payload:",
          error?.config?.data,
        );

        console.error(
          "================================================",
        );

        throw error;
      });
  },
};

export default googleDriveApi;