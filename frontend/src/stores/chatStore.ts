/* ========== Chat Zustand Store ========== */
import { create } from "zustand";
import type { ChatMessage } from "@/types";

interface ChatState {
  messages: ChatMessage[];
  conversationId: string;
  isProcessing: boolean;

  addMessage: (msg: ChatMessage) => void;
  setProcessing: (p: boolean) => void;
  clearMessages: () => void;
  setConversationId: (id: string) => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  conversationId: `conv_${Date.now()}`,
  isProcessing: false,

  addMessage: (msg) =>
    set((s) => ({ messages: [...s.messages, msg] })),
  setProcessing: (isProcessing) => set({ isProcessing }),
  clearMessages: () =>
    set({ messages: [], conversationId: `conv_${Date.now()}` }),
  setConversationId: (id) => set({ conversationId: id }),
}));
