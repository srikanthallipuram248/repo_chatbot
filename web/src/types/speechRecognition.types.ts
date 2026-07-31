/**
 * Browser Speech Recognition Types
 */

export interface SpeechRecognitionOptions {
  /**
   * Recognition language.
   * Example: en-US
   */
  lang?: string;

  /**
   * Keep listening continuously.
   */
  continuous?: boolean;

  /**
   * Return interim (live) results.
   */
  interimResults?: boolean;
}

export interface SpeechRecognitionState {
  listening: boolean;
  supported: boolean;
  transcript: string;
  interimTranscript: string;
}

export interface SpeechRecognitionTranscript {
  transcript: string;
  isFinal: boolean;
}

export interface SpeechRecognitionCallbacks {
  onStart?: () => void;

  onEnd?: () => void;

  onResult?: (
    result: SpeechRecognitionTranscript,
  ) => void;

  onError?: (
    error: string,
  ) => void;
}

export {};