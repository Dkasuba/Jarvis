// JARVIS v1 TypeScript types — mirrors backend Pydantic schemas

export type UserRole = "owner" | "partner" | "guest";
export type SessionType = "browser" | "voice";
export type LeadStage = "new" | "contacted" | "qualified" | "proposal" | "closed_won" | "closed_lost";
export type TaskPriority = "low" | "medium" | "high" | "critical";
export type TaskStatus = "open" | "in_progress" | "done" | "cancelled";
export type TaskDomain = "finance" | "business" | "health" | "research" | "real_estate" | "planning";
export type BriefingStatus = "pending" | "completed" | "failed";
export type BriefingCategory = "finance" | "macro" | "ai" | "solar" | "real_estate" | "health" | "ecommerce" | "business";

// WebSocket event types
export type WsEventType =
  | "assistant.partial_text"
  | "assistant.final_text"
  | "assistant.audio_ready"
  | "briefing.item"
  | "task.created"
  | "lead.updated"
  | "automation.pending_approval"
  | "automation.executed"
  | "screen.context_changed"
  | "voice.state_changed";

export interface WsEvent<T = unknown> {
  event_type: WsEventType;
  session_id: string;
  timestamp: string;
  payload: T;
}

export interface UserBrief {
  id: string;
  first_name: string;
  role: UserRole;
}

export interface SessionStartResponse {
  session_id: string;
  user: UserBrief;
  permissions: string[];
  active_context: "self" | "household";
}

export interface BriefingItem {
  id: string;
  category: BriefingCategory;
  title: string;
  why_it_matters: string;
  action_signal: string | null;
  urgency_score: number;
  source_url: string | null;
}

export interface BriefingTodayResponse {
  briefing_run_id: string | null;
  briefing_date: string;
  status: BriefingStatus | null;
  summary_text: string | null;
  items: BriefingItem[];
  generated_at: string | null;
}

export interface FinanceCheckinSummary {
  net_worth: number | null;
  total_debt: number | null;
  total_assets: number | null;
  cash_on_hand: number | null;
  debt_payoff_progress: string | null;
}

export interface HealthCheckinSummary {
  current_weight_lbs: number | null;
  target_weight_lbs: number | null;
  weight_delta: number | null;
  workout_logged_today: boolean;
  calories_logged_today: number | null;
  protein_logged_today: number | null;
  sleep_last_night: number | null;
  active_habit_streaks: Record<string, number>;
}

export interface ConsistencyStatus {
  overall_score: number | null;
  habits_completed_today: number;
  habits_total_active: number;
  minimum_viable_actions: string[];
}

export interface TaskBrief {
  id: string;
  title: string;
  priority: TaskPriority;
  status: TaskStatus;
  due_at: string | null;
}

export interface LeadFollowupBrief {
  id: string;
  lead_name: string | null;
  stage: LeadStage;
  next_action_at: string | null;
  product_interest: string | null;
}

export interface DailyCheckinResponse {
  finance: FinanceCheckinSummary;
  health: HealthCheckinSummary;
  tasks: TaskBrief[];
  lead_followups: LeadFollowupBrief[];
  consistency_status: ConsistencyStatus;
  recommended_focus: { business: string; health: string };
}

export type VoiceState = "idle" | "listening" | "processing" | "speaking";
