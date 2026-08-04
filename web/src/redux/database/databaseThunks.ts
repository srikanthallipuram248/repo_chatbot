import { AppDispatch } from "../store";

import { databaseApi } from "../../api/databaseApi";

import {
  setLoading,
  setError,
  setConnections,
  setActiveConnection,
  setSchema,
  setTables,
  setIndexStatus,
  setQueryHistory,
} from "./databaseSlice";


// ============================================
// Connect Database
// ============================================

export const connectDatabase =
  (payload: any) =>
  async (dispatch: AppDispatch) => {
    try {
      dispatch(setLoading(true));
      dispatch(setError(null));

      const response =
        await databaseApi.connect(payload);

      dispatch(
        setActiveConnection(response.data),
      );

      return response.data;
    } catch (error: any) {
      dispatch(
        setError(
          error?.response?.data?.detail ??
            "Failed to connect database.",
        ),
      );
      throw error;
    } finally {
      dispatch(setLoading(false));
    }
  };


// ============================================
// Load Connections
// ============================================

export const loadConnections =
  () =>
  async (dispatch: AppDispatch) => {
    try {
      dispatch(setLoading(true));

      const response =
        await databaseApi.getConnections();

      dispatch(
        setConnections(response.data),
      );
    } catch (error: any) {
      dispatch(
        setError(
          error?.response?.data?.detail ??
            "Unable to load connections.",
        ),
      );
    } finally {
      dispatch(setLoading(false));
    }
  };


// ============================================
// Load Schema
// ============================================

export const loadSchema =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {
    try {
      dispatch(setLoading(true));

      const response =
        await databaseApi.getSchema(
          connectionId,
        );

      dispatch(
        setSchema(response.data),
      );
    } catch (error: any) {
      dispatch(
        setError(
          error?.response?.data?.detail ??
            "Unable to load schema.",
        ),
      );
    } finally {
      dispatch(setLoading(false));
    }
  };


// ============================================
// Load Tables
// ============================================

export const loadTables =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {
    try {
      dispatch(setLoading(true));

      const response =
        await databaseApi.getTables(
          connectionId,
        );

      dispatch(
        setTables(response.data),
      );
    } catch (error: any) {
      dispatch(
        setError(
          error?.response?.data?.detail ??
            "Unable to load tables.",
        ),
      );
    } finally {
      dispatch(setLoading(false));
    }
  };


// ============================================
// Start Indexing
// ============================================

export const startIndexing =
  (
    connectionId: string,
    tables: string[],
  ) =>
  async (dispatch: AppDispatch) => {
    try {
      dispatch(setLoading(true));

      const response =
        await databaseApi.startIndex(
          connectionId,
          tables,
        );

      return response.data;
    } catch (error: any) {
      dispatch(
        setError(
          error?.response?.data?.detail ??
            "Failed to start indexing.",
        ),
      );
      throw error;
    } finally {
      dispatch(setLoading(false));
    }
  };


// ============================================
// Index Status
// ============================================

export const loadIndexStatus =
  (jobId: string) =>
  async (dispatch: AppDispatch) => {
    try {
      const response =
        await databaseApi.getIndexStatus(
          jobId,
        );

      dispatch(
        setIndexStatus(response.data),
      );
    } catch (error: any) {
      console.error(error);
    }
  };


// ============================================
// Query History
// ============================================

export const loadQueryHistory =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {
    try {
      const response =
        await databaseApi.queryHistory(
          connectionId,
        );

      dispatch(
        setQueryHistory(
          response.data,
        ),
      );
    } catch (error: any) {
      console.error(error);
    }
  };


// ============================================
// Delete Connection
// ============================================

export const deleteConnection =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {
    try {
      await databaseApi.deleteConnection(
        connectionId,
      );

      dispatch(loadConnections() as any);
    } catch (error) {
      console.error(error);
    }
  };