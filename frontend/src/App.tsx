import { useState, useEffect, useCallback } from "react";
import { startSession, getTodayBriefing, generateBriefing, getDailyCheckin, DUSTIN_ID, ABI_ID } from "./api/client";
import { useJarvisWebSocket } from "./hooks/useWebSocket";
import type {
  SessionStartResponse, BriefingTodayResponse,
  DailyCheckinResponse, VoiceState,
} from "./types";

// ── Sub-components ────────────────────────────────────────────────────────────
import { SessionHeader } from "./components/SessionHeader";
import { BriefingPane } from "./components/BriefingPane";
import { FinanceCard } from "./components/FinanceCard";
import { BusinessLeadsPane } from "./components/BusinessLeadsPane";
import { HealthConsistencyPane } from "./components/HealthConsistencyPane";
import { TaskListPane } from "./components/TaskListPane";
import { StreamingEventArea } from "./components/StreamingEventArea";

import styles from "./App.module.css";

type View = "dustin" | "abi";

export default function App() {
  const [view, setView] = useState<View>("dustin");
  const activeUserId = view === "dustin" ? DUSTIN_ID : ABI_ID;

  const [session, setSession] = useState<SessionStartResponse | null>(null);
  const [briefing, setBriefing] = useState<BriefingTodayResponse | null>(null);
  const [checkin, setCheckin] = useState<DailyCheckinResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const { connected, voiceState, lastText, on } = useJarvisWebSocket(session?.session_id ?? null);

  const loadData = useCallback(async (userId: string) => {
    setLoading(true);
    setError(null);
    try {
      const [sess, brief, ci] = await Promise.all([
        startSession(userId),
        getTodayBriefing(userId).catch(() => null),
        getDailyCheckin(userId).catch(() => null),
      ]);
      setSession(sess);
      setBriefing(brief);
      setCheckin(ci);
    } catch (e: unknown) {
      setError((e as Error).message ?? "Failed to connect to JARVIS backend.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData(activeUserId);
  }, [activeUserId, loadData]);

  const handleGenerateBriefing = async () => {
    if (!session) return;
    const result = await generateBriefing(session.user.id, true);
    setBriefing(result as unknown as BriefingTodayResponse);
  };

  if (loading) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh", flexDirection: "column", gap: 16 }}>
        <div style={{ width: 32, height: 32, border: "2px solid var(--accent-blue)", borderTopColor: "transparent", borderRadius: "50%", animation: "spin 0.8s linear infinite" }} />
        <p style={{ color: "var(--text-secondary)", fontFamily: "var(--font-mono)" }}>JARVIS initializing…</p>
        <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh", flexDirection: "column", gap: 12, padding: 24 }}>
        <p style={{ color: "var(--accent-red)", fontFamily: "var(--font-mono)", fontSize: 12 }}>⚠ Backend offline</p>
        <p style={{ color: "var(--text-secondary)", maxWidth: 400, textAlign: "center" }}>{error}</p>
        <p style={{ color: "var(--text-muted)", fontSize: 12 }}>Ensure FastAPI is running: <code style={{ color: "var(--accent-cyan)" }}>uvicorn app.main:app --reload</code></p>
      </div>
    );
  }

  return (
    <div className={styles.layout}>
      <SessionHeader
        session={session}
        view={view}
        onSwitchView={setView}
        connected={connected}
        voiceState={voiceState}
      />
      <main className={styles.grid}>
        {/* Left column */}
        <div className={styles.leftCol}>
          <BriefingPane briefing={briefing} onGenerate={handleGenerateBriefing} />
          <StreamingEventArea lastText={lastText} voiceState={voiceState} sessionId={session?.session_id} />
        </div>
        {/* Center column */}
        <div className={styles.centerCol}>
          <FinanceCard finance={checkin?.finance ?? null} />
          <BusinessLeadsPane leadFollowups={checkin?.lead_followups ?? []} focus={checkin?.recommended_focus?.business ?? ""} />
        </div>
        {/* Right column */}
        <div className={styles.rightCol}>
          <HealthConsistencyPane health={checkin?.health ?? null} consistency={checkin?.consistency_status ?? null} focus={checkin?.recommended_focus?.health ?? ""} />
          <TaskListPane tasks={checkin?.tasks ?? []} userId={activeUserId} />
        </div>
      </main>
    </div>
  );
}
