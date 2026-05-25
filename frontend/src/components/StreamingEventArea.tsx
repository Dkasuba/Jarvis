import type { VoiceState } from "../types";
import styles from "./Card.module.css";

interface Props {
  lastText: string;
  voiceState: VoiceState;
  sessionId?: string;
}

const voiceAnimation: Record<VoiceState, string> = {
  idle: "",
  listening: "🎙 Listening…",
  processing: "⚙ Processing…",
  speaking: "🔊 Speaking…",
};

export function StreamingEventArea({ lastText, voiceState, sessionId }: Props) {
  return (
    <div className={styles.card} style={{ flexShrink: 0 }}>
      <div className={styles.cardHeader}>
        <span className={styles.cardTitle}>
          <span className={styles.cardIcon} style={{ color: "var(--accent-cyan)" }}>▶</span>
          JARVIS Stream
        </span>
        {sessionId && (
          <span style={{ fontFamily: "var(--font-mono)", fontSize: 9, color: "var(--text-muted)" }}>
            {sessionId.slice(0, 8)}…
          </span>
        )}
      </div>

      <div style={{ padding: "12px 16px", minHeight: 80 }}>
        {voiceState !== "idle" && (
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
            <span style={{ color: "var(--accent-cyan)", fontSize: 12, fontFamily: "var(--font-mono)" }}>
              {voiceAnimation[voiceState]}
            </span>
          </div>
        )}
        {lastText ? (
          <p style={{
            color: "var(--text-primary)", fontSize: 13, lineHeight: 1.6,
            fontStyle: "italic", borderLeft: "2px solid var(--accent-cyan)",
            paddingLeft: 10
          }}>
            "{lastText}"
          </p>
        ) : (
          <p style={{ color: "var(--text-muted)", fontSize: 12 }}>
            JARVIS is standing by. Wake phrase: <code style={{ color: "var(--accent-cyan)", fontSize: 11 }}>"Jarvis"</code>
          </p>
        )}
      </div>
    </div>
  );
}
