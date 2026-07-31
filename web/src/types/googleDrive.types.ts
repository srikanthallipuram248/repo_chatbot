/**
 * Google Drive Account
 */
export interface DriveAccount {
    id: number;

    email: string;

    display_name: string | null;

    is_default: boolean;

    is_active: boolean;

    created_at: string;
}

export interface ApiResponse<T> {
    success: boolean;
    message: string;
    data: T;
    errors?: unknown;
}

/**
 * Google Drive File
 */
export interface DriveFile {
    id: string;

    name: string;

    mime_type: string;

    size: number | null;

    modified_time: string | null;

    web_view_link: string | null;

    icon_link: string | null;

    thumbnail_link: string | null;

    is_folder: boolean;
}

/**
 * Google Drive File List Response
 */
export interface DriveFilesResponse {
    files: DriveFile[];

    next_page_token: string | null;
}

/**
 * Import Request
 */
export interface ImportFilesRequest {
    account_id: number;

    file_ids: string[];
}

/**
 * Imported Document
 */
export interface ImportedDocument {
    id: number;

    title: string;

    processing_status: string;
}

/**
 * Import Response
 */
export interface ImportFilesResponse {
    message: string;

    documents: ImportedDocument[];
}

/**
 * Generic API Response
 */
export interface GoogleDriveMessageResponse {
    success: boolean;

    message: string;
}