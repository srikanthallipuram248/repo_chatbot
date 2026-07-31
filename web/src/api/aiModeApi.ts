import apiClient from "./apiClient";

import type {
  AISettings,
  AISettingsUpdateRequest,
  AIUsageSummary,
} from "../types/aiMode.types";

class AIModeApi {
  /**
   * Get AI settings
   */
  async getSettings(): Promise<AISettings> {
    const response = await apiClient.get<AISettings>(
      "/ai-mode/settings"
    );

    return response.data;
  }

  /**
   * Update AI settings
   */
  async updateSettings(
    payload: AISettingsUpdateRequest
  ): Promise<AISettings> {
    const response = await apiClient.patch<AISettings>(
      "/ai-mode/settings",
      payload
    );

    return response.data;
  }

  /**
   * Get AI usage summary
   */
  async getUsage(): Promise<AIUsageSummary> {
    const response = await apiClient.get<AIUsageSummary>(
      "/ai-mode/usage"
    );

    return response.data;
  }
}

export default new AIModeApi();