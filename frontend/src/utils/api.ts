/* ========== API Client Utility ========== */
import axios from "axios";
import type { QueryResponse, UploadResponse, SuggestionsResponse, HealthResponse } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 120000,
  headers: { "Content-Type": "application/json" },
});

/* --- Query --- */
export async function sendQuery(
  query: string,
  tableName?: string,
  conversationId?: string,
): Promise<QueryResponse> {
  const { data } = await api.post("/api/query", {
    query,
    table_name: tableName || null,
    filters: {},
    conversation_id: conversationId || null,
  });
  return data;
}

/* --- Chat --- */
export async function sendChatMessage(
  message: string,
  conversationId: string,
  context?: Record<string, unknown>,
) {
  const { data } = await api.post("/api/chat", {
    message,
    conversation_id: conversationId,
    context: context || {},
  });
  return data;
}

/* --- Upload CSV --- */
export async function uploadCSV(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await api.post("/api/upload-csv", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    timeout: 120000,
  });
  return data;
}

/* --- Suggestions --- */
export async function getSuggestions(): Promise<SuggestionsResponse> {
  const { data } = await api.get("/api/suggestions");
  return data;
}

/* --- Health --- */
export async function checkHealth(): Promise<HealthResponse> {
  const { data } = await api.get("/api/health");
  return data;
}

/* --- Export --- */
export async function exportData(
  rows: Record<string, unknown>[],
  format: "csv" | "json" = "csv",
  filename = "export",
) {
  const { data } = await api.post(
    "/api/export",
    { data: rows, format, filename },
    { responseType: "blob" },
  );

  // Trigger download
  const blob = new Blob([data]);
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${filename}.${format}`;
  a.click();
  URL.revokeObjectURL(url);
}

/* --- Analytics --- */
export async function getAnalytics() {
  const { data } = await api.get("/api/analytics");
  return data;
}

/* --- Datasets --- */
export async function getDatasets() {
  const { data } = await api.get("/api/datasets");
  return data;
}

export async function deleteDataset(tableName: string) {
  const { data } = await api.delete(`/api/datasets/${tableName}`);
  return data;
}
