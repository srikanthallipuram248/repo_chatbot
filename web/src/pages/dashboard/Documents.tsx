import { useState } from "react";

import DocumentsHeader from "@/components/documents/DocumentsHeader";
import DocumentFilters from "@/components/documents/DocumentFilters";
import DocumentPagination from "@/components/documents/DocumentPagination";
import DocumentTable from "@/components/documents/DocumentTable";

export default function Documents() {
  const [search, setSearch] = useState("");
  const [type, setType] = useState("all");
  const [status, setStatus] = useState("all");
  const [sortBy, setSortBy] = useState("newest");

  const [page, setPage] = useState(1);

  const rowsPerPage = 10;

  const documents = [
    {
      id: "1",
      name: "Employee Handbook.pdf",
      type: "PDF" as const,
      size: "2.4 MB",
      uploaded: "Today",
      status: "Indexed" as const,
    },
    {
      id: "2",
      name: "Architecture.docx",
      type: "DOCX" as const,
      size: "1.8 MB",
      uploaded: "Yesterday",
      status: "Processing" as const,
    },
    {
      id: "3",
      name: "Financial Report.xlsx",
      type: "XLSX" as const,
      size: "950 KB",
      uploaded: "2 days ago",
      status: "AI Ready" as const,
    },
    {
      id: "4",
      name: "Sales Report.pdf",
      type: "PDF" as const,
      size: "3.5 MB",
      uploaded: "3 days ago",
      status: "Indexed" as const,
    },
    {
      id: "5",
      name: "Invoices.xlsx",
      type: "XLSX" as const,
      size: "650 KB",
      uploaded: "Last Week",
      status: "AI Ready" as const,
    },
    {
      id: "6",
      name: "HR Policy.docx",
      type: "DOCX" as const,
      size: "1.2 MB",
      uploaded: "Last Week",
      status: "Processing" as const,
    },
    {
      id: "7",
      name: "Customers.csv",
      type: "CSV" as const,
      size: "520 KB",
      uploaded: "July 28",
      status: "Indexed" as const,
    },
    {
      id: "8",
      name: "Projects.pdf",
      type: "PDF" as const,
      size: "5.1 MB",
      uploaded: "July 26",
      status: "AI Ready" as const,
    },
    {
      id: "9",
      name: "Meeting Notes.docx",
      type: "DOCX" as const,
      size: "800 KB",
      uploaded: "July 24",
      status: "Indexed" as const,
    },
    {
      id: "10",
      name: "Budget.xlsx",
      type: "XLSX" as const,
      size: "1.1 MB",
      uploaded: "July 20",
      status: "Indexed" as const,
    },
    {
      id: "11",
      name: "Contracts.pdf",
      type: "PDF" as const,
      size: "6.3 MB",
      uploaded: "July 18",
      status: "Failed" as const,
    },
    {
      id: "12",
      name: "Architecture V2.docx",
      type: "DOCX" as const,
      size: "2.3 MB",
      uploaded: "July 17",
      status: "AI Ready" as const,
    },
  ];

  /* Filter */

  const filteredDocuments = documents.filter((doc) => {
    const matchesSearch =
      doc.name.toLowerCase().includes(search.toLowerCase());

    const matchesType =
      type === "all" || doc.type.toLowerCase() === type;

    const matchesStatus =
      status === "all" ||
      doc.status.toLowerCase().replace(" ", "") ===
        status.toLowerCase().replace(" ", "");

    return (
      matchesSearch &&
      matchesType &&
      matchesStatus
    );
  });

  /* Pagination */

  const totalPages = Math.max(
    1,
    Math.ceil(filteredDocuments.length / rowsPerPage),
  );

  const paginatedDocuments =
    filteredDocuments.slice(
      (page - 1) * rowsPerPage,
      page * rowsPerPage,
    );

  return (
    <div className="min-h-screen bg-slate-50 p-8">

      <DocumentsHeader
        onUpload={() => {
          console.log("Upload clicked");
        }}
      />

      <DocumentFilters
        search={search}
        type={type}
        status={status}
        sortBy={sortBy}
        onSearchChange={(value) => {
          setSearch(value);
          setPage(1);
        }}
        onTypeChange={(value) => {
          setType(value);
          setPage(1);
        }}
        onStatusChange={(value) => {
          setStatus(value);
          setPage(1);
        }}
        onSortChange={setSortBy}
        onClearFilters={() => {
          setSearch("");
          setType("all");
          setStatus("all");
          setSortBy("newest");
          setPage(1);
        }}
      />

      <div className="space-y-6">

        <DocumentTable
          documents={paginatedDocuments}
        />

        <DocumentPagination
          page={page}
          totalPages={totalPages}
          totalItems={filteredDocuments.length}
          rowsPerPage={rowsPerPage}
          onPageChange={setPage}
        />

      </div>

    </div>
  );
}