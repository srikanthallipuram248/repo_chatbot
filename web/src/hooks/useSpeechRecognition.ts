import {
  useCallback,
  useEffect,
  useState,
} from "react";

import SpeechRecognitionService from "../utils/speechRecognition";

import type {
  SpeechRecognitionOptions,
  SpeechRecognitionResult,
} from "../types/speechRecognition.types";

export const useSpeechRecognition = (
  options?: SpeechRecognitionOptions,
) => {
  const [listening, setListening] =
    useState(false);

  const [transcript, setTranscript] =
    useState("");

  const [interimTranscript, setInterimTranscript] =
    useState("");

  const [error, setError] =
    useState<string | null>(null);

  const supported =
    SpeechRecognitionService.isSupported();

  const startListening = useCallback(() => {
    if (!supported) {
      setError(
        "Speech recognition is not supported in this browser.",
      );
      return;
    }

    setError(null);

    SpeechRecognitionService.start(
      {
        onStart: () => {
          setListening(true);
        },

        onEnd: () => {
          setListening(false);
        },

        onError: (message) => {
          setListening(false);
          setError(message);
        },

        onResult: (
            result: SpeechRecognitionResult,
        ) => {
            if (result.isFinal) {
                setTranscript((previous) =>
                previous
                    ? `${previous} ${result.transcript}`
                    : result.transcript,
                );

                setInterimTranscript("");

                SpeechRecognitionService.stop();
            } else {
                setInterimTranscript(
                result.transcript,
                );
            }
        },
      },
      options,
    );
  }, [options, supported]);

  const stopListening = useCallback(() => {
    SpeechRecognitionService.stop();
  }, []);

  const resetTranscript = useCallback(() => {
    setTranscript("");
    setInterimTranscript("");
    setError(null);
  }, []);

  useEffect(() => {
    return () => {
      SpeechRecognitionService.stop();
    };
  }, []);

  return {
    supported,

    listening,

    transcript,

    interimTranscript,

    fullTranscript: [
        transcript,
        interimTranscript,
        ]
        .filter(Boolean)
        .join(" "),

    error,

    startListening,

    stopListening,

    resetTranscript,
  };
};

export default useSpeechRecognition;