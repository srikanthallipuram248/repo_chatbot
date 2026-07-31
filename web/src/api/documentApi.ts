import apiClient, { getAccessToken } from "./apiClient";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

export interface DocumentUploadResponse {
  id: number;

  message: string;

  processing_status: string;
}

export interface DocumentListItem {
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

function getAuthHeaders(): HeadersInit {
  const token = getAccessToken();

  if (!token) {
    return {};
  }

  return {
    Authorization: `Bearer ${token}`,
  };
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
        .map((x: any) => x.msg)
        .join(", ");
    }
  }

  return fallback;
}

export const documentApi = {
  async upload(
    file: File,
    title?: string,
  ): Promise<DocumentUploadResponse> {
    const formData = new FormData();

    formData.append(
      "title",
      title ?? file.name,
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

    const data = await parseJson(response);

    if (!response.ok) {
      console.log("Upload error:", data);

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
  },

  async list(): Promise<
    DocumentListItem[]
  > {
    const response = await fetch(
      `${API_BASE_URL}/documents`,
      {
        headers: getAuthHeaders(),
      },
    );

    const data = await parseJson(
      response,
    );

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

    const result =
      data as {
        documents?: DocumentListItem[];
      };

    return result.documents ?? [];
  },

  async getById(
    id: number,
  ): Promise<DocumentDetails> {
    const response = await fetch(
      `${API_BASE_URL}/documents/${id}`,
      {
        headers: getAuthHeaders(),
      },
    );

    const data = await parseJson(
      response,
    );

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
  },

  async delete(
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
      const data =
        await parseJson(response);

      throw new DocumentApiError(
        getErrorMessage(
          data,
          "Unable to delete document.",
        ),
        response.status,
        data,
      );
    }
  },
};

export default documentApi;