import { useEffect, useState } from "react";

type ApiStatus = "checking" | "ok" | "unavailable";

async function fetchApiStatus(): Promise<ApiStatus> {
  try {
    const response = await fetch("/api/health");
    if (!response.ok) return "unavailable";
    const body = (await response.json()) as { status?: string };
    return body.status === "ok" ? "ok" : "unavailable";
  } catch {
    return "unavailable";
  }
}

export function App() {
  const [apiStatus, setApiStatus] = useState<ApiStatus>("checking");

  useEffect(() => {
    void fetchApiStatus().then(setApiStatus);
  }, []);

  return (
    <main>
      <h1>GT Rowing Network</h1>
      <p>API: {apiStatus}</p>
    </main>
  );
}
