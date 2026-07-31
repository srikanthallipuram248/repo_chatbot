/**
 * AI Mode Types
 */

// ======================================================
// AI Settings
// ======================================================

export interface AISettings {
  enabled: boolean;
  provider: string;
  model: string;
  temperature: number;
  max_tokens: number;
  daily_token_limit: number;
  monthly_token_limit: number;
}

// ======================================================
// Update Request
// ======================================================

export interface AISettingsUpdateRequest {
  enabled?: boolean;
  provider?: string;
  model?: string;
  temperature?: number;
  max_tokens?: number;
  daily_token_limit?: number;
  monthly_token_limit?: number;
}

// ======================================================
// AI Usage
// ======================================================

export interface AIUsageSummary {
  daily_tokens: number;
  monthly_tokens: number;
  remaining_daily_tokens: number;
  remaining_monthly_tokens: number;
  total_cost: number;
}

// ======================================================
// Provider
// ======================================================

export interface AIProvider {
  value: string;
  label: string;
}

// ======================================================
// Model
// ======================================================

export interface AIModel {
  value: string;
  label: string;
}