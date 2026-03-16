/* ========== Dashboard Zustand Store ========== */
import { create } from "zustand";
import type { QueryResponse } from "@/types";

interface DashboardState {
  dashboards: QueryResponse[];
  currentDashboard: QueryResponse | null;
  isLoading: boolean;
  error: string | null;

  setCurrentDashboard: (d: QueryResponse) => void;
  addDashboard: (d: QueryResponse) => void;
  setLoading: (l: boolean) => void;
  setError: (e: string | null) => void;
  clearDashboards: () => void;
}

export const useDashboardStore = create<DashboardState>((set) => ({
  dashboards: [],
  currentDashboard: null,
  isLoading: false,
  error: null,

  setCurrentDashboard: (dashboard) =>
    set({ currentDashboard: dashboard, error: null }),
  addDashboard: (dashboard) =>
    set((s) => ({
      dashboards: [dashboard, ...s.dashboards],
      currentDashboard: dashboard,
    })),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),
  clearDashboards: () =>
    set({ dashboards: [], currentDashboard: null, error: null }),
}));
