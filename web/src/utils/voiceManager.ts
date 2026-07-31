import type { VoiceInfo } from "../types/speech.types";

class VoiceManager {
  private voices: SpeechSynthesisVoice[] = [];

  private initialized = false;

  private loadingPromise: Promise<void> | null = null;

  /**
   * Initialize voice manager.
   */
  async initialize(): Promise<void> {
    if (!("speechSynthesis" in window)) {
      return;
    }

    if (this.initialized) {
      return;
    }

    if (this.loadingPromise) {
      return this.loadingPromise;
    }

    this.loadingPromise = this.loadVoices();

    await this.loadingPromise;

    window.speechSynthesis.onvoiceschanged = () => {
      this.voices = window.speechSynthesis.getVoices();
    };

    this.initialized = true;

    this.loadingPromise = null;
  }

  /**
   * Load browser voices.
   */
  private async loadVoices(): Promise<void> {
    this.voices = window.speechSynthesis.getVoices();

    if (this.voices.length > 0) {
      return;
    }

    await new Promise<void>((resolve) => {
      const timeout = window.setTimeout(() => {
        this.voices = window.speechSynthesis.getVoices();
        resolve();
      }, 1000);

      window.speechSynthesis.onvoiceschanged = () => {
        window.clearTimeout(timeout);

        this.voices = window.speechSynthesis.getVoices();

        resolve();
      };
    });
  }

  /**
   * Available voices.
   */
  getVoices(): VoiceInfo[] {
    return this.voices.map((voice) => ({
      name: voice.name,
      lang: voice.lang,
      default: voice.default,
      localService: voice.localService,
    }));
  }

  /**
   * Find voice by name.
   */
  getVoice(
    name?: string,
  ): SpeechSynthesisVoice | null {
    if (!name) {
      return this.getDefaultVoice();
    }

    return (
      this.voices.find(
        (voice) => voice.name === name,
      ) ?? null
    );
  }

  /**
   * Get preferred default voice.
   */
  getDefaultVoice(): SpeechSynthesisVoice | null {
    if (!this.voices.length) {
      return null;
    }

    const browserDefault = this.voices.find(
      (voice) => voice.default,
    );

    if (browserDefault) {
      return browserDefault;
    }

    const usEnglish = this.voices.find(
      (voice) => voice.lang === "en-US",
    );

    if (usEnglish) {
      return usEnglish;
    }

    const english = this.voices.find((voice) =>
      voice.lang.startsWith("en"),
    );

    if (english) {
      return english;
    }

    return this.voices[0];
  }
}

export default new VoiceManager();