import { useEffect, useState } from "react";
import { X } from "lucide-react";

import { useAppDispatch, useAppSelector } from "@/redux/hooks";

import {
    selectAISettings,
    selectAISaving,
    loadAISettings,
    updateAISettings,
} from "@/redux/ai_mode";

interface Props {
    open: boolean;
    onClose: () => void;
}

export default function AISettingsModal({
    open,
    onClose,
}: Props) {
    const dispatch = useAppDispatch();

    const settings = useAppSelector(selectAISettings);
    const saving = useAppSelector(selectAISaving);

    const [provider, setProvider] = useState("");
    const [model, setModel] = useState("");
    const [temperature, setTemperature] = useState(0.2);
    const [maxTokens, setMaxTokens] = useState(2048);
    const [dailyLimit, setDailyLimit] = useState(500000);
    const [monthlyLimit, setMonthlyLimit] = useState(10000000);

    useEffect(() => {
        if (open) {
            dispatch(loadAISettings());
        }
    }, [dispatch, open]);

    useEffect(() => {
        if (!settings) return;

        setProvider(settings.provider);
        setModel(settings.model);
        setTemperature(settings.temperature);
        setMaxTokens(settings.max_tokens);
        setDailyLimit(settings.daily_token_limit);
        setMonthlyLimit(settings.monthly_token_limit);
    }, [settings]);

    if (!open) return null;

    const handleSave = async () => {
        await dispatch(
            updateAISettings({
                provider,
                model,
                temperature,
                max_tokens: maxTokens,
                daily_token_limit: dailyLimit,
                monthly_token_limit: monthlyLimit,
            })
        );

        onClose();
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
            <div className="w-full max-w-lg rounded-xl bg-white shadow-xl">

                <div className="flex items-center justify-between border-b px-6 py-4">
                    <h2 className="text-lg font-semibold">
                        AI Settings
                    </h2>

                    <button onClick={onClose}>
                        <X size={20} />
                    </button>
                </div>

                <div className="space-y-5 p-6">

                    <div>
                        <label className="mb-2 block text-sm font-medium">
                            Provider
                        </label>

                        <select
                            value={provider}
                            onChange={(e) =>
                                setProvider(e.target.value)
                            }
                            className="w-full rounded-lg border px-3 py-2"
                        >
                            <option value="groq">Groq</option>
                            <option value="openai">OpenAI</option>
                            <option value="gemini">Gemini</option>
                            <option value="ollama">Ollama</option>
                        </select>
                    </div>

                    <div>
                        <label className="mb-2 block text-sm font-medium">
                            Model
                        </label>

                        <input
                            value={model}
                            onChange={(e) =>
                                setModel(e.target.value)
                            }
                            className="w-full rounded-lg border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label className="mb-2 block text-sm font-medium">
                            Temperature
                        </label>

                        <input
                            type="number"
                            step="0.1"
                            value={temperature}
                            onChange={(e) =>
                                setTemperature(Number(e.target.value))
                            }
                            className="w-full rounded-lg border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label className="mb-2 block text-sm font-medium">
                            Max Tokens
                        </label>

                        <input
                            type="number"
                            value={maxTokens}
                            onChange={(e) =>
                                setMaxTokens(Number(e.target.value))
                            }
                            className="w-full rounded-lg border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label className="mb-2 block text-sm font-medium">
                            Daily Token Limit
                        </label>

                        <input
                            type="number"
                            value={dailyLimit}
                            onChange={(e) =>
                                setDailyLimit(Number(e.target.value))
                            }
                            className="w-full rounded-lg border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label className="mb-2 block text-sm font-medium">
                            Monthly Token Limit
                        </label>

                        <input
                            type="number"
                            value={monthlyLimit}
                            onChange={(e) =>
                                setMonthlyLimit(Number(e.target.value))
                            }
                            className="w-full rounded-lg border px-3 py-2"
                        />
                    </div>

                </div>

                <div className="flex justify-end gap-3 border-t px-6 py-4">

                    <button
                        onClick={onClose}
                        className="rounded-lg border px-5 py-2"
                    >
                        Cancel
                    </button>

                    <button
                        disabled={saving}
                        onClick={handleSave}
                        className="rounded-lg bg-violet-600 px-5 py-2 text-white disabled:opacity-50"
                    >
                        {saving ? "Saving..." : "Save"}
                    </button>

                </div>

            </div>
        </div>
    );
}