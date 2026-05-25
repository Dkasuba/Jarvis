import type { FinanceCheckinSummary } from "../types";
import styles from "./Card.module.css";

interface Props { finance: FinanceCheckinSummary | null; }

function fmt(val: number | null | undefined, prefix = "$") {
  if (val == null) return "—";
  return `${prefix}${Math.abs(val).toLocaleString("en-US", { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
}

export function FinanceCard({ finance }: Props) {
  const nw = finance?.net_worth ?? null;
  const isNeg = nw !== null && nw < 0;

  return (
    <div className={styles.card} style={{ flexShrink: 0 }}>
      <div className={styles.cardHeader}>
        <span className={styles.cardTitle}>
          <span className={styles.cardIcon} style={{ color: "var(--accent-green)" }}>◉</span>
          Finance Snapshot
        </span>
      </div>

      <div className={styles.metricsGrid}>
        <div className={styles.metric}>
          <span className={styles.metricLabel}>Net Worth</span>
          <span className={styles.metricValue} style={{ color: isNeg ? "var(--accent-red)" : "var(--accent-green)" }}>
            {isNeg ? "-" : ""}{fmt(nw)}
          </span>
        </div>
        <div className={styles.metric}>
          <span className={styles.metricLabel}>Total Debt</span>
          <span className={styles.metricValue} style={{ color: "var(--accent-red)" }}>
            {fmt(finance?.total_debt)}
          </span>
        </div>
        <div className={styles.metric}>
          <span className={styles.metricLabel}>Total Assets</span>
          <span className={styles.metricValue} style={{ color: "var(--accent-cyan)" }}>
            {fmt(finance?.total_assets)}
          </span>
        </div>
        <div className={styles.metric}>
          <span className={styles.metricLabel}>Cash On Hand</span>
          <span className={styles.metricValue}>
            {fmt(finance?.cash_on_hand)}
          </span>
        </div>
      </div>

      {finance?.debt_payoff_progress && (
        <div className={styles.infoRow}>
          <span style={{ color: "var(--text-muted)", fontSize: 11 }}>Debt:</span>
          <span style={{ color: "var(--text-secondary)", fontSize: 11 }}>{finance.debt_payoff_progress}</span>
        </div>
      )}

      {nw !== null && (
        <div className={styles.progressBar}>
          <div className={styles.progressLabel}>
            <span style={{ color: "var(--text-muted)", fontSize: 10 }}>Goal: $100,000 net worth</span>
            <span style={{ color: "var(--text-muted)", fontSize: 10 }}>
              {(((nw + 2500) / 102500) * 100).toFixed(1)}%
            </span>
          </div>
          <div className={styles.progressTrack}>
            <div
              className={styles.progressFill}
              style={{
                width: `${Math.max(0, Math.min(100, ((nw + 2500) / 102500) * 100))}%`,
                background: "var(--accent-green)",
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
