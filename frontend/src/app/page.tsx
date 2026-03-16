"use client";

import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Sparkles, BarChart3, Brain, Upload, ArrowRight, Zap, Shield, Clock } from "lucide-react";

export default function Home() {
  const router = useRouter();

  const features = [
    {
      icon: Brain,
      title: "Natural Language Queries",
      description: "Ask business questions in plain English. Our AI converts them to precise SQL.",
    },
    {
      icon: BarChart3,
      title: "Smart Visualizations",
      description: "12 chart types auto-selected based on your data shape and query intent.",
    },
    {
      icon: Upload,
      title: "CSV Upload & Analysis",
      description: "Drag and drop any CSV file. Schema detection and analysis in seconds.",
    },
    {
      icon: Zap,
      title: "AI-Powered Insights",
      description: "Statistical analysis combined with Gemini-generated narrative insights.",
    },
    {
      icon: Shield,
      title: "Hallucination-Free",
      description: "SQL validation, injection prevention, and result verification built-in.",
    },
    {
      icon: Clock,
      title: "Real-Time Dashboards",
      description: "Sub-5-second query-to-visualization pipeline with live updates.",
    },
  ];

  return (
    <div className="min-h-screen" style={{ backgroundColor: "#F8FAFB" }}>
      {/* Hero Section */}
      <div
        className="relative overflow-hidden"
        style={{ background: "linear-gradient(135deg, #00296B 0%, #003F88 50%, #00509D 100%)" }}
      >
        {/* Decorative circles */}
        <div className="absolute -top-32 -right-32 w-96 h-96 rounded-full opacity-10" style={{ backgroundColor: "#FDC500" }} />
        <div className="absolute -bottom-24 -left-24 w-80 h-80 rounded-full opacity-5" style={{ backgroundColor: "#FFD500" }} />

        <div className="relative z-10 max-w-5xl mx-auto px-6 py-20 text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7 }}
          >
            <div className="flex items-center justify-center gap-2 mb-6">
              <div className="w-12 h-12 rounded-xl flex items-center justify-center" style={{ backgroundColor: "#FDC500" }}>
                <Sparkles size={24} style={{ color: "#00296B" }} />
              </div>
            </div>

            <h1 className="text-4xl md:text-6xl font-bold mb-4" style={{ color: "#FFFFFF" }}>
              Insight<span style={{ color: "#FDC500" }}>Flow</span> AI
            </h1>

            <p className="text-lg md:text-xl mb-3 max-w-2xl mx-auto" style={{ color: "#B0C4DE" }}>
              Conversational Business Intelligence Platform
            </p>

            <p className="text-sm md:text-base mb-8 max-w-xl mx-auto" style={{ color: "#7B9CC0" }}>
              Transform natural language into interactive dashboards.
              Powered by Google Gemini. No SQL knowledge needed.
            </p>

            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => router.push("/dashboard")}
              className="px-8 py-4 rounded-xl text-base font-bold flex items-center gap-3 mx-auto transition-shadow"
              style={{ backgroundColor: "#FDC500", color: "#00296B", boxShadow: "0 4px 20px rgba(253,197,0,0.4)" }}
            >
              Launch Dashboard <ArrowRight size={18} />
            </motion.button>
          </motion.div>
        </div>
      </div>

      {/* Features */}
      <div className="max-w-5xl mx-auto px-6 py-20">
        <h2 className="text-2xl font-bold text-center mb-12" style={{ color: "#00296B" }}>
          Everything you need for data-driven decisions
        </h2>

        <div className="grid md:grid-cols-3 gap-6">
          {features.map((f, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="rounded-xl p-6 transition-shadow hover:shadow-lg"
              style={{ backgroundColor: "#fff", border: "1px solid #E2E8F0" }}
            >
              <div
                className="w-10 h-10 rounded-lg flex items-center justify-center mb-4"
                style={{ backgroundColor: "#EFF6FF" }}
              >
                <f.icon size={20} style={{ color: "#00509D" }} />
              </div>
              <h3 className="text-sm font-semibold mb-2" style={{ color: "#00296B" }}>
                {f.title}
              </h3>
              <p className="text-xs leading-relaxed" style={{ color: "#64748B" }}>
                {f.description}
              </p>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <footer className="text-center py-8 border-t" style={{ borderColor: "#E2E8F0" }}>
        <p className="text-xs" style={{ color: "#64748B" }}>
          InsightFlow AI v1.0.0 · Built with Next.js, FastAPI & Google Gemini
        </p>
      </footer>
    </div>
  );
}
