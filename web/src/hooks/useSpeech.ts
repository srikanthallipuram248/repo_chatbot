import {
  useCallback,
  useEffect,
  useState,
} from "react";

import SpeechService from "../utils/speech";

import type {
  SpeechOptions,
  SpeechState,
  VoiceInfo,
} from "../types/speech.types";

export const useSpeech = () => {
  const [state, setState] = useState<SpeechState>({
    speaking: false,
    paused: false,
    pending: false,
  });

  const [voices, setVoices] = useState<VoiceInfo[]>([]);

  useEffect(() => {
    const initialize = async () => {
      await SpeechService.initialize();

      setVoices(SpeechService.getVoices());

      setState(SpeechService.getState());
    };

    void initialize();

    const interval = window.setInterval(() => {
      setState(SpeechService.getState());
    }, 250);

    return () => {
      window.clearInterval(interval);
    };
  }, []);

  const speak = useCallback(
    async (
      text: string,
      options?: SpeechOptions,
    ) => {
      await SpeechService.speak(
        text,
        options,
      );
    },
    [],
  );

  const stop = useCallback(() => {
    SpeechService.stop();
  }, []);

  const pause = useCallback(() => {
    SpeechService.pause();
  }, []);

  const resume = useCallback(() => {
    SpeechService.resume();
  }, []);

  return {
    speak,
    stop,
    pause,
    resume,
    isSpeaking: state.speaking,
    state,
    voices,
  };
};

export default useSpeech;
