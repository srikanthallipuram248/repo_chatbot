import { createAsyncThunk } from "@reduxjs/toolkit";

import aiModeApi from "../../api/aiModeApi";

import type { AISettingsUpdateRequest } from "../../types/aiMode.types";

// -------------------------------------------------
// Settings
// -------------------------------------------------

export const loadAISettings = createAsyncThunk(
    "aiMode/loadSettings",
    async (_, { rejectWithValue }) => {
        try {
            const response = await aiModeApi.getSettings();

            return response;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.detail ??
                    "Unable to load AI settings."
            );
        }
    }
);

export const updateAISettings = createAsyncThunk(
    "aiMode/updateSettings",
    async (
        payload: AISettingsUpdateRequest,
        { rejectWithValue }
    ) => {
        try {
            const response =
                await aiModeApi.updateSettings(payload);

            return response;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.detail ??
                    "Unable to update AI settings."
            );
        }
    }
);

// -------------------------------------------------
// Usage
// -------------------------------------------------

export const loadAIUsage = createAsyncThunk(
    "aiMode/loadUsage",
    async (_, { rejectWithValue }) => {
        try {
            const response = await aiModeApi.getUsage();

            return response;
        } catch (error: any) {
            return rejectWithValue(
                error?.response?.data?.detail ??
                    "Unable to load AI usage."
            );
        }
    }
);

// -------------------------------------------------
// Refresh
// -------------------------------------------------

export const refreshAIMode = createAsyncThunk(
    "aiMode/refresh",
    async (_, { dispatch }) => {
        await Promise.all([
            dispatch(loadAISettings()),
            dispatch(loadAIUsage()),
        ]);

        return true;
    }
);