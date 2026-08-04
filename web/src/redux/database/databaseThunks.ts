import type { AppDispatch } from "../store";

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
  setDashboard,
  setTestConnection,
} from "./databaseSlice";

/* ============================================================
   Error Helper
============================================================ */

const getErrorMessage = (
  error: any,
  fallback: string,
): string => {

  return (
    error?.response?.data?.detail ??
    error?.message ??
    fallback
  );

};

/* ============================================================
   Connect Database
============================================================ */

export const connectDatabase =
  (payload: any) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.connect(
          payload,
        );

      dispatch(
        setActiveConnection(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Failed to connect database.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

/* ============================================================
   Test Connection
============================================================ */

export const testConnection =
  (payload: any) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.testConnection(
          payload,
        );

      dispatch(
        setTestConnection(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Connection test failed.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

  /* ============================================================
   Load Connections
============================================================ */

export const loadConnections =
  () =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.getConnections();

      dispatch(
        setConnections(
          response.data,
        ),
      );

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to load connections.",
          ),
        ),
      );

    } finally {

      dispatch(setLoading(false));

    }

  };
  /* ============================================================
   Load Schema
============================================================ */

export const loadSchema =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.getSchema(
          connectionId,
        );

      dispatch(
        setSchema(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to load database schema.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

/* ============================================================
   Load Tables
============================================================ */

export const loadTables =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.getTables(
          connectionId,
        );

      dispatch(
        setTables(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to load database tables.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };
  /* ============================================================
   Start Database Indexing
============================================================ */

export const startIndexing =
  (
    connectionId: string,
    tables: string[],
  ) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.startIndex(
          connectionId,
          tables,
        );

      /*
       response example

       {
         jobId: "...",
         status: "started"
       }
      */

      dispatch(
        setIndexStatus(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Failed to start database indexing.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

/* ============================================================
   Load Index Progress
============================================================ */

export const loadIndexStatus =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      const response =
        await databaseApi.getIndexProgress(
          connectionId,
        );

      dispatch(
        setIndexStatus(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to load indexing progress.",
          ),
        ),
      );

      throw error;

    }

  };

/* ============================================================
   Re-index Database
============================================================ */

export const reindexDatabase =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.reindex(
          connectionId,
        );

      dispatch(
        setIndexStatus(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Failed to re-index database.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };
  /* ============================================================
   Load Database Dashboard
============================================================ */

export const loadDatabaseDashboard =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.getDashboard(
          connectionId,
        );

      dispatch(
        setDashboard(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to load database dashboard.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

/* ============================================================
   Load Query History
============================================================ */

export const loadQueryHistory =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.getQueryHistory(
          connectionId,
        );

      dispatch(
        setQueryHistory(
          response.data,
        ),
      );

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to load query history.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

  /* ============================================================
   Ask Database AI
============================================================ */

export const askDatabaseAI =
  (
    connectionId: string,
    question: string,
  ) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      const response =
        await databaseApi.askAI({
          connectionId,
          question,
        });

      return response.data;

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Unable to process AI query.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };

/* ============================================================
   Delete Connection
============================================================ */

export const deleteConnection =
  (connectionId: string) =>
  async (dispatch: AppDispatch) => {

    try {

      dispatch(setLoading(true));

      dispatch(setError(null));

      await databaseApi.deleteConnection(
        connectionId,
      );

      await dispatch(
        loadConnections() as any,
      );

    } catch (error: any) {

      dispatch(
        setError(
          getErrorMessage(
            error,
            "Failed to delete connection.",
          ),
        ),
      );

      throw error;

    } finally {

      dispatch(setLoading(false));

    }

  };