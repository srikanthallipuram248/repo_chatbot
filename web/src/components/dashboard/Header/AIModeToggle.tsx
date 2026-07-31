import { useEffect, useState } from "react";
import { Bot, Loader2, Settings } from "lucide-react";

import { useAppDispatch, useAppSelector } from "@/redux/hooks";

import {
    loadAISettings,
    updateAISettings,
} from "@/redux/ai_mode";

import {
    selectAILoading,
    selectAISaving,
    selectAISettings,
} from "@/redux/ai_mode";

import AISettingsModal from "./AISettingsModal";

export default function AIModeToggle() {
    const dispatch = useAppDispatch();

    const settings = useAppSelector(selectAISettings);
    const loading = useAppSelector(selectAILoading);
    const saving = useAppSelector(selectAISaving);

    const [showSettings, setShowSettings] = useState(false);

    useEffect(() => {
        dispatch(loadAISettings());
    }, [dispatch]);

    const handleToggle = () => {
        if (!settings) return;

        dispatch(
            updateAISettings({
                enabled: !settings.enabled,
            })
        );
    };

    const isBusy = loading || saving;

    return (
        <>
            <div className="flex items-center gap-3">

                <Bot
                    size={20}
                    className="text-violet-600"
                />

                <span className="text-sm font-medium">
                    AI Mode
                </span>

                <button
                    type="button"
                    disabled={isBusy}
                    onClick={handleToggle}
                    className={`
                        relative
                        h-7
                        w-14
                        rounded-full
                        transition-all
                        duration-300
                        disabled:cursor-not-allowed
                        disabled:opacity-70
                        ${
                            settings?.enabled
                                ? "bg-violet-600"
                                : "bg-gray-300"
                        }
                    `}
                >
                    <span
                        className={`
                            absolute
                            top-1
                            h-5
                            w-5
                            rounded-full
                            bg-white
                            shadow
                            transition-all
                            duration-300
                            ${
                                settings?.enabled
                                    ? "left-8"
                                    : "left-1"
                            }
                        `}
                    />
                </button>

                {isBusy ? (
                    <Loader2
                        size={16}
                        className="animate-spin text-violet-600"
                    />
                ) : (
                    <span
                        className={`text-sm font-semibold ${
                            settings?.enabled
                                ? "text-violet-600"
                                : "text-gray-500"
                        }`}
                    >
                        {settings?.enabled ? "ON" : "OFF"}
                    </span>
                )}

                <button
                    type="button"
                    onClick={() => setShowSettings(true)}
                    className="
                        rounded-lg
                        p-2
                        transition-colors
                        hover:bg-violet-50
                        hover:text-violet-600
                    "
                    title="AI Settings"
                >
                    <Settings size={18} />
                </button>

            </div>

            <AISettingsModal
                open={showSettings}
                onClose={() => setShowSettings(false)}
            />
        </>
    );
}