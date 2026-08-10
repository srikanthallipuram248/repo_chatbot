import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";


import type { ChatAttachment } from "./chatAttachment.types";

/* =========================================================
   CHAT ROLES
========================================================= */

export type ChatRole =
  | "user"
  | "assistant"
  | "system";

/* =========================================================
   AI RESPONSE TYPES
========================================================= */

export type AIResponseType =
  | "default"
  | "sql"
  | "repository"
  | "document"
  | "image"
  | "dashboard";

/* =========================================================
   MESSAGE STATUS
========================================================= */

export type ChatMessageStatus =
  | "pending"
  | "processing"
  | "streaming"
  | "completed"
  | "failed";

/* =========================================================
   CHAT SOURCE
========================================================= */

export interface ChatSource {
  type:
    | "document"
    | "repository"
    | "sql"
    | "drive"
    | "image"
    | "web";

  /*
   * Document identity
   */

  document_id?: string | number;

  chunk_id?: string | number;

  /*
   * Repository identity
   */

  repository_id?: string;

  /*
   * Google Drive identity
   */

  drive_file_id?: string;

  /*
   * Generic file identity
   */

  file_id?: string | number;

  /*
   * Display information
   */

  filename?: string;

  title?: string;

  page?: number;

  page_number?: number;

  /*
   * Retrieval score
   */

  score?: number;

  /*
   * External source
   */

  url?: string;

  /*
   * File information
   */

  mime_type?: string;

  size?: number;

  /*
   * Image information
   */

  thumbnail?: string;

  preview_url?: string;

  /*
   * Optional source metadata.
   *
   * Keeping this flexible allows backend source
   * providers to expose additional information without
   * breaking the frontend.
   */

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
   AI RESPONSE UI
========================================================= */

export interface ChatMetric {
  label: string;

  value: string | number;

  trend?:
    | "up"
    | "down"
    | "neutral";

  change?: string;

  color?:
    | "violet"
    | "green"
    | "blue"
    | "amber"
    | "red";

  icon?: string;

  description?: string;
}

/* =========================================================
   CHART DATA
========================================================= */

export interface ChartDataPoint {
  label: string;

  value: number;
}

/* =========================================================
   VISUALIZATION
========================================================= */

export interface ChatVisualization {
  available: boolean;

  type:
    | "line"
    | "bar"
    | "pie"
    | "area"
    | "table";

  title?: string;

  subtitle?: string;

  data: ChartDataPoint[];

  options?: Record<
    string,
    unknown
  >;

  height?: number;

  width?: number;
}

/* =========================================================
   AI ACTIONS
========================================================= */

export interface ChatAction {
  id: string;

  label: string;

  icon?: string;

  action:
    | "copy"
    | "share"
    | "save"
    | "download"
    | "export_pdf"
    | "export_word"
    | "export_excel"
    | "visualization"
    | "regenerate"
    | "speak";

  disabled?: boolean;

  tooltip?: string;
}

/* =========================================================
   REPOSITORY MESSAGE
========================================================= */

export type ChatMessageType =
  | "text"
  | "repository";

export interface RepositoryMessageData {
  repositoryId: string;

  repositoryName: string;

  repositoryUrl: string;

  sourceType:
    | "github"
    | "gitlab"
    | "bitbucket"
    | "azure";

  status:
    | "queued"
    | "cloning"
    | "indexing"
    | "embedding"
    | "completed"
    | "failed";

  progress: number;

  message?: string;

  dashboard?: RepositoryDashboardResponse;
}

/* =========================================================
   CHAT MESSAGE
========================================================= */

export interface ChatMessage {
  /* Basic */

  id: string;

  role: ChatRole;

  content: string;

  status: ChatMessageStatus;

  createdAt: string;

  /* User Attachments */

  attachments?: ChatAttachment[];

  /* Response */

  response_type?: AIResponseType;

  documents_found?: boolean;

  actions?: string[];

  originalQuestion?: string;

  /* Sources */

  sources: ChatSource[];

  /* Repository */

  messageType?: ChatMessageType;

  repository?: RepositoryMessageData;

  /* Metadata */

  message_metadata?: MessageMetadata;

  /* AI UI */

  summary?: string;

  metrics?: ChatMetric[];

  insights?: string[];

  suggestedQuestions?: string[];

  visualization?: ChatVisualization;

  uiActions?: ChatAction[];
}

/* =========================================================
   CONVERSATION
========================================================= */

export interface Conversation {
  id: string;

  title: string;

  created_at: string;

  updated_at: string;
}

/* =========================================================
   CREATE CONVERSATION
========================================================= */

export interface CreateConversationRequest {
  title?: string;
}

/* =========================================================
   RENAME CONVERSATION
========================================================= */

export interface RenameConversationRequest {
  title: string;
}

/* =========================================================
   CONVERSATION MESSAGE
========================================================= */

export interface ConversationMessage {
  id: string;

  role: ChatRole;

  content: string;

  created_at: string;

  sources?: ChatSource[] | null;

  response_type?: AIResponseType;

  messageType?: ChatMessageType;

  repository?: RepositoryMessageData;

  message_metadata?: MessageMetadata;

  summary?: string;

  metrics?: ChatMetric[];

  insights?: string[];

  suggestedQuestions?: string[];

  visualization?: ChatVisualization;

  uiActions?: ChatAction[];
}

/* =========================================================
   MESSAGE METADATA
========================================================= */

export interface MessageMetadata {
  answer_source?: string;

  knowledge_type?: string;

  repository_used?: boolean;

  image_used?: boolean;

  drive_used?: boolean;

  sql_used?: boolean;

  web_used?: boolean;

  repository?: {
    id: string;

    name: string;

    url: string;

    status: string;

    source_type:
      | "github"
      | "gitlab"
      | "bitbucket"
      | "azure";
  };
}

/* =========================================================
   CHAT REQUEST
========================================================= */

export interface ChatRequest {
  conversation_id: string;

  message: string;

  document_ids?: number[];

  repository_id?: string;

  web_search?: boolean;
}

/* =========================================================
   CHAT RESPONSE
========================================================= */

export interface ChatResponse {
  conversation_id: string;

  answer: string;

  response_type: AIResponseType;

  documents_found: boolean;

  sources: ChatSource[];

  actions: string[];

  message_metadata?: MessageMetadata;

  summary?: string;

  metrics?: ChatMetric[];

  insights?: string[];

  suggestedQuestions?: string[];

  visualization?: ChatVisualization;

  uiActions?: ChatAction[];
}

/* =========================================================
   STREAM STATUS
========================================================= */

export interface ChatStreamStatus {
  status:
    | "processing"
    | "searching"
    | "generating"
    | "completed";

  message: string;
}

/* =========================================================
   STREAM EVENTS
========================================================= */

export interface ChatStreamEventMap {
  status: ChatStreamStatus;

  message: {
    content: string;
  };

  delta: {
    content: string;
  };

  sources: {
    sources: ChatSource[];
  };

  metadata: {
    documents_found: boolean;

    response_type: AIResponseType;

    actions: string[];

    answer_source?: string;

    knowledge_type?: string;

    repository_used?: boolean;

    image_used?: boolean;

    drive_used?: boolean;

    sql_used?: boolean;

    web_used?: boolean;

    repository?: {
      id: string;

      name: string;

      url: string;

      status: string;

      source_type:
        | "github"
        | "gitlab"
        | "bitbucket"
        | "azure";
    };
  };

  ui: {
    summary?: string;

    metrics?: ChatMetric[];

    insights?: string[];

    suggestedQuestions?: string[];

    visualization?: ChatVisualization;

    uiActions?: ChatAction[];
  };

  done: {
    status: "completed";
  };

  error: {
    message: string;

    detail?: string;
  };
}

/* =========================================================
   STREAM EVENT NAME
========================================================= */

export type ChatStreamEventName =
  keyof ChatStreamEventMap;

/* =========================================================
   STREAM CALLBACKS
========================================================= */

export interface ChatStreamCallbacks {
  onStatus?: (
    status: ChatStreamStatus,
  ) => void;

  onMessage?: (
    content: string,
  ) => void;

  onDelta?: (
    content: string,
  ) => void;

  onSources?: (
    sources: ChatSource[],
  ) => void;

  onMetadata?: (
    metadata: ChatStreamEventMap["metadata"],
  ) => void;

  onUI?: (
    ui: ChatStreamEventMap["ui"],
  ) => void;

  onDone?: (
    data: ChatStreamEventMap["done"],
  ) => void;

  onError?: (
    error: Error,
  ) => void;
}