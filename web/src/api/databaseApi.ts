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

export const databaseApi = {
  connect: (payload: DatabaseConnectionRequest) =>
    apiClient.post("/databases/connect", payload),

  getConnections: () =>
    apiClient.get("/databases/connections"),

  getSchema: (connectionId: string) =>
    apiClient.get(`/databases/${connectionId}/schema`),

  getTables: (connectionId: string) =>
    apiClient.get(`/databases/${connectionId}/tables`),

  startIndex: (
    connectionId: string,
    tables: string[],
  ) =>
    apiClient.post("/databases/index", {
      connection_id: connectionId,
      tables,
    }),

  getIndexStatus: (jobId: string) =>
    apiClient.get(`/databases/index/${jobId}`),

  askAI: (
    connectionId: string,
    question: string,
  ) =>
    apiClient.post("/databases/query", {
      connection_id: connectionId,
      question,
    }),

  queryHistory: (connectionId: string) =>
    apiClient.get(
      `/databases/${connectionId}/history`,
    ),

  deleteConnection: (
    connectionId: string,
  ) =>
    apiClient.delete(
      `/databases/${connectionId}`,
    ),
};