/**
 * Browser Speech Synthesis Types
 */

export interface SpeechOptions {
  /**
   * Voice name returned by the browser.
   */
  voice?: string;

  /**
   * Language (e.g. en-US).
   */
  lang?: string;

  /**
   * Speech rate.
   * Range: 0.1 - 10
   */
  rate?: number;

  /**
   * Speech pitch.
   * Range: 0 - 2
   */
  pitch?: number;

  /**
   * Speech volume.
   * Range: 0 - 1
   */
  volume?: number;
}

export interface VoiceInfo {
  name: string;
  lang: string;
  default: boolean;
  localService: boolean;
}

export interface SpeechState {
  speaking: boolean;
  paused: boolean;
  pending: boolean;
}

export const SpeechStatus = {
  IDLE: "idle",
  SPEAKING: "speaking",
  PAUSED: "paused",
  STOPPED: "stopped",
} as const;

export type SpeechStatus =
  (typeof SpeechStatus)[keyof typeof SpeechStatus];

export interface SpeechRequest {
  text: string;
  options?: SpeechOptions;
}