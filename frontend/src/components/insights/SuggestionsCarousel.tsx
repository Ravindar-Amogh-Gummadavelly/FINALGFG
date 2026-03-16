"use client";

import React from "react";
import { motion } from "framer-motion";

interface Props {
  suggestions: string[];
  onSelect: (s: string) => void;
}

export default function SuggestionsCarousel({ suggestions, onSelect }: Props) {
  if (!suggestions || suggestions.length === 0) return null;

  return (
    <div className="flex flex-wrap gap-2 mt-4 suggestions-carousel">
      {suggestions.map((s, i) => (
        <motion.button
          key={i}
          initial={{ opacity: 0, y: 5 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.08 }}
          onClick={() => onSelect(s)}
          className="px-3.5 py-2 rounded-full text-xs font-medium transition-all cursor-pointer"
          style={{
            backgroundColor: "#EFF6FF",
            color: "#00509D",
            border: "1px solid #DBEAFE",
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.backgroundColor = "#00509D";
            e.currentTarget.style.color = "#FDC500";
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.backgroundColor = "#EFF6FF";
            e.currentTarget.style.color = "#00509D";
          }}
        >
          → {s}
        </motion.button>
      ))}
    </div>
  );
}
