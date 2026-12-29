
import { useCallback, useEffect, useRef, useState } from "react";

// Use the deployed WebSocket URL in production and localhost during development.
const WS_URL =
  import.meta.env.VITE_WS_BASE_URL
    ? `${import.meta.env.VITE_WS_BASE_URL.replace(/\/$/, "")}/ws/crypto/prices/`
    : "ws://127.0.0.1:8000/ws/crypto/prices/";

const INITIAL_RETRY_MS = 1000;
const MAX_RETRY_MS = 15000;

export interface CryptoPrice {
  current_price?: number;
  price?: number;
  [key: string]: unknown;
}

interface CryptoMessage {
  type: string;
  status?: string;
  action?: string;
  data?: Record<string, CryptoPrice>;
  subscribed_coins?: string[];
  message?: string;
  timestamp?: number;
}

const DEFAULT_COINS = [
  "bitcoin",
  "ethereum",
  "binancecoin",
  "solana",
  "ripple",
];

export function useCryptoWebSocket() {
  const socketRef = useRef<WebSocket | null>(null);
  const retryTimerRef = useRef<number | null>(null);
  const retryCountRef = useRef(0);
  const manuallyClosedRef = useRef(false);
  const subscribedRef = useRef<string[]>(DEFAULT_COINS);

  const [prices, setPrices] = useState<Record<string, CryptoPrice>>({});
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<number | null>(null);

  const connect = useCallback(() => {
    if (manuallyClosedRef.current) return;

    const socket = new WebSocket(WS_URL);
    socketRef.current = socket;

    socket.onopen = () => {
      retryCountRef.current = 0;
      setConnected(true);
      setError(null);

      socket.send(
        JSON.stringify({
          action: "subscribe",
          coins: subscribedRef.current,
        })
      );
    };

    socket.onmessage = (event: MessageEvent<string>) => {
      try {
        const message: CryptoMessage = JSON.parse(event.data);

        if (message.type === "crypto_prices" && message.data) {
          setPrices(message.data);
          setLastUpdated(message.timestamp ?? Date.now() / 1000);
        }

        if (
          message.type === "price_error" ||
          message.type === "error"
        ) {
          setError(message.message ?? "Unable to receive crypto updates.");
        }

        if (message.type === "connection") {
          setError(null);
        }
      } catch {
        setError("Received an invalid WebSocket message.");
      }
    };

    socket.onerror = () => {
      setError("WebSocket connection error. Retrying...");
    };

    socket.onclose = () => {
      setConnected(false);

      if (manuallyClosedRef.current) return;

      const delay = Math.min(
        INITIAL_RETRY_MS * 2 ** retryCountRef.current,
        MAX_RETRY_MS
      );

      retryCountRef.current += 1;

      retryTimerRef.current = window.setTimeout(() => {
        connect();
      }, delay);
    };
  }, []);

  useEffect(() => {
    manuallyClosedRef.current = false;
    connect();

    return () => {
      manuallyClosedRef.current = true;

      if (retryTimerRef.current !== null) {
        window.clearTimeout(retryTimerRef.current);
      }

      const socket = socketRef.current;
      socketRef.current = null;

      if (socket) {
        socket.onclose = null;
        socket.close();
      }
    };
  }, [connect]);

  const sendAction = useCallback(
    (action: "subscribe" | "unsubscribe" | "ping", coins?: string[]) => {
      const socket = socketRef.current;

      if (!socket || socket.readyState !== WebSocket.OPEN) {
        setError("WebSocket is reconnecting. Please try again shortly.");
        return;
      }

      if (action === "subscribe" && coins) {
        subscribedRef.current = [...new Set(coins)];
      }

      if (action === "unsubscribe" && coins) {
        subscribedRef.current = subscribedRef.current.filter(
          (coin) => !coins.includes(coin)
        );
      }

      socket.send(JSON.stringify({ action, ...(coins ? { coins } : {}) }));
    },
    []
  );

  const subscribe = useCallback(
    (coins: string[]) => sendAction("subscribe", coins),
    [sendAction]
  );

  const unsubscribe = useCallback(
    (coins: string[]) => sendAction("unsubscribe", coins),
    [sendAction]
  );

  const ping = useCallback(() => sendAction("ping"), [sendAction]);

  return {
    prices,
    connected,
    error,
    lastUpdated,
    subscribe,
    unsubscribe,
    ping,
  };
}
