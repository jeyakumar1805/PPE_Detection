import { useEffect, useRef, useState } from "react";

/**
 * Connects to the backend's /ws/live endpoint and keeps the latest frames
 * in state. Auto-reconnects with backoff on disconnect.
 *
 * NOTE: the backend /ws/live endpoint doesn't enforce JWT auth yet (it's a
 * broadcast-only channel in mock mode). Wiring token-based WS auth is a
 * planned follow-up once real camera streams are involved.
 */
export function useWebSocket(maxFrames = 20) {
  const [frames, setFrames] = useState([]);
  const [status, setStatus] = useState("connecting"); // connecting | open | closed
  const wsRef = useRef(null);
  const reconnectDelayRef = useRef(1000);

  useEffect(() => {
    let cancelled = false;

    function connect() {
      const apiUrl = import.meta.env.VITE_API_URL;
      const backendOrigin = apiUrl ? new URL(apiUrl).origin : `${window.location.protocol}//${window.location.host}`;
      const wsProtocol = backendOrigin.startsWith("https:") ? "wss:" : "ws:";
      const ws = new WebSocket(`${wsProtocol}//${backendOrigin.replace(/^https?:\/\//, "")}/ws/live`);
      wsRef.current = ws;

      ws.onopen = () => {
        if (cancelled) return;
        setStatus("open");
        reconnectDelayRef.current = 1000;
      };

      ws.onmessage = (event) => {
        if (cancelled) return;
        try {
          const frame = JSON.parse(event.data);
          setFrames((prev) => [frame, ...prev].slice(0, maxFrames));
        } catch {
          // ignore malformed frames
        }
      };

      ws.onclose = () => {
        if (cancelled) return;
        setStatus("closed");
        setTimeout(connect, reconnectDelayRef.current);
        reconnectDelayRef.current = Math.min(reconnectDelayRef.current * 2, 15000);
      };

      ws.onerror = () => ws.close();
    }

    connect();

    return () => {
      cancelled = true;
      wsRef.current?.close();
    };
  }, [maxFrames]);

  return { frames, status };
}
