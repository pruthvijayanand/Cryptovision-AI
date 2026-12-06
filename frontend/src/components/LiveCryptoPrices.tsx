
import { useCryptoWebSocket } from "../hooks/useCryptoWebSocket";

const COINS = [
  { id: "bitcoin", name: "Bitcoin", symbol: "BTC" },
  { id: "ethereum", name: "Ethereum", symbol: "ETH" },
  { id: "binancecoin", name: "BNB", symbol: "BNB" },
  { id: "solana", name: "Solana", symbol: "SOL" },
  { id: "ripple", name: "XRP", symbol: "XRP" },
];

export default function LiveCryptoPrices() {
  const {
    prices,
    connected,
    error,
    lastUpdated,
    subscribe,
  } = useCryptoWebSocket();

  const formatPrice = (value: unknown) => {
    const number = Number(value);

    if (!Number.isFinite(number)) return "—";

    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: number < 1 ? 6 : 2,
    }).format(number);
  };

  return (
    <section className="space-y-4 rounded-xl border p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-semibold">
            Live Cryptocurrency Prices
          </h2>
          <p className="text-sm text-gray-500">
            Updates arrive through WebSocket.
          </p>
        </div>

        <span
          className={`rounded-full px-3 py-1 text-sm ${
            connected
              ? "bg-green-100 text-green-800"
              : "bg-red-100 text-red-800"
          }`}
        >
          {connected ? "Connected" : "Disconnected"}
        </span>
      </div>

      <button
        type="button"
        onClick={() => subscribe(COINS.map((coin) => coin.id))}
        disabled={!connected}
        className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
      >
        Subscribe to selected coins
      </button>

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b text-gray-500">
              <th className="py-3 pr-4">Coin</th>
              <th className="py-3 pr-4">Symbol</th>
              <th className="py-3 text-right">Price (USD)</th>
            </tr>
          </thead>

          <tbody>
            {COINS.map((coin) => {
              const price = prices[coin.id];
              const value =
                price?.current_price ?? price?.price;

              return (
                <tr key={coin.id} className="border-b">
                  <td className="py-3 pr-4 font-medium">
                    {coin.name}
                  </td>
                  <td className="py-3 pr-4">{coin.symbol}</td>
                  <td className="py-3 text-right tabular-nums">
                    {formatPrice(value)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <p className="text-xs text-gray-500">
        Last update:{" "}
        {lastUpdated
          ? new Date(lastUpdated * 1000).toLocaleTimeString()
          : "Waiting for prices..."}
      </p>
    </section>
  );
}
