import { Filter, RefreshCw, Search, Upload } from "lucide-react";

import Button from "../ui/button";
import Input from "../ui/input";

type Props = {
    search: string;
    selectedCount: number;
    loading?: boolean;

    onSearchChange: (value: string) => void;
    onRefresh?: () => void;
    onFilter?: () => void;
    onClearSelection?: () => void;
    onIndexSelected?: () => void;
};

export default function GoogleDriveToolbar({
    search,
    selectedCount,
    loading = false,
    onSearchChange,
    onRefresh,
    onFilter,
    onClearSelection,
    onIndexSelected,
}: Props) {
    return (
        <>

            {/* Header */}

            <div className="flex flex-col gap-6 border-b border-gray-200 p-6 lg:flex-row lg:items-center lg:justify-between">

                <div>

                    <h2 className="text-2xl font-semibold text-slate-900">
                        All Drive Files
                    </h2>

                    <p className="mt-1 text-gray-500">
                        Browse and select files to index into your AI knowledge base.
                    </p>

                </div>

                <div className="flex flex-wrap items-center gap-3">

                    {/* Search */}

                    <div className="relative w-full lg:w-96">

                        <Search
                            size={18}
                            className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
                        />

                        <Input
                            value={search}
                            onChange={(e) =>
                                onSearchChange(e.target.value)
                            }
                            placeholder="Search files by name..."
                            className="pl-11"
                        />

                    </div>

                    {/* Filter */}

                    <Button
                        variant="outline"
                        onClick={onFilter}
                    >
                        <Filter size={18} />

                        Filter
                    </Button>

                    {/* Refresh */}

                    <Button
                        variant="outline"
                        onClick={onRefresh}
                        disabled={loading}
                    >
                        <RefreshCw
                            size={18}
                            className={
                                loading
                                    ? "animate-spin"
                                    : ""
                            }
                        />
                    </Button>

                </div>

            </div>

            {/* Selection Bar */}

            <div className="flex items-center justify-between border-b border-gray-200 bg-gray-50 px-6 py-4">

                <div className="flex items-center gap-3">

                    <span className="text-sm font-medium text-slate-700">

                        {selectedCount} selected

                    </span>

                    {selectedCount > 0 && (
                        <button
                            onClick={onClearSelection}
                            className="text-sm font-medium text-indigo-600 hover:text-indigo-700"
                        >
                            Clear
                        </button>
                    )}

                </div>

                <Button
                    onClick={onIndexSelected}
                    disabled={selectedCount === 0}
                >
                    <Upload size={18} />

                    Index Selected ({selectedCount})
                </Button>

            </div>

        </>
    );
}