import type {
  SpeechRecognitionCallbacks,
  SpeechRecognitionOptions,
} from "../types/speechRecognition.types";

interface SpeechRecognitionInstance {
  lang: string;
  continuous: boolean;
  interimResults: boolean;

  onstart: (() => void) | null;
  onend: (() => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onresult: ((event: SpeechRecognitionEvent) => void) | null;

  start(): void;
  stop(): void;
  abort(): void;
}

type SpeechRecognitionConstructor = new () => SpeechRecognitionInstance;

class SpeechRecognitionService {
  private recognition: SpeechRecognitionInstance | null = null;

  private listening = false;

  private callbacks: SpeechRecognitionCallbacks = {};

  constructor() {
    if (typeof window === "undefined") {
      return;
    }

    const Recognition =
      (
        window as Window & {
          SpeechRecognition?: SpeechRecognitionConstructor;
          webkitSpeechRecognition?: SpeechRecognitionConstructor;
        }
      ).SpeechRecognition ??
      (
        window as Window & {
          SpeechRecognition?: SpeechRecognitionConstructor;
          webkitSpeechRecognition?: SpeechRecognitionConstructor;
        }
      ).webkitSpeechRecognition;

    if (Recognition) {
      this.recognition = new Recognition();
    }
  }

  isSupported(): boolean {
    return this.recognition !== null;
  }

  isListening(): boolean {
    return this.listening;
  }

  start(
    callbacks: SpeechRecognitionCallbacks,
    options?: SpeechRecognitionOptions,
  ): void {
    if (!this.recognition) {
      callbacks.onError?.(
        "Speech recognition is not supported in this browser.",
      );
      return;
    }

    if (this.listening) {
      return;
    }

    this.callbacks = callbacks;

    this.recognition.lang = options?.lang ?? "en-US";
    this.recognition.continuous = options?.continuous ?? true;
    this.recognition.interimResults =
      options?.interimResults ?? true;

    this.recognition.onstart = () => {
      this.listening = true;
      this.callbacks.onStart?.();
    };

    this.recognition.onend = () => {
      this.listening = false;
      this.callbacks.onEnd?.();
    };

    this.recognition.onerror = (event) => {
      this.listening = false;
      this.callbacks.onError?.(event.error);
    };

    this.recognition.onresult = (event) => {
      let transcript = "";
      let isFinal = false;

      for (
        let i = event.resultIndex;
        i < event.results.length;
        i++
      ) {
        transcript += event.results[i][0].transcript;

        if (event.results[i].isFinal) {
          isFinal = true;
        }
      }

      this.callbacks.onResult?.({
        transcript,
        isFinal,
      });
    };

    this.recognition.start();
  }

  stop(): void {
    if (!this.recognition || !this.listening) {
      return;
    }

    this.recognition.stop();
  }
}

export default new SpeechRecognitionService();