/* =========================================================
   METRICS
========================================================= */

export interface ChatMetric {
  label: string;

  value: string | number;

  trend?: "up" | "down" | "neutral";

  change?: string;

  color?:
    | "violet"
    | "green"
    | "blue"
    | "amber"
    | "red";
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
    | "bar"
    | "line"
    | "pie"
    | "area"
    | "table";

  title?: string;

  subtitle?: string;

  data: ChartDataPoint[];
}

/* =========================================================
   ACTIONS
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
}

/* =========================================================
   KPI CARD
========================================================= */

export interface KPI {
  title: string;

  value: string | number;

  subtitle?: string;

  trend?: "up" | "down" | "neutral";

  color?:
    | "green"
    | "red"
    | "blue"
    | "violet"
    | "amber";
}

/* =========================================================
   INSIGHT
========================================================= */

export interface Insight {
  title?: string;

  description: string;

  severity?:
    | "info"
    | "success"
    | "warning"
    | "danger";
}

/* =========================================================
   AI UI MODEL
========================================================= */

export interface AIResponseUI {
  summary?: string;

  metrics?: ChatMetric[];

  kpis?: KPI[];

  insights?: Insight[];

  visualization?: ChatVisualization;

  suggestedQuestions?: string[];

  actions?: ChatAction[];
}