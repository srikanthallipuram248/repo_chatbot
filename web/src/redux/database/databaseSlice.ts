import { createSlice } from "@reduxjs/toolkit";
import type { PayloadAction } from "@reduxjs/toolkit";

export interface DatabaseConnection {
  id: string;

  connectionName: string;

  databaseType: string;

  host: string;

  port?: number;

  database: string;

  username?: string;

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

  rows?: string;
}

export interface DatabaseTable {
  name: string;

  schema: string;

  rows: number;

  size: string;

  selected: boolean;

  recommended?: boolean;
}

export interface IndexStatus {
  status:
    | "idle"
    | "running"
    | "completed"
    | "failed";

  progress: number;

  currentStep: string;

  statistics: {
    processedTables: number;
    totalTables: number;
    processedChunks: number;
    embeddings: number;
    etaSeconds: number;
  };
}

export interface TestConnectionResult {
  success: boolean;

  message: string;

  latency?: number;
}

export interface DashboardStatistics {
  tables: number;

  schemas: number;

  views: number;

  size: string;

  health: string;

  queries: number;
}

export interface DashboardData {
  statistics: DashboardStatistics;

  largestTables: DatabaseTable[];

  recentQueries: string[];

  summary?: {
    message: string;

    lastIndexed: string;
  };
}

interface DatabaseState {
  loading: boolean;

  error: string | null;

  connections: DatabaseConnection[];

  activeConnection: DatabaseConnection | null;

  testConnection: TestConnectionResult | null;

  schema: DatabaseSchema | null;

  tables: DatabaseTable[];

  dashboard: DashboardData | null;

  indexStatus: IndexStatus;

  queryHistory: string[];
}

const initialState: DatabaseState = {
  loading: false,

  error: null,

  connections: [],

  activeConnection: null,

  testConnection: null,

  schema: null,

  tables: [],

  dashboard: null,

  indexStatus: {
    status: "idle",
    progress: 0,
    currentStep: "",
    statistics: {
      processedTables: 0,
      totalTables: 0,
      processedChunks: 0,
      embeddings: 0,
      etaSeconds: 0,
    },
  },

  queryHistory: [],
};

const databaseSlice = createSlice({
  name: "database",

  initialState,

  reducers: {

  // =====================================================
  // UI
  // =====================================================

  setLoading(
    state,
    action: PayloadAction<boolean>,
  ) {
    state.loading = action.payload;
  },

  setError(
    state,
    action: PayloadAction<string | null>,
  ) {
    state.error = action.payload;
  },

  // =====================================================
  // Connections
  // =====================================================

  setConnections(
    state,
    action: PayloadAction<
      DatabaseConnection[]
    >,
  ) {
    state.connections = action.payload;
  },

  setActiveConnection(
    state,
    action: PayloadAction<
      DatabaseConnection | null
    >,
  ) {
    state.activeConnection =
      action.payload;
  },

  setTestConnection(
    state,
    action: PayloadAction<
      TestConnectionResult | null
    >,
  ) {
    state.testConnection =
      action.payload;
  },

  // =====================================================
  // Schema
  // =====================================================

  setSchema(
    state,
    action: PayloadAction<
      DatabaseSchema | null
    >,
  ) {
    state.schema = action.payload;
  },

  // =====================================================
// Tables
// =====================================================

setTables(
  state,
  action: PayloadAction<
    DatabaseTable[]
  >,
) {
  state.tables = action.payload;
},

toggleTableSelection(
  state,
  action: PayloadAction<string>,
) {
  const table = state.tables.find(
    (item) =>
      item.name === action.payload,
  );

  if (table) {
    table.selected =
      !table.selected;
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

// =====================================================
// Indexing
// =====================================================

setIndexStatus(
  state,
  action: PayloadAction<IndexStatus>,
) {
  state.indexStatus = action.payload;
},

// =====================================================
// Dashboard
// =====================================================

setDashboard(
  state,
  action: PayloadAction<
    DashboardData | null
  >,
) {
  state.dashboard = action.payload;
},

// =====================================================
// Query History
// =====================================================

setQueryHistory(
  state,
  action: PayloadAction<string[]>,
) {
  state.queryHistory =
    action.payload;
},

// =====================================================
// Reset
// =====================================================

resetDatabaseState() {
  return initialState;
},

},
});
export const {
  // =====================================================
  // UI
  // =====================================================

  setLoading,
  setError,

  // =====================================================
  // Connections
  // =====================================================

  setConnections,
  setActiveConnection,
  setTestConnection,

  // =====================================================
  // Schema
  // =====================================================

  setSchema,

  // =====================================================
  // Tables
  // =====================================================

  setTables,
  toggleTableSelection,
  selectAllTables,
  clearTableSelection,

  // =====================================================
  // Indexing
  // =====================================================

  setIndexStatus,

  // =====================================================
  // Dashboard
  // =====================================================

  setDashboard,

  // =====================================================
  // Query History
  // =====================================================

  setQueryHistory,

  // =====================================================
  // Reset
  // =====================================================

  resetDatabaseState,
} = databaseSlice.actions;

export default databaseSlice.reducer;