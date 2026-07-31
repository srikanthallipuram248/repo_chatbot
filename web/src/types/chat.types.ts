/* =========================================================
   CHAT ROLES
========================================================= */

export type ChatRole =
  | "user"
  | "assistant"
  | "system";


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
  type: "document" | "web";

  document_id?: string;

  chunk_id?: string;

  filename?: string;

  title?: string;

  page?: number;

  page_number?: number;

  score?: number;

  url?: string;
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
}


/* =========================================================
   CHAT MESSAGE
========================================================= */

export interface ChatMessage {
  id: string;

  role: ChatRole;

  content: string;

  status: ChatMessageStatus;

  sources: ChatSource[];

  documents_found?: boolean;

  response_type?: string;

  actions?: string[];

  createdAt: string;

  originalQuestion?: string;

  /* New */

  messageType?: ChatMessageType;

  repository?: RepositoryMessageData;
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
   MESSAGE HISTORY
========================================================= */

export interface ConversationMessage {
  id: string;

  role: ChatRole;

  content: string;

  sources?: ChatSource[] | null;

  created_at: string;
}


/* =========================================================
   CHAT REQUEST
========================================================= */

export interface ChatRequest {
  conversation_id: string;

  message: string;

  /**
   * Selected documents for document search.
   */
  document_ids?: number[];

  /**
   * Enable web search if document search
   * does not produce a suitable answer.
   */
  web_search?: boolean;
}

/* =========================================================
   CHAT RESPONSE
========================================================= */

export interface ChatResponse {
  conversation_id: string;

  answer: string;

  sources: ChatSource[];

  documents_found: boolean;

  response_type: string;

  actions: string[];
}

/* =========================================================
   STREAM STATUS
========================================================= */

export interface ChatStreamStatus {
  status:
    | "processing"
    | "searching"
    | "generating";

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

    response_type: string;

    actions: string[];
  };

  done: {
    status: "completed";
  };

  error: {
    message: string;
    detail?: string;
  };
}

export type ChatStreamEventName =
  keyof ChatStreamEventMap;


/* =========================================================
   STREAM CALLBACKS
========================================================= */

export interface ChatStreamCallbacks {
  onStatus?: (
    status: ChatStreamStatus
  ) => void;

  onMessage?: (
    content: string
  ) => void;

  onDelta?: (
    content: string
  ) => void;

  onSources?: (
    sources: ChatSource[]
  ) => void;

  onMetadata?: (
    metadata: ChatStreamEventMap["metadata"]
  ) => void;

  onDone?: (
    data: ChatStreamEventMap["done"]
  ) => void;

  onError?: (
    error: Error
  ) => void;
}