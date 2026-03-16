"use client";

import React, { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { MessageSquare, Send, Brain, AlertCircle } from "lucide-react";
import { sendChatMessage } from "@/utils/api";

interface Message {
  role: "user" | "assistant";
  text: string;
  time: string;
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      text: "Hello! I'm your AI data analyst powered by Google Gemini. Ask me anything about your datasets — I can generate SQL, create charts, and provide insights!",
      time: new Date().toLocaleTimeString(),
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId] = useState(() => `conv_${Date.now()}`);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMsg: Message = {
      role: "user",
      text: input,
      time: new Date().toLocaleTimeString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    const query = input;
    setInput("");
    setIsLoading(true);

    try {
      const result = await sendChatMessage(query, conversationId);

      let responseText = "";
      if (result?.response?.status === "success") {
        const r = result.response;
        const parts: string[] = [];

        if (r.query_metadata?.original_query) {
          parts.push(`📊 **Query**: ${r.query_metadata.original_query}`);
        }
        if (r.sql_generated?.query_text) {
          parts.push(`\n💻 **SQL**: \`${r.sql_generated.query_text}\``);
        }
        if (r.data_results?.row_count !== undefined) {
          parts.push(`\n📈 **Results**: ${r.data_results.row_count} rows returned`);
        }
        if (r.chart_config?.type) {
          parts.push(`\n📉 **Chart**: ${r.chart_config.type.replace(/_/g, " ")}`);
        }
        if (r.insights?.key_findings?.length) {
          parts.push("\n\n💡 **Key Insights**:");
          r.insights.key_findings.forEach((f: string) => parts.push(`• ${f}`));
        }
        if (r.suggestions?.length) {
          parts.push("\n\n🔮 **Follow-up suggestions**:");
          r.suggestions.forEach((s: string) => parts.push(`→ ${s}`));
        }
        responseText = parts.join("\n") || "Analysis complete. Check the Dashboard for visualizations.";
      } else if (result?.response?.status === "error") {
        const msg = result.response.message || "Query processing failed";
        if (msg.includes("429") || msg.includes("quota") || msg.includes("Rate Limit")) {
          responseText = "⚠️ AI Rate Limit Reached. The Gemini API quota is temporarily exhausted. Please wait a moment and try again.";
        } else {
          responseText = `⚠️ ${msg}`;
        }
      } else {
        responseText = "I processed your request. Check the Dashboard for the full visualization.";
      }

      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: responseText, time: new Date().toLocaleTimeString() },
      ]);
    } catch (err: any) {
      const errMsg = err?.response?.data?.detail || err?.message || "Something went wrong";
      let displayMsg = `⚠️ ${errMsg}`;
      if (errMsg.includes("429") || errMsg.includes("quota")) {
        displayMsg = "⚠️ AI Rate Limit Reached. Please wait a moment and try again.";
      }
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: displayMsg, time: new Date().toLocaleTimeString() },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen" style={{ backgroundColor: "#F8FAFB" }}>
      <header className="px-6 py-4 border-b flex items-center justify-between bg-white">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: "#00296B" }}>
            <Brain size={18} className="text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold" style={{ color: "#00296B" }}>AI Chat Assistant</h1>
            <p className="text-[10px]" style={{ color: "#64748B" }}>Powered by Google Gemini • Context-aware</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-green-400" />
          <span className="text-xs" style={{ color: "#64748B" }}>Connected</span>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        <AnimatePresence>
          {messages.map((msg, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`max-w-2xl p-4 rounded-2xl ${msg.role === "user" ? "ml-auto" : "mr-auto"}`}
              style={{
                backgroundColor: msg.role === "user" ? "#003F88" : "#fff",
                color: msg.role === "user" ? "#fff" : "#0F172A",
                boxShadow: msg.role === "assistant" ? "0 2px 8px rgba(0,41,107,0.05)" : "none",
                border: msg.role === "assistant" ? "1px solid #E2E8F0" : "none",
              }}
            >
              <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.text}</p>
              <p className="text-[10px] mt-2 opacity-50" style={{ textAlign: msg.role === "user" ? "right" : "left" }}>
                {msg.time}
              </p>
            </motion.div>
          ))}
        </AnimatePresence>

        {isLoading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex items-center gap-2 ml-2">
            <div className="flex gap-1">
              {[0, 1, 2].map((j) => (
                <span
                  key={j}
                  className="w-2 h-2 rounded-full animate-bounce"
                  style={{ backgroundColor: "#FDC500", animationDelay: `${j * 0.15}s` }}
                />
              ))}
            </div>
            <span className="text-xs" style={{ color: "#64748B" }}>Gemini is thinking...</span>
          </motion.div>
        )}

        <div ref={bottomRef} />
      </div>

      <div className="p-6 bg-white border-t">
        <form onSubmit={(e) => { e.preventDefault(); handleSend(); }} className="max-w-4xl mx-auto flex gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your data..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 rounded-xl text-sm border focus:ring-2 outline-none transition-all disabled:opacity-50"
            style={{ borderColor: "#E2E8F0" }}
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="p-3 rounded-xl transition-all disabled:opacity-50"
            style={{ backgroundColor: "#00296B" }}
          >
            <Send size={20} className="text-white" />
          </button>
        </form>
      </div>
    </div>
  );
}
