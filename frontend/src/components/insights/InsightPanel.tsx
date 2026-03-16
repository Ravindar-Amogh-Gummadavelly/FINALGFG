"use client";

import React from "react";
import { motion } from "framer-motion";
import type { InsightItem } from "@/types";
import { ThumbsUp, ThumbsDown, Check } from "lucide-react";
import { useDashboardStore } from "@/stores/dashboardStore";

interface Props {
  insights: InsightItem[];
}

export default function InsightPanel({ insights }: Props) {
  const { currentDashboard } = useDashboardStore();
  const [feedbackSent, setFeedbackSent] = React.useState<Record<number, boolean>>({});

  if (!insights || insights.length === 0) return null;

  const handleFeedback = async (index: number, isPositive: boolean) => {
    if (feedbackSent[index]) return;
    
    try {
      await fetch("http://localhost:8002/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          insight_text: insights[index].text,
          is_positive: isPositive,
          conversation_id: "default_user", // in a real app, from context
        }),
      });
      setFeedbackSent(prev => ({ ...prev, [index]: true }));
    } catch (e) {
      console.error("Feedback failed", e);
    }
  };

  // Helper to render bold text from AI (Requirement 25)
  const renderText = (text: string) => {
    const parts = text.split(/(\*\*.*?\*\*)/g);
    return parts.map((part, i) => {
      if (part.startsWith("**") && part.endsWith("**")) {
        return <strong key={i} style={{ color: "#003F88" }}>{part.slice(2, -2)}</strong>;
      }
      return part;
    });
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.2 }}
      className="rounded-xl p-5 insight-panel-container"
      style={{ backgroundColor: "#fff", boxShadow: "0 2px 8px rgba(0,41,107,0.1)" }}
    >
      <h3 className="text-base font-semibold mb-4" style={{ color: "#00296B" }}>
        🔍 Key Insights
      </h3>
      <div className="space-y-3">
        {insights.map((insight, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 * i }}
            className="group flex items-start gap-4 p-4 rounded-lg transition-all hover:shadow-md"
            style={{ backgroundColor: "#F8FAFB", border: "1px solid #E2E8F0" }}
          >
            <span className="text-lg flex-shrink-0 mt-0.5">{insight.icon}</span>
            <div className="flex-1 min-w-0">
              <p className="text-sm leading-relaxed" style={{ color: "#0F172A" }}>
                {renderText(insight.text)}
              </p>
              <div className="flex items-center justify-between mt-3">
                <div className="flex items-center gap-2">
                  <span
                    className="text-xs px-2 py-0.5 rounded-full font-medium"
                    style={{
                      backgroundColor: insight.type === "anomaly" ? "#FEF3C7" : "#DBEAFE",
                      color: insight.type === "anomaly" ? "#92400E" : "#1E40AF",
                    }}
                  >
                    {insight.type}
                  </span>
                  <span className="text-xs" style={{ color: "#64748B" }}>
                    {Math.round(insight.confidence * 100)}% confidence
                  </span>
                </div>
                
                {/* Feedback Buttons (Requirement 10) */}
                <div className="flex items-center gap-1.5 opacity-0 group-hover:opacity-100 transition-opacity">
                  {feedbackSent[i] ? (
                    <span className="text-[10px] flex items-center gap-1 font-medium" style={{ color: "#10B981" }}>
                      <Check size={12} /> Optimization captured
                    </span>
                  ) : (
                    <>
                      <button 
                        onClick={() => handleFeedback(i, true)}
                        className="p-1.5 rounded-md hover:bg-white hover:text-green-600 transition-colors"
                        style={{ color: "#94A3B8" }}
                        title="Insightful"
                      >
                        <ThumbsUp size={14} />
                      </button>
                      <button 
                         onClick={() => handleFeedback(i, false)}
                        className="p-1.5 rounded-md hover:bg-white hover:text-red-600 transition-colors"
                        style={{ color: "#94A3B8" }}
                        title="Not useful"
                      >
                        <ThumbsDown size={14} />
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}
