import apiClient from "./apiClient";

import type {
  ApiResponse,
  DriveAccount,
  DriveFile,
  DriveFilesResponse,
  GoogleDriveMessageResponse,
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
  callback(code: string) {
    return apiClient.get<
      ApiResponse<GoogleDriveMessageResponse>
    >("/google-drive/callback", {
      params: {
        code,
      },
    });
  },

  /**
   * Connected Accounts
   */
  getAccounts() {
    return apiClient.get<
      ApiResponse<DriveAccount[]>
    >("/google-drive/accounts");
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
    return apiClient.get<
      ApiResponse<DriveFilesResponse>
    >("/google-drive/files", {
      params: {
        account_id: accountId,
        ...params,
      },
    });
  },

  /**
   * Search Google Drive Files
   */
  searchFiles(
    accountId: number,
    keyword: string,
    pageSize = 100,
  ) {
    return apiClient.get<
      ApiResponse<DriveFilesResponse>
    >("/google-drive/search", {
      params: {
        account_id: accountId,
        keyword,
        page_size: pageSize,
      },
    });
  },

  /**
   * Get File Details
   */
  getFile(
    accountId: number,
    fileId: string,
  ) {
    return apiClient.get<
      ApiResponse<DriveFile>
    >(`/google-drive/files/${fileId}`, {
      params: {
        account_id: accountId,
      },
    });
  },

  /**
   * Set Default Google Drive Account
   */
  setDefaultAccount(accountId: number) {
    return apiClient.patch<
      ApiResponse<DriveAccount>
    >(
      `/google-drive/accounts/${accountId}/default`,
    );
  },

  /**
   * Disconnect Google Drive Account
   */
  disconnect(accountId: number) {
    return apiClient.delete<
      ApiResponse<GoogleDriveMessageResponse>
    >(`/google-drive/accounts/${accountId}`);
  },

  /**
   * Import Google Drive Files
   */
  importFiles(
    accountId: number,
    fileIds: string[],
    forceUpload = false,
  ) {
    return apiClient.post<
      ApiResponse<ImportFilesResponse>
    >("/google-drive/import", {
      account_id: accountId,
      file_ids: fileIds,
      force_upload: forceUpload,
    });
  },
};

export default googleDriveApi;