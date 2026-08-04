import SpeechQueue from "./speechQueue";
import VoiceManager from "./voiceManager";

import type {
  SpeechOptions,
  SpeechState,
  VoiceInfo,
} from "../types/speech.types";

class SpeechService {
  private readonly synth = window.speechSynthesis;

  /**
   * Initialize speech service.
   */
  async initialize(): Promise<void> {
    if (!("speechSynthesis" in window)) {
      console.warn("Speech Synthesis is not supported.");
      return;
    }

    await VoiceManager.initialize();
  }

  /**
   * Speak text.
   */
  async speak(
    text: string,
    options?: SpeechOptions,
  ): Promise<void> {
    if (!text.trim()) {
      return;
    }

    if (!("speechSynthesis" in window)) {
      return;
    }

    await VoiceManager.initialize();

    // Toggle behavior:
    // if already speaking, stop instead.
    if (this.synth.speaking) {
      this.stop();
      return;
    }

    SpeechQueue.enqueue({
      text,
      options,
    });

    this.processQueue();
  }

  /**
   * Process queued speech.
   */
  private processQueue(): void {
    if (SpeechQueue.isSpeaking()) {
      return;
    }

    const request = SpeechQueue.dequeue();

    if (!request) {
      return;
    }

    const utterance = new SpeechSynthesisUtterance(
      request.text,
    );

    const voice = VoiceManager.getVoice(
      request.options?.voice,
    );

    if (voice) {
      utterance.voice = voice;
    }

    utterance.lang =
      request.options?.lang ?? "en-US";

    utterance.rate =
      request.options?.rate ?? 1;

    utterance.pitch =
      request.options?.pitch ?? 1;

    utterance.volume =
      request.options?.volume ?? 1;

    utterance.onstart = () => {
      SpeechQueue.setSpeaking(true);
    };

    utterance.onend = () => {
      SpeechQueue.setSpeaking(false);
      this.processQueue();
    };

    utterance.onerror = (event) => {
      // Ignore expected interruption when stop() calls cancel()
      if (event.error !== "interrupted") {
        console.error(
          "Speech error:",
          event,
        );
      }

      SpeechQueue.setSpeaking(false);

      this.processQueue();
    };

    this.synth.speak(utterance);
  }

  /**
   * Stop speech.
   */
  stop(): void {
    SpeechQueue.clear();

    SpeechQueue.setSpeaking(false);

    this.synth.cancel();
  }

  /**
   * Pause speech.
   */
  pause(): void {
    if (this.synth.speaking) {
      this.synth.pause();
    }
  }

  /**
   * Resume speech.
   */
  resume(): void {
    if (this.synth.paused) {
      this.synth.resume();
    }
  }

  /**
   * Is speaking?
   */
  isSpeaking(): boolean {
    return this.synth.speaking;
  }

  /**
   * Current state.
   */
  getState(): SpeechState {
    return {
      speaking: this.synth.speaking,
      paused: this.synth.paused,
      pending: this.synth.pending,
    };
  }

  /**
   * Browser voices.
   */
  getVoices(): VoiceInfo[] {
    return VoiceManager.getVoices();
  }
}

export default new SpeechService();