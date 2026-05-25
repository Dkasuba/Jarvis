/**
 * JARVIS WebSocket hook — connects to /ws/session/{sessionId}
 * and dispatches typed events to registered handlers.
 */

import { useEffect, useRef, useCallback, useState } from "react";
import type { WsEvent, WsEventType, VoiceState } from "../types";

type EventHandler = (event: WsEvent) => void;

export function useJarvisWebSocket(sessionId: string | null) {
  const ws = useRef<WebSocket | null>(null);
  const handlers = useRef<Map<WsEventType, EventHandler[]>>(new Map());
  const [connected, setConnected] = useState(false);
  const [voiceState, setVoiceState] = useState<VoiceState>("idle");
  const [lastText, setLastText] = useState<string>("");

  const on = useCallback((eventType: WsEventType, handler: EventHandler) => {
    if (!handlers.current.has(eventType)) handlers.current.set(eventType, []);
    handlers.current.get(eventType)!.push(handler);
    return () => {
      const list = handlers.current.get(eventType) ?? [];
      handlers.current.set(eventType, list.filter((h) => h !== handler));
    };
  }, []);

  const send = useCallback((payload: unknown) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(payload));
    }
  }, []);

  useEffect(() => {
    if (!sessionId) return;
    const url = `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws/session/${sessionId}`;
    const socket = new WebSocket(url);
    ws.current = socket;

    socket.onopen = () => {
      setConnected(true);
      // Keep-alive ping every 25s
      const ping = setInterval(() => {
        if (socket.readyState === WebSocket.OPEN) {
          socket.send(JSON.stringify({ event_type: "ping" }));
        }
      }, 25000);
      socket.onclose = () => {
        setConnected(false);
        clearInterval(ping);
      };
    };

    socket.onmessage = (evt) => {
      try {
        const event: WsEvent = JSON.parse(evt.data);
        // Built-in handling
        if (event.event_type === "voice.state_changed") {
          setVoiceState((event.payload as { state: VoiceState }).state ?? "idle");
        }
        if (event.event_type === "assistant.final_text") {
          setLastText((event.payload as { text: string }).text ?? "");
        }
        // Dispatch to registered handlers
        const list = handlers.current.get(event.event_type as WsEventType) ?? [];
        list.forEach((h) => h(event));
      } catch {
        /* ignore malformed frames */
      }
    };

    socket.onerror = () => setConnected(false);

    return () => {
      socket.close();
    };
  }, [sessionId]);

  return { connected, voiceState, lastText, on, send };
}
