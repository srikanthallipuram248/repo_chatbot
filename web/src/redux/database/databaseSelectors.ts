import { RootState } from "../store";

// ============================================
// Root
// ============================================

const databaseState = (state: RootState) =>
  state.database;

// ============================================
// Loading
// ============================================

export const selectDatabaseLoading = (
  state: RootState,
) => databaseState(state).loading;

// ============================================
// Error
// ============================================

export const selectDatabaseError = (
  state: RootState,
) => databaseState(state).error;

// ============================================
// Connections
// ============================================

export const selectConnections = (
  state: RootState,
) => databaseState(state).connections;

export const selectActiveConnection = (
  state: RootState,
) => databaseState(state).activeConnection;

// ============================================
// Schema
// ============================================

export const selectSchema = (
  state: RootState,
) => databaseState(state).schema;

// ============================================
// Tables
// ============================================

export const selectTables = (
  state: RootState,
) => databaseState(state).tables;

export const selectSelectedTables = (
  state: RootState,
) =>
  databaseState(state).tables.filter(
    (table) => table.selected,
  );

// ============================================
// Index Status
// ============================================

export const selectIndexStatus = (
  state: RootState,
) => databaseState(state).indexStatus;

// ============================================
// Query History
// ============================================

export const selectQueryHistory = (
  state: RootState,
) => databaseState(state).queryHistory;