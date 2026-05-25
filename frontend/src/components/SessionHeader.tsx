import type { SessionStartResponse, VoiceState } from "../types";
import styles from "./SessionHeader.module.css";

interface Props {
  session: SessionStartResponse | null;
  view: "dustin" | "abi";
  onSwitchView: (v: "dustin" | "abi") => void;
  connected: boolean;
  voiceState: VoiceState;
}

const voiceLabel: Record<VoiceState, string> = {
  idle: "IDLE",
  listening: "LISTENING",
  processing: "PROCESSING",
  speaking: "SPEAKING",
};

const voiceColor: Record<VoiceState, string> = {
  idle: "var(--text-muted)",
  listening: "var(--accent-green)",
  processing: "var(--accent-amber)",
  speaking: "var(--accent-cyan)",
};

export function SessionHeader({ session, view, onSwitchView, connected, voiceState }: Props) {
  const now = new Date();
  const dateStr = now.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });
  const timeStr = now.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" });

  return (
    <header className={styles.header}>
      {/* Left: brand + date */}
      <div className={styles.brand}>
        <span className={styles.logo}>JARVIS</span>
        <span className={styles.subtitle}>Household OS</span>
        <span className={styles.date}>{dateStr} · {timeStr}</span>
      </div>

      {/* Center: user toggle */}
      <div className={styles.userToggle}>
        <button
          className={`${styles.userBtn} ${view === "dustin" ? styles.active : ""}`}
          onClick={() => onSwitchView("dustin")}
        >
          Dustin
        </button>
        <button
          className={`${styles.userBtn} ${view === "abi" ? styles.active : ""}`}
          onClick={() => onSwitchView("abi")}
        >
          Abi
        </button>
      </div>

      {/* Right: status indicators */}
      <div className={styles.status}>
        <div className={styles.statusChip} style={{ color: voiceColor[voiceState] }}>
          <span className={styles.dot} style={{ background: voiceColor[voiceState] }} />
          {voiceLabel[voiceState]}
        </div>
        <div className={styles.statusChip} style={{ color: connected ? "var(--accent-green)" : "var(--text-muted)" }}>
          <span className={styles.dot} style={{ background: connected ? "var(--accent-green)" : "var(--text-muted)" }} />
          {connected ? "LIVE" : "OFFLINE"}
        </div>
        {session && (
          <span className={styles.sessionId} title={session.session_id}>
            {session.user.role.toUpperCase()}
          </span>
        )}
      </div>
    </header>
  );
}
