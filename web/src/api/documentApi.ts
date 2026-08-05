import { getAccessToken } from "./apiClient";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

/* ======================================================
   TYPES
====================================================== */

export interface DocumentUploadResponse {
  id: number;
  message: string;
  processing_status: string;
}

export interface DocumentItem {
  id: number;
  title: string;
  file_name: string;
  file_type: string;
  created_at: string;
}

export interface DocumentDetails {
  id: number;
  title: string;
  file_name: string;
  file_type: string;
  created_at: string;
  chunks: number;
}

/* ======================================================
   ERROR
====================================================== */

export class DocumentApiError extends Error {
  status: number;
  data?: unknown;

  constructor(
    message: string,
    status: number,
    data?: unknown,
  ) {
    super(message);

    this.name = "DocumentApiError";
    this.status = status;
    this.data = data;
  }
}

/* ======================================================
   HELPERS
====================================================== */

function getAuthHeaders(): HeadersInit {
  const token = getAccessToken();

  return token
    ? {
        Authorization: `Bearer ${token}`,
      }
    : {};
}

async function parseJson(
  response: Response,
): Promise<unknown> {
  const type =
    response.headers.get("content-type");

  if (!type?.includes("application/json")) {
    return null;
  }

  try {
    return await response.json();
  } catch {
    return null;
  }
}

function getErrorMessage(
  data: unknown,
  fallback: string,
): string {
  if (
    typeof data === "object" &&
    data !== null
  ) {
    const record = data as Record<
      string,
      unknown
    >;

    if (
      typeof record.detail === "string"
    ) {
      return record.detail;
    }

    if (
      typeof record.message === "string"
    ) {
      return record.message;
    }

    if (Array.isArray(record.detail)) {
      return record.detail
        .map((item: any) => item.msg)
        .join(", ");
    }
  }

  return fallback;
}

/* ======================================================
   API
====================================================== */

async function uploadDocument(
  file: File,
  onProgress?: (
    progress: number,
  ) => void,
): Promise<DocumentUploadResponse> {
  onProgress?.(0);

  const formData = new FormData();

  formData.append(
    "title",
    file.name,
  );

  formData.append(
    "file",
    file,
  );

  const response = await fetch(
    `${API_BASE_URL}/documents/upload`,
    {
      method: "POST",
      headers: getAuthHeaders(),
      body: formData,
    },
  );

  onProgress?.(100);

  const data = await parseJson(response);

  if (!response.ok) {
    throw new DocumentApiError(
      getErrorMessage(
        data,
        "Document upload failed.",
      ),
      response.status,
      data,
    );
  }

  return data as DocumentUploadResponse;
}

async function getDocuments(): Promise<
  DocumentItem[]
> {
  const response = await fetch(
    `${API_BASE_URL}/documents`,
    {
      headers: getAuthHeaders(),
    },
  );

  const data = await parseJson(response);

  if (!response.ok) {
    throw new DocumentApiError(
      getErrorMessage(
        data,
        "Unable to load documents.",
      ),
      response.status,
      data,
    );
  }

  return (
    (data as {
      documents?: DocumentItem[];
    }).documents ?? []
  );
}

async function getDocument(
  id: number,
): Promise<DocumentDetails> {
  const response = await fetch(
    `${API_BASE_URL}/documents/${id}`,
    {
      headers: getAuthHeaders(),
    },
  );

  const data = await parseJson(response);

  if (!response.ok) {
    throw new DocumentApiError(
      getErrorMessage(
        data,
        "Unable to load document.",
      ),
      response.status,
      data,
    );
  }

  return data as DocumentDetails;
}

/* ======================================================
   DOCUMENT PREVIEW
====================================================== */

async function previewDocument(
  id: number,
): Promise<string> {
  const response = await fetch(
    `${API_BASE_URL}/documents/${id}/preview`,
    {
      headers: getAuthHeaders(),
    },
  );

  if (!response.ok) {
    const data = await parseJson(response);

    throw new DocumentApiError(
      getErrorMessage(
        data,
        "Unable to preview document.",
      ),
      response.status,
      data,
    );
  }

  const blob = await response.blob();

  return URL.createObjectURL(blob);
}


async function deleteDocument(
  id: number,
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/documents/${id}`,
    {
      method: "DELETE",
      headers: getAuthHeaders(),
    },
  );

  if (!response.ok) {
    const data = await parseJson(response);

    throw new DocumentApiError(
      getErrorMessage(
        data,
        "Unable to delete document.",
      ),
      response.status,
      data,
    );
  }
}

/* ======================================================
   DEFAULT EXPORT
====================================================== */

const documentApi = {
  upload: uploadDocument,
  list: getDocuments,
  getById: getDocument,
  preview: previewDocument,
  delete: deleteDocument,
};

export {
  uploadDocument,
  getDocuments,
  getDocument,
  previewDocument,
  deleteDocument,
};

export default documentApi;