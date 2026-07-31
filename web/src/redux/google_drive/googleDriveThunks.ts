import { createAsyncThunk } from "@reduxjs/toolkit";
import { googleDriveApi } from "../../api/googleDriveApi";

// --------------------
// Login
// --------------------

export const connectGoogleDrive = createAsyncThunk(
    "googleDrive/connect",
    async (_, { rejectWithValue }) => {
        try {
            const response = await googleDriveApi.login();

            return response.data.data;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.message ??
                    "Unable to connect Google Drive"
            );
        }
    }
);

// --------------------
// Accounts
// --------------------

export const loadAccounts = createAsyncThunk(
    "googleDrive/loadAccounts",
    async (_, { rejectWithValue }) => {
        try {
            const response = await googleDriveApi.getAccounts();

            return response.data.data;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.message ??
                    "Unable to load Google Drive accounts"
            );
        }
    }
);

export const setDefaultAccount = createAsyncThunk(
    "googleDrive/setDefaultAccount",
    async (accountId: number, { rejectWithValue }) => {
        try {
            const response =
                await googleDriveApi.setDefaultAccount(accountId);

            return response.data.data;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.message ??
                    "Unable to update default account"
            );
        }
    }
);

export const disconnectGoogleDrive = createAsyncThunk(
    "googleDrive/disconnect",
    async (accountId: number, { rejectWithValue }) => {
        try {
            await googleDriveApi.disconnect(accountId);

            return accountId;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.message ??
                    "Unable to disconnect account"
            );
        }
    }
);

// --------------------
// Files
// --------------------

export interface LoadFilesPayload {
    accountId: number;
    folderId?: string;
    pageSize?: number;
    pageToken?: string;
}

export const loadFiles = createAsyncThunk(
    "googleDrive/loadFiles",
    async (
        {
            accountId,
            folderId,
            pageSize,
            pageToken,
        }: LoadFilesPayload,
        { rejectWithValue }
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
                error?.response?.data?.message ??
                    "Unable to load files"
            );
        }
    }
);

// --------------------
// Search
// --------------------

export interface SearchFilesPayload {
    accountId: number;
    keyword: string;
    pageSize?: number;
}

export const searchFiles = createAsyncThunk(
    "googleDrive/searchFiles",
    async (
        {
            accountId,
            keyword,
            pageSize,
        }: SearchFilesPayload,
        { rejectWithValue }
    ) => {
        try {
            const response =
                await googleDriveApi.searchFiles(
                    accountId,
                    keyword,
                    pageSize
                );

            return response.data.data;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.message ??
                    "Unable to search files"
            );
        }
    }
);

// --------------------
// Import
// --------------------

export interface ImportFilesPayload {
    accountId: number;
    fileIds: string[];
}

export const importFiles = createAsyncThunk(
    "googleDrive/importFiles",
    async (
        {
            accountId,
            fileIds,
        }: ImportFilesPayload,
        { rejectWithValue }
    ) => {
        try {
            const response =
                await googleDriveApi.importFiles(
                    accountId,
                    fileIds
                );

            return response.data.data;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.message ??
                    "Unable to import files"
            );
        }
    }
);

// --------------------
// Refresh
// --------------------

export const refreshGoogleDrive = createAsyncThunk(
    "googleDrive/refresh",
    async (_, { dispatch }) => {
        await dispatch(loadAccounts());

        return true;
    }
);