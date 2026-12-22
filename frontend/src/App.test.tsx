import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { App } from "./App";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("App", () => {
  it("renders the site title and a healthy API status", async () => {
    const fetchMock = vi.fn().mockResolvedValue(Response.json({ status: "ok" }));
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    expect(screen.getByRole("heading", { name: "GT Rowing Network" })).toBeInTheDocument();
    expect(await screen.findByText("API: ok")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/health");
  });

  it("shows the API as unavailable when it returns an error", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 503 })));

    render(<App />);

    expect(await screen.findByText("API: unavailable")).toBeInTheDocument();
  });

  it("shows the API as unavailable when the response isn't JSON", async () => {
    // e.g. CloudFront serving index.html for a misrouted /api path
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("<!doctype html>")));

    render(<App />);

    expect(await screen.findByText("API: unavailable")).toBeInTheDocument();
  });
});
