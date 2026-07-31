// ==========================================================
// CHAT ATTACHMENT STATUS
// ==========================================================

export type ChatAttachmentStatus =
  | "pending"
  | "uploading"
  | "ready"
  | "error";


// ==========================================================
// CHAT ATTACHMENT
// ==========================================================

export interface ChatAttachment {
  // Frontend-only unique identifier.
  //
  // This exists before the backend creates or resolves
  // a document_id.
  localId: string;


  // PostgreSQL Document.id.
  //
  // Available after the document upload API succeeds.
  documentId: number | null;


  // Original browser file.
  //
  // Used only while uploading.
  file: File;


  // Display information.
  fileName: string;

  fileType: string;

  fileSize: number;


  // Upload / processing lifecycle.
  status: ChatAttachmentStatus;


  // Backend response information.
  message?: string;

  chunksSaved?: number;

  chunksIndexed?: number;


  // Upload error.
  error?: string;
}


// ==========================================================
// CREATE ATTACHMENT
// ==========================================================

export function createChatAttachment(
  file: File,
): ChatAttachment {
  return {
    localId: createAttachmentId(),

    documentId: null,

    file,

    fileName: file.name,

    fileType: getFileExtension(
      file.name,
    ),

    fileSize: file.size,

    status: "pending",
  };
}


// ==========================================================
// ATTACHMENT ID
// ==========================================================

function createAttachmentId(): string {
  if (
    typeof crypto !== "undefined" &&
    typeof crypto.randomUUID === "function"
  ) {
    return crypto.randomUUID();
  }


  return [
    "attachment",
    Date.now(),
    Math.random()
      .toString(36)
      .slice(2),
  ].join("-");
}


// ==========================================================
// FILE EXTENSION
// ==========================================================

export function getFileExtension(
  fileName: string,
): string {
  const parts = fileName.split(".");


  if (parts.length <= 1) {
    return "";
  }


  return (
    parts.pop()?.toLowerCase() ?? ""
  );
}


// ==========================================================
// FILE SIZE FORMATTER
// ==========================================================

export function formatFileSize(
  bytes: number,
): string {
  if (!Number.isFinite(bytes)) {
    return "0 B";
  }


  if (bytes <= 0) {
    return "0 B";
  }


  const units = [
    "B",
    "KB",
    "MB",
    "GB",
  ];


  const unitIndex = Math.min(
    Math.floor(
      Math.log(bytes) /
        Math.log(1024),
    ),
    units.length - 1,
  );


  const value =
    bytes /
    Math.pow(
      1024,
      unitIndex,
    );


  const formattedValue =
    value >= 10 || unitIndex === 0
      ? Math.round(value).toString()
      : value.toFixed(1);


  return `${formattedValue} ${units[unitIndex]}`;
}


// ==========================================================
// READY ATTACHMENTS
// ==========================================================

export function getReadyDocumentIds(
  attachments: ChatAttachment[],
): number[] {
  return Array.from(
    new Set(
      attachments
        .filter(
          (
            attachment,
          ): attachment is ChatAttachment & {
            documentId: number;
          } =>
            attachment.status === "ready" &&
            typeof attachment.documentId ===
              "number",
        )
        .map(
          (attachment) =>
            attachment.documentId,
        ),
    ),
  );
}


// ==========================================================
// ATTACHMENT STATE HELPERS
// ==========================================================

export function hasUploadingAttachments(
  attachments: ChatAttachment[],
): boolean {
  return attachments.some(
    (attachment) =>
      attachment.status === "pending" ||
      attachment.status === "uploading",
  );
}


export function hasFailedAttachments(
  attachments: ChatAttachment[],
): boolean {
  return attachments.some(
    (attachment) =>
      attachment.status === "error",
  );
}