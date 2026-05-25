import type { LeadFollowupBrief, LeadStage } from "../types";
import styles from "./Card.module.css";

interface Props {
  leadFollowups: LeadFollowupBrief[];
  focus: string;
}

const stageColor: Record<LeadStage | string, string> = {
  new: "var(--accent-blue)",
  contacted: "var(--accent-cyan)",
  qualified: "var(--accent-amber)",
  proposal: "var(--accent-violet)",
  closed_won: "var(--accent-green)",
  closed_lost: "var(--text-muted)",
};

function relativeDate(iso: string | null): string {
  if (!iso) return "—";
  const d = new Date(iso);
  const now = new Date();
  const diff = d.getTime() - now.getTime();
  const days = Math.round(diff / 86400000);
  if (days === 0) return "Today";
  if (days === -1) return "Yesterday (overdue)";
  if (days < 0) return `${Math.abs(days)}d overdue`;
  if (days === 1) return "Tomorrow";
  return `In ${days}d`;
}

export function BusinessLeadsPane({ leadFollowups, focus }: Props) {
  return (
    <div className={styles.card} style={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column" }}>
      <div className={styles.cardHeader}>
        <span className={styles.cardTitle}>
          <span className={styles.cardIcon} style={{ color: "var(--accent-amber)" }}>◆</span>
          Business Focus & Leads
        </span>
        <span className={styles.badge}>{leadFollowups.length} active</span>
      </div>

      {focus && (
        <div className={styles.focusBox}>
          <span style={{ color: "var(--accent-amber)", fontSize: 10, fontWeight: 600, letterSpacing: 1 }}>TODAY'S FOCUS</span>
          <p style={{ color: "var(--text-secondary)", fontSize: 12, marginTop: 4, lineHeight: 1.5 }}>{focus}</p>
        </div>
      )}

      <div className={styles.scrollArea}>
        {leadFollowups.length === 0 ? (
          <div className={styles.empty}>
            <span style={{ color: "var(--text-muted)", fontSize: 13 }}>No lead follow-ups due.</span>
          </div>
        ) : (
          leadFollowups.map((lead) => (
            <div key={lead.id} className={styles.listItem}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                <span style={{ fontWeight: 500, fontSize: 13 }}>{lead.lead_name ?? "Unknown Lead"}</span>
                <span
                  style={{
                    fontSize: 10, fontWeight: 600, padding: "2px 6px",
                    borderRadius: 3, background: "rgba(0,0,0,0.3)",
                    color: stageColor[lead.stage] ?? "var(--text-muted)",
                    border: `1px solid ${stageColor[lead.stage] ?? "var(--border)"}`,
                    whiteSpace: "nowrap"
                  }}
                >
                  {lead.stage.replace("_", " ").toUpperCase()}
                </span>
              </div>
              <div style={{ display: "flex", gap: 12, marginTop: 4, fontSize: 11 }}>
                <span style={{ color: "var(--text-muted)" }}>{lead.product_interest ?? "general"}</span>
                <span style={{
                  color: lead.next_action_at && new Date(lead.next_action_at) < new Date()
                    ? "var(--accent-red)" : "var(--text-secondary)"
                }}>
                  {relativeDate(lead.next_action_at)}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
