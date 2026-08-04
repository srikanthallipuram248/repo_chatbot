import { createSlice, PayloadAction } from "@reduxjs/toolkit";

export interface DatabaseConnection {
  id: string;
  connectionName: string;
  databaseType: string;
  host: string;
  database: string;
  connected: boolean;
}

export interface DatabaseSchema {
  version: string;
  schemas: number;
  tables: number;
  views: number;
  procedures: number;
  indexes: number;
  size: string;
}

export interface DatabaseTable {
  name: string;
  schema: string;
  rows: number;
  size: string;
  selected: boolean;
}

export interface IndexStatus {
  status: "idle" | "running" | "completed" | "failed";
  progress: number;
  currentStep: string;
}

interface DatabaseState {
  loading: boolean;

  error: string | null;

  connections: DatabaseConnection[];

  activeConnection: DatabaseConnection | null;

  schema: DatabaseSchema | null;

  tables: DatabaseTable[];

  indexStatus: IndexStatus;

  queryHistory: string[];
}

const initialState: DatabaseState = {
  loading: false,

  error: null,

  connections: [],

  activeConnection: null,

  schema: null,

  tables: [],

  queryHistory: [],

  indexStatus: {
    status: "idle",
    progress: 0,
    currentStep: "",
  },
};

const databaseSlice = createSlice({
  name: "database",

  initialState,

  reducers: {
    setLoading(state, action: PayloadAction<boolean>) {
      state.loading = action.payload;
    },

    setError(
      state,
      action: PayloadAction<string | null>,
    ) {
      state.error = action.payload;
    },

    setConnections(
      state,
      action: PayloadAction<DatabaseConnection[]>,
    ) {
      state.connections = action.payload;
    },

    setActiveConnection(
      state,
      action: PayloadAction<DatabaseConnection | null>,
    ) {
      state.activeConnection = action.payload;
    },

    setSchema(
      state,
      action: PayloadAction<DatabaseSchema | null>,
    ) {
      state.schema = action.payload;
    },

    setTables(
      state,
      action: PayloadAction<DatabaseTable[]>,
    ) {
      state.tables = action.payload;
    },

    toggleTableSelection(
      state,
      action: PayloadAction<string>,
    ) {
      const table = state.tables.find(
        (item) => item.name === action.payload,
      );

      if (table) {
        table.selected = !table.selected;
      }
    },

    selectAllTables(state) {
      state.tables.forEach((table) => {
        table.selected = true;
      });
    },

    clearTableSelection(state) {
      state.tables.forEach((table) => {
        table.selected = false;
      });
    },

    setIndexStatus(
      state,
      action: PayloadAction<IndexStatus>,
    ) {
      state.indexStatus = action.payload;
    },

    setQueryHistory(
      state,
      action: PayloadAction<string[]>,
    ) {
      state.queryHistory = action.payload;
    },

    resetDatabaseState() {
      return initialState;
    },
  },
});

export const {
  setLoading,
  setError,
  setConnections,
  setActiveConnection,
  setSchema,
  setTables,
  toggleTableSelection,
  selectAllTables,
  clearTableSelection,
  setIndexStatus,
  setQueryHistory,
  resetDatabaseState,
} = databaseSlice.actions;

export default databaseSlice.reducer;