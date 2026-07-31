import { createSlice } from "@reduxjs/toolkit";

import type {
    AISettings,
    AIUsageSummary,
} from "../../types/aiMode.types";

import {
    loadAISettings,
    loadAIUsage,
    refreshAIMode,
    updateAISettings,
} from "./aiModeThunks";

export interface AIModeState {
    settings: AISettings | null;
    usage: AIUsageSummary | null;

    loading: boolean;
    saving: boolean;

    error: string | null;
}

const initialState: AIModeState = {
    settings: null,
    usage: null,

    loading: false,
    saving: false,

    error: null,
};

const aiModeSlice = createSlice({
    name: "aiMode",

    initialState,

    reducers: {
        resetState: () => initialState,

        clearError(state) {
            state.error = null;
        },
    },

    extraReducers: (builder) => {
        // -------------------------------------------------
        // Load Settings
        // -------------------------------------------------

        builder
            .addCase(loadAISettings.pending, (state) => {
                state.loading = true;
                state.error = null;
            })

            .addCase(loadAISettings.fulfilled, (state, action) => {
                state.loading = false;
                state.settings = action.payload;
            })

            .addCase(loadAISettings.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Update Settings
        // -------------------------------------------------

        builder
            .addCase(updateAISettings.pending, (state) => {
                state.saving = true;
                state.error = null;
            })

            .addCase(updateAISettings.fulfilled, (state, action) => {
                state.saving = false;
                state.settings = action.payload;
            })

            .addCase(updateAISettings.rejected, (state, action) => {
                state.saving = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Usage
        // -------------------------------------------------

        builder
            .addCase(loadAIUsage.pending, (state) => {
                state.loading = true;
                state.error = null;
            })

            .addCase(loadAIUsage.fulfilled, (state, action) => {
                state.loading = false;
                state.usage = action.payload;
            })

            .addCase(loadAIUsage.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload as string;
            });

        // -------------------------------------------------
        // Refresh
        // -------------------------------------------------

        builder.addCase(refreshAIMode.fulfilled, () => {});
    },
});

export const {
    resetState,
    clearError,
} = aiModeSlice.actions;

export default aiModeSlice.reducer;