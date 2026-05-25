/**
 * JARVIS API client — wraps Axios with base URL and typed helper methods.
 * Phase 1: Mocked responses where backend isn't yet running.
 */

import axios from "axios";
import type {
  SessionStartResponse, BriefingTodayResponse,
  DailyCheckinResponse, BriefingItem,
} from "../types";

const BASE = "/api/v1";

export const api = axios.create({
  baseURL: BASE,
  headers: { "Content-Type": "application/json" },
});

// ── Fixed seed UUIDs (match seed.py) ─────────────────────────────────────────
export const DUSTIN_ID = "00000000-0000-0000-0000-000000000010";
export const ABI_ID    = "00000000-0000-0000-0000-000000000011";

// ── Auth ──────────────────────────────────────────────────────────────────────

export async function startSession(userId: string): Promise<SessionStartResponse> {
  const { data } = await api.post("/auth/session/start", {
    user_id: userId,
    session_type: "browser",
  });
  return data;
}

// ── Briefing ──────────────────────────────────────────────────────────────────

export async function getTodayBriefing(userId: string): Promise<BriefingTodayResponse> {
  const { data } = await api.get(`/briefings/today/${userId}`);
  return data;
}

export async function generateBriefing(userId: string, forceRefresh = false): Promise<BriefingTodayResponse> {
  const today = new Date().toISOString().slice(0, 10);
  const { data } = await api.post("/briefings/generate", {
    user_id: userId,
    briefing_date: today,
    force_refresh: forceRefresh,
  });
  return data;
}

// ── Check-in ──────────────────────────────────────────────────────────────────

export async function getDailyCheckin(userId: string): Promise<DailyCheckinResponse> {
  const today = new Date().toISOString().slice(0, 10);
  const { data } = await api.post("/checkins/daily", {
    user_id: userId,
    date: today,
  });
  return data;
}

// ── Tasks ─────────────────────────────────────────────────────────────────────

export async function getTasks(userId: string, status?: string) {
  const params: Record<string, string> = { owner_user_id: userId };
  if (status) params.status = status;
  const { data } = await api.get("/tasks", { params });
  return data;
}

export async function updateTask(taskId: string, updates: Record<string, unknown>) {
  const { data } = await api.patch(`/tasks/${taskId}`, updates);
  return data;
}

// ── Leads ─────────────────────────────────────────────────────────────────────

export async function getLeads(userId: string, businessId?: string) {
  const params: Record<string, string> = { owner_user_id: userId };
  if (businessId) params.business_id = businessId;
  const { data } = await api.get("/leads", { params });
  return data;
}
