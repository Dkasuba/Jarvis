import type { HealthCheckinSummary, ConsistencyStatus } from "../types";
import styles from "./Card.module.css";

interface Props {
  health: HealthCheckinSummary | null;
  consistency: ConsistencyStatus | null;
  focus: string;
}

function fmtLbs(val: number | null | undefined) {
  if (val == null) return "—";
  return `${val.toFixed(1)} lbs`;
}

export function HealthConsistencyPane({ health, consistency, focus }: Props) {
  const streaks = health?.active_habit_streaks ?? {};
  const streakEntries = Object.entries(streaks).slice(0, 5);
  const progressPct = health?.target_weight_lbs && health?.current_weight_lbs
    ? Math.max(0, Math.min(100, ((230 - health.current_weight_lbs) / 30) * 100))
    : 0;

  return (
    <div className={styles.card} style={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column" }}>
      <div className={styles.cardHeader}>
        <span className={styles.cardTitle}>
          <span className={styles.cardIcon} style={{ color: "var(--accent-violet)" }}>◍</span>
          Health & Consistency
        </span>
        {consistency && (
          <span className={styles.badge} style={{
            color: (consistency.overall_score ?? 0) >= 7 ? "var(--accent-green)" : "var(--accent-amber)"
          }}>
            {consistency.overall_score?.toFixed(1)}/10
          </span>
        )}
      </div>

      {focus && (
        <div className={styles.focusBox} style={{ borderColor: "var(--accent-violet)" }}>
          <span style={{ color: "var(--accent-violet)", fontSize: 10, fontWeight: 600, letterSpacing: 1 }}>HEALTH FOCUS</span>
          <p style={{ color: "var(--text-secondary)", fontSize: 12, marginTop: 4, lineHeight: 1.5 }}>{focus}</p>
        </div>
      )}

      <div className={styles.scrollArea}>
        {/* Weight progress */}
        <div className={styles.section}>
          <div className={styles.metricsGrid} style={{ gridTemplateColumns: "1fr 1fr" }}>
            <div className={styles.metric}>
              <span className={styles.metricLabel}>Current Weight</span>
              <span className={styles.metricValue} style={{ fontSize: 18 }}>{fmtLbs(health?.current_weight_lbs)}</span>
            </div>
            <div className={styles.metric}>
              <span className={styles.metricLabel}>Goal</span>
              <span className={styles.metricValue} style={{ fontSize: 18, color: "var(--accent-green)" }}>{fmtLbs(health?.target_weight_lbs)}</span>
            </div>
          </div>
          {health?.target_weight_lbs && (
            <div className={styles.progressBar}>
              <div className={styles.progressLabel}>
                <span style={{ color: "var(--text-muted)", fontSize: 10 }}>Weight loss progress (30 lb goal)</span>
                <span style={{ color: "var(--text-muted)", fontSize: 10 }}>{progressPct.toFixed(0)}%</span>
              </div>
              <div className={styles.progressTrack}>
                <div className={styles.progressFill} style={{ width: `${progressPct}%`, background: "var(--accent-violet)" }} />
              </div>
            </div>
          )}
        </div>

        {/* Today's logs */}
        <div className={styles.section}>
          <p className={styles.sectionLabel}>Today</p>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            {[
              { label: "Workout", val: health?.workout_logged_today ? "✓" : "—", ok: health?.workout_logged_today },
              { label: "Protein", val: health?.protein_logged_today ? `${health.protein_logged_today}g` : "—", ok: (health?.protein_logged_today ?? 0) >= 180 },
              { label: "Calories", val: health?.calories_logged_today ? `${health.calories_logged_today}` : "—", ok: null },
              { label: "Sleep", val: health?.sleep_last_night ? `${health.sleep_last_night}h` : "—", ok: (health?.sleep_last_night ?? 0) >= 7 },
            ].map((m) => (
              <div key={m.label} style={{
                background: "var(--bg-base)", border: "1px solid var(--border)", borderRadius: 6,
                padding: "6px 10px", minWidth: 70, textAlign: "center"
              }}>
                <div style={{ fontSize: 10, color: "var(--text-muted)", marginBottom: 2 }}>{m.label}</div>
                <div style={{ fontSize: 13, fontWeight: 600, color: m.ok === true ? "var(--accent-green)" : m.ok === false ? "var(--accent-red)" : "var(--text-primary)" }}>
                  {m.val}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Habit streaks */}
        {streakEntries.length > 0 && (
          <div className={styles.section}>
            <p className={styles.sectionLabel}>Habit Streaks</p>
            {streakEntries.map(([title, streak]) => (
              <div key={title} className={styles.habitRow}>
                <span style={{ fontSize: 12, color: "var(--text-secondary)", flex: 1 }}>{title}</span>
                <span style={{ fontSize: 12, fontFamily: "var(--font-mono)", color: streak >= 5 ? "var(--accent-green)" : "var(--text-muted)" }}>
                  {streak}d
                </span>
              </div>
            ))}
          </div>
        )}

        {/* Minimum viable actions */}
        {(consistency?.minimum_viable_actions?.length ?? 0) > 0 && (
          <div className={styles.section}>
            <p className={styles.sectionLabel}>Minimum Viable Actions</p>
            {consistency!.minimum_viable_actions.map((action, i) => (
              <div key={i} style={{ display: "flex", gap: 8, marginBottom: 4, alignItems: "flex-start" }}>
                <span style={{ color: "var(--accent-green)", fontSize: 10, marginTop: 2 }}>▸</span>
                <span style={{ fontSize: 11, color: "var(--text-secondary)" }}>{action}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
