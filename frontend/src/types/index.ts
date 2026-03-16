/* ========== TypeScript Type Definitions for InsightFlow AI ========== */

/* ---------- Chart Types ---------- */
export type ChartType =
  | "line_chart"
  | "multi_line"
  | "bar_chart"
  | "horizontal_bar"
  | "grouped_bar"
  | "pie_chart"
  | "area_chart"
  | "stacked_area"
  | "scatter_plot"
  | "histogram"
  | "heatmap"
  | "kpi_card"
  | "table_view";

/* ---------- API Response Types ---------- */
export interface QueryMetadata {
  original_query: string;
  intent: string;
  confidence: number;
  tables_referenced: string[];
  execution_time_ms: number;
}

export interface SummaryStats {
  sum?: number;
  avg?: number;
  min?: number;
  max?: number;
  count?: number;
}

export interface DataResults {
  rows: Record<string, unknown>[];
  columns: string[];
  row_count: number;
  column_types: Record<string, string>;
  summary_stats: Record<string, SummaryStats>;
}

export interface SQLGenerated {
  query_text: string;
  tables_referenced: string[];
}

export interface ChartConfig {
  type: ChartType;
  data: Record<string, unknown>[];
  config: Record<string, unknown>;
  colors: string[];
  responsive: boolean;
}

export interface InsightItem {
  type: string;
  text: string;
  icon: string;
  confidence: number;
}

export interface QueryResponse {
  status: "success" | "error";
  query_metadata: QueryMetadata;
  data_results: DataResults;
  sql_generated: SQLGenerated;
  chart_config: ChartConfig;
  insights: InsightItem[];
  suggestions: string[];
  generation_time_ms: number;
}

export interface ErrorResponse {
  status: "error";
  message: string;
  suggestion?: string;
  debug_info?: string;
}

export interface UploadResponse {
  status: string;
  table_name: string;
  row_count: number;
  schema: {
    columns: { name: string; type: string; nullable: boolean }[];
  };
  sample_data: Record<string, unknown>[];
  metadata: {
    dimensions: string[];
    measures: string[];
    dates: string[];
    key_metrics: string[];
  };
}

export interface SuggestionsResponse {
  suggestions: string[];
  has_data: boolean;
  tables?: string[];
}

export interface HealthResponse {
  status: string;
  version: string;
  database: string;
  tables: string[];
  table_count: number;
  gemini_configured: boolean;
}

/* ---------- Chat Types ---------- */
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  response?: QueryResponse;
}

/* ---------- UI State ---------- */
export interface ActiveFilters {
  [key: string]: string[];
}
