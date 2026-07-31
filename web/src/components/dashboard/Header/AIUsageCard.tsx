import { useEffect } from "react";
import {
    Coins,
    Activity,
    Wallet,
} from "lucide-react";

import { useAppDispatch, useAppSelector } from "@/redux/hooks";

import {
    loadAIUsage,
    selectAIUsage,
} from "@/redux/ai_mode";

export default function AIUsageCard() {
    const dispatch = useAppDispatch();

    const usage = useAppSelector(selectAIUsage);

    useEffect(() => {
        dispatch(loadAIUsage());
    }, [dispatch]);

    if (!usage) return null;

    return (
        <div className="w-full rounded-xl border border-gray-200 bg-white p-5 shadow-sm">

            <h3 className="mb-5 text-lg font-semibold">
                AI Usage
            </h3>

            <div className="space-y-4">

                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <Activity
                            size={18}
                            className="text-violet-600"
                        />
                        <span>Today's Tokens</span>
                    </div>

                    <span className="font-semibold">
                        {usage.daily_tokens.toLocaleString()}
                    </span>
                </div>

                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <Coins
                            size={18}
                            className="text-violet-600"
                        />
                        <span>Monthly Tokens</span>
                    </div>

                    <span className="font-semibold">
                        {usage.monthly_tokens.toLocaleString()}
                    </span>
                </div>

                <div className="flex items-center justify-between">
                    <span>Remaining Daily</span>

                    <span className="font-semibold">
                        {usage.remaining_daily_tokens.toLocaleString()}
                    </span>
                </div>

                <div className="flex items-center justify-between">
                    <span>Remaining Monthly</span>

                    <span className="font-semibold">
                        {usage.remaining_monthly_tokens.toLocaleString()}
                    </span>
                </div>

                <div className="flex items-center justify-between border-t pt-4">
                    <div className="flex items-center gap-2">
                        <Wallet
                            size={18}
                            className="text-violet-600"
                        />
                        <span>Estimated Cost</span>
                    </div>

                    <span className="font-semibold text-violet-600">
                        ${usage.total_cost.toFixed(2)}
                    </span>
                </div>

            </div>

        </div>
    );
}