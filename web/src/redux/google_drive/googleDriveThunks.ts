import { createAsyncThunk } from "@reduxjs/toolkit";

import googleDriveApi from "../../api/googleDriveApi";

import type { ImportFilesResponse } from "@/types/googleDrive.types";

// ==========================================================
// Login / Connect Google Drive
// ==========================================================

export const connectGoogleDrive = createAsyncThunk(
  "googleDrive/connect",
  async (_, { rejectWithValue }) => {
    try {
      const response = await googleDriveApi.login();

      return response.data.data;
    } catch (error: any) {
      return rejectWithValue(
        error?.response?.data?.message ?? "Unable to connect Google Drive",
      );
    }
  },
);

// ==========================================================
// Accounts
// ==========================================================

export const loadAccounts = createAsyncThunk(
  "googleDrive/loadAccounts",
  async (_, { rejectWithValue }) => {
    try {
      const response = await googleDriveApi.getAccounts();

      return response.data.data;
    } catch (error: any) {
      return rejectWithValue(
        error?.response?.data?.message ??
          "Unable to load Google Drive accounts",
      );
    }
  },
);

// ==========================================================
// Set Default Account
// ==========================================================

export const setDefaultAccount = createAsyncThunk(
  "googleDrive/setDefaultAccount",
  async (accountId: number, { rejectWithValue }) => {
    try {
      const response = await googleDriveApi.setDefaultAccount(accountId);

      return response.data.data;
    } catch (error: any) {
      return rejectWithValue(
        error?.response?.data?.message ?? "Unable to update default account",
      );
    }
  },
);

// ==========================================================
// Disconnect Google Drive
// ==========================================================

export const disconnectGoogleDrive = createAsyncThunk(
  "googleDrive/disconnect",
  async (accountId: number, { rejectWithValue }) => {
    try {
      await googleDriveApi.disconnect(accountId);

      return accountId;
    } catch (error: any) {
      return rejectWithValue(
        error?.response?.data?.message ?? "Unable to disconnect account",
      );
    }
  },
);

// ==========================================================
// Load Files
// ==========================================================

export interface LoadFilesPayload {
  accountId: number;

  folderId?: string;

  pageSize?: number;

  pageToken?: string;
}

export const loadFiles = createAsyncThunk(
  "googleDrive/loadFiles",
  async (
    { accountId, folderId, pageSize, pageToken }: LoadFilesPayload,
    { rejectWithValue },
  ) => {
    try {
      const response = await googleDriveApi.getFiles(accountId, {
        folder_id: folderId,
        page_size: pageSize,
        page_token: pageToken,
      });

      return response.data.data;
    } catch (error: any) {
      return rejectWithValue(
        error?.response?.data?.message ?? "Unable to load files",
      );
    }
  },
);

// ==========================================================
// Search Files
// ==========================================================

export interface SearchFilesPayload {
  accountId: number;

  keyword: string;

  pageSize?: number;
}

export const searchFiles = createAsyncThunk(
  "googleDrive/searchFiles",
  async (
    { accountId, keyword, pageSize }: SearchFilesPayload,
    { rejectWithValue },
  ) => {
    try {
      const response = await googleDriveApi.searchFiles(
        accountId,
        keyword,
        pageSize,
      );

      return response.data.data;
    } catch (error: any) {
      return rejectWithValue(
        error?.response?.data?.message ?? "Unable to search files",
      );
    }
  },
);

// ==========================================================
// Import Files
// ==========================================================

export interface ImportFilesPayload {
  accountId: number;

  fileIds: string[];

  forceUpload?: boolean;
}

export const importFiles = createAsyncThunk<
  ImportFilesResponse,
  ImportFilesPayload,
  {
    rejectValue: unknown;
  }
>(
  "googleDrive/importFiles",
  async (
    { accountId, fileIds, forceUpload = false }: ImportFilesPayload,
    { rejectWithValue },
  ) => {
    try {
      // ----------------------------------------------------
      // Validation
      // ----------------------------------------------------

      if (!accountId) {
        return rejectWithValue({
          message: "Google Drive account is required.",
        });
      }

      if (!Array.isArray(fileIds) || fileIds.length === 0) {
        return rejectWithValue({
          message: "At least one Google Drive file must be selected.",
        });
      }

      /*
       * Always normalize this value to a real boolean.
       *
       * This prevents a React SyntheticEvent from
       * accidentally reaching Axios.
       */
      const normalizedForceUpload = forceUpload === true;

      console.log("========== GOOGLE DRIVE IMPORT ==========");

      console.log("Account ID:", accountId);

      console.log("Selected File IDs:", fileIds);

      console.log("Selected File Count:", fileIds.length);

      console.log("Force Upload:", normalizedForceUpload);

      // ----------------------------------------------------
      // API
      // ----------------------------------------------------

      const response = await googleDriveApi.importFiles(
        accountId,
        fileIds,
        normalizedForceUpload,
      );

      // ----------------------------------------------------
      // Success
      // ----------------------------------------------------

      console.log("========== GOOGLE DRIVE IMPORT SUCCESS ==========");

      console.log("HTTP Status:", response.status);

      console.log("Response:", response.data);

      /*
       * IMPORTANT
       *
       * The API response already matches
       * ImportFilesResponse.
       *
       * Do NOT use:
       *
       * response.data.data
       *
       * because that would return undefined.
       */
      return response.data;
    } catch (error: any) {
      // ----------------------------------------------------
      // Error logging
      // ----------------------------------------------------

      console.error("========== GOOGLE DRIVE IMPORT ERROR ==========");

      console.error("Error:", error);

      console.error("Response:", error?.response);

      console.error("Response Data:", error?.response?.data);

      // ----------------------------------------------------
      // Preserve backend error
      // ----------------------------------------------------

      if (error?.response?.data) {
        return rejectWithValue(error.response.data);
      }

      // ----------------------------------------------------
      // Generic error
      // ----------------------------------------------------

      return rejectWithValue({
        message: error?.message ?? "Unable to import files",
      });
    }
  },
);

// ==========================================================
// Refresh Google Drive
// ==========================================================

export const refreshGoogleDrive = createAsyncThunk(
  "googleDrive/refresh",
  async (_, { dispatch }) => {
    await dispatch(loadAccounts()).unwrap();

    return true;
  },
);
