import type { RootState } from "../store";

// =====================================================
// Root Selector
// =====================================================

const databaseState = (state: RootState) =>
  state.database;

// =====================================================
// UI
// =====================================================

export const selectDatabaseLoading = (
  state: RootState,
) => databaseState(state).loading;

export const selectDatabaseError = (
  state: RootState,
) => databaseState(state).error;

// =====================================================
// Connections
// =====================================================

export const selectDatabaseConnections = (
  state: RootState,
) => databaseState(state).connections;

export const selectActiveConnection = (
  state: RootState,
) => databaseState(state).activeConnection;

export const selectTestConnection = (
  state: RootState,
) => databaseState(state).testConnection;

// =====================================================
// Schema
// =====================================================

export const selectDatabaseSchema = (
  state: RootState,
) => databaseState(state).schema;

// =====================================================
// Tables
// =====================================================

export const selectDatabaseTables = (
  state: RootState,
) => databaseState(state).tables;

export const selectSelectedTables = (
  state: RootState,
) =>
  databaseState(state).tables.filter(
    (table) => table.selected,
  );

// =====================================================
// Indexing
// =====================================================

export const selectIndexStatus = (
  state: RootState,
) => databaseState(state).indexStatus;

// =====================================================
// Dashboard
// =====================================================

export const selectDatabaseDashboard = (
  state: RootState,
) => databaseState(state).dashboard;

// =====================================================
// Query History
// =====================================================

export const selectQueryHistory = (
  state: RootState,
) => databaseState(state).queryHistory;


// =====================================================
// Index Progress
// =====================================================

export const selectIndexProgress = (
  state: RootState,
) => databaseState(state).indexStatus.progress;

export const selectIndexStatistics = (
  state: RootState,
) => ({
  processedTables: 0,
  totalTables: databaseState(state).tables.length,
  processedChunks: 0,
  embeddings: 0,
  etaSeconds: 0,
});

