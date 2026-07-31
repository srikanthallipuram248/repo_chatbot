import {
    ChevronLeft,
    ChevronRight,
} from "lucide-react";

import Button from "../ui/button";

type Props = {
    currentPage: number;
    totalItems: number;
    pageSize: number;
    onPageChange: (page: number) => void;
};

export default function GoogleDrivePagination({
    currentPage,
    totalItems,
    pageSize,
    onPageChange,
}: Props) {
    const totalPages = Math.max(
        1,
        Math.ceil(totalItems / pageSize)
    );

    const start =
        totalItems === 0
            ? 0
            : (currentPage - 1) * pageSize + 1;

    const end = Math.min(
        currentPage * pageSize,
        totalItems
    );

    const pages = Array.from(
        { length: totalPages },
        (_, index) => index + 1
    );

    return (
        <div className="flex flex-col gap-4 border-t border-gray-200 bg-white px-6 py-4 md:flex-row md:items-center md:justify-between">

            <p className="text-sm text-gray-500">

                Showing{" "}

                <span className="font-medium text-slate-900">
                    {start}
                </span>

                {" "}to{" "}

                <span className="font-medium text-slate-900">
                    {end}
                </span>

                {" "}of{" "}

                <span className="font-medium text-slate-900">
                    {totalItems}
                </span>

                {" "}files

            </p>

            <div className="flex items-center gap-2">

                <Button
                    variant="outline"
                    disabled={currentPage === 1}
                    onClick={() =>
                        onPageChange(currentPage - 1)
                    }
                >
                    <ChevronLeft size={16} />
                </Button>

                {pages.map((page) => (
                    <button
                        key={page}
                        onClick={() =>
                            onPageChange(page)
                        }
                        className={`flex h-9 w-9 items-center justify-center rounded-lg text-sm font-medium transition ${
                            page === currentPage
                                ? "bg-blue-600 text-white"
                                : "border border-gray-200 bg-white text-gray-700 hover:bg-gray-100"
                        }`}
                    >
                        {page}
                    </button>
                ))}

                <Button
                    variant="outline"
                    disabled={
                        currentPage === totalPages
                    }
                    onClick={() =>
                        onPageChange(currentPage + 1)
                    }
                >
                    <ChevronRight size={16} />
                </Button>

            </div>

        </div>
    );
}