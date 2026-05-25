import { useState } from "react";
import type { BriefingTodayResponse, BriefingCategory } from "../types";
import styles from "./Card.module.css";

interface Props {
  briefing: BriefingTodayResponse | null;
  onGenerate: () => Promise<void>;
}

const categoryColor: Record<BriefingCategory | string, string> = {
  finance: "var(--accent-green)",
  macro: "var(--accent-blue)",
  ai: "var(--accent-violet)",
  solar: "var(--accent-amber)",
  real_estate: "var(--accent-cyan)",
  health: "var(--accent-green)",
  ecommerce: "var(--accent-amber)",
  business: "var(--accent-blue)",
};

export function BriefingPane({ briefing, onGenerate }: Props) {
  const [generating, setGenerating] = useState(false);
  const [expanded, setExpanded] = useState<string | null>(null);

  const handleGenerate = async () => {
    setGenerating(true);
    try { await onGenerate(); } finally { setGenerating(false); }
  };

  return (
    <div className={styles.card} style={{ flex: 2, overflow: "hidden", display: "flex", flexDirection: "column" }}>
      <div className={styles.cardHeader}>
        <span className={styles.cardTitle}>
          <span className={styles.cardIcon} style={{ color: "var(--accent-cyan)" }}>◈</span>
          Morning Intelligence Brief
        </span>
        <button
          className={styles.actionBtn}
          onClick={handleGenerate}
          disabled={generating}
        >
          {generating ? "Generating…" : briefing?.status === "completed" ? "↺ Refresh" : "Generate"}
        </button>
      </div>

      {briefing?.summary_text && (
        <div className={styles.summaryBox}>
          <p style={{ color: "var(--text-secondary)", fontSize: 13, lineHeight: 1.6, fontStyle: "italic" }}>
            "{briefing.summary_text}"
          </p>
        </div>
      )}

      <div className={styles.scrollArea}>
        {!briefing || briefing.items.length === 0 ? (
          <div className={styles.empty}>
            <span style={{ color: "var(--text-muted)", fontSize: 13 }}>
              No briefing yet — click Generate to run your morning intelligence brief.
            </span>
          </div>
        ) : (
          briefing.items.map((item) => (
            <div
              key={item.id}
              className={styles.briefingItem}
              onClick={() => setExpanded(expanded === item.id ? null : item.id)}
            >
              <div className={styles.briefingItemHeader}>
                <span
                  className={styles.categoryTag}
                  style={{ borderColor: categoryColor[item.category] ?? "var(--border)", color: categoryColor[item.category] }}
                >
                  {item.category.toUpperCase()}
                </span>
                <span className={styles.urgency} style={{
                  color: item.urgency_score >= 8 ? "var(--accent-red)" : item.urgency_score >= 6 ? "var(--accent-amber)" : "var(--text-muted)"
                }}>
                  {item.urgency_score.toFixed(0)}/10
                </span>
              </div>
              <p className={styles.briefingTitle}>{item.title}</p>
              {expanded === item.id && (
                <div className={styles.briefingExpanded}>
                  <p className={styles.whyItMatters}>{item.why_it_matters}</p>
                  {item.action_signal && (
                    <div className={styles.actionSignal}>
                      <span style={{ color: "var(--accent-green)", fontWeight: 600, fontSize: 11 }}>▶ ACTION: </span>
                      <span style={{ color: "var(--text-primary)", fontSize: 12 }}>{item.action_signal}</span>
                    </div>
                  )}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
