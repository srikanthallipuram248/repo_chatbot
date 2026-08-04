import apiClient from "./apiClient";

export interface DatabaseConnectionRequest {
  connectionName: string;
  databaseType: string;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
}

export interface AskDatabaseRequest {
  connectionId: string;
  question: string;
}

export const databaseApi = {
  // =====================================================
  // Connection
  // =====================================================

  connect: (
    payload: DatabaseConnectionRequest,
  ) =>
    apiClient.post(
      "/databases/connect",
      payload,
    ),

  testConnection: (
    payload: DatabaseConnectionRequest,
  ) =>
    apiClient.post(
      "/databases/test",
      payload,
    ),

  getConnections: () =>
    apiClient.get(
      "/databases/connections",
    ),

  deleteConnection: (
    connectionId: string,
  ) =>
    apiClient.delete(
      `/databases/${connectionId}`,
    ),

  // =====================================================
  // Schema
  // =====================================================

  getSchema: (
    connectionId: string,
  ) =>
    apiClient.get(
      `/databases/${connectionId}/schema`,
    ),

  getTables: (
    connectionId: string,
  ) =>
    apiClient.get(
      `/databases/${connectionId}/tables`,
    ),

  // =====================================================
  // Indexing
  // =====================================================

  startIndex: (
    connectionId: string,
    tables: string[],
  ) =>
    apiClient.post(
      `/databases/${connectionId}/index`,
      {
        tables,
      },
    ),

  getIndexProgress: (
    connectionId: string,
  ) =>
    apiClient.get(
      `/databases/${connectionId}/index`,
    ),

  reindex: (
    connectionId: string,
  ) =>
    apiClient.post(
      `/databases/${connectionId}/reindex`,
    ),

  // =====================================================
  // Dashboard
  // =====================================================

  getDashboard: (
    connectionId: string,
  ) =>
    apiClient.get(
      `/databases/${connectionId}/dashboard`,
    ),

  // =====================================================
  // AI Query
  // =====================================================

  askAI: (
    payload: AskDatabaseRequest,
  ) =>
    apiClient.post(
      "/databases/query",
      {
        connection_id:
          payload.connectionId,
        question:
          payload.question,
      },
    ),

  getQueryHistory: (
    connectionId: string,
  ) =>
    apiClient.get(
      `/databases/${connectionId}/history`,
    ),
};