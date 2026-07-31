import type { RootState } from "../store";

export const selectAISettings = (state: RootState) =>
    state.aiMode.settings;

export const selectAIUsage = (state: RootState) =>
    state.aiMode.usage;

export const selectAILoading = (state: RootState) =>
    state.aiMode.loading;

export const selectAISaving = (state: RootState) =>
    state.aiMode.saving;

export const selectAIError = (state: RootState) =>
    state.aiMode.error;