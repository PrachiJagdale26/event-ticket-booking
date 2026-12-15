import { ApiError, apiRequest, setUnauthorizedHandler, tokenStore } from "./client";

function mockFetch(status: number, body?: unknown) {
  const response = new Response(body === undefined ? null : JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
  return vi.spyOn(globalThis, "fetch").mockResolvedValue(response);
}

afterEach(() => {
  vi.restoreAllMocks();
  setUnauthorizedHandler(null);
});

describe("apiRequest", () => {
  it("sends JSON and the stored bearer token", async () => {
    tokenStore.set("abc123");
    const fetchSpy = mockFetch(200, { ok: true });

    const result = await apiRequest("/api/events/1/book", { method: "POST", body: { tickets: 2 } });

    expect(result).toEqual({ ok: true });
    const [url, init] = fetchSpy.mock.calls[0];
    expect(url).toBe("/api/events/1/book");
    expect(init?.method).toBe("POST");
    expect(init?.body).toBe(JSON.stringify({ tickets: 2 }));
    const headers = new Headers(init?.headers);
    expect(headers.get("Authorization")).toBe("Bearer abc123");
    expect(headers.get("Content-Type")).toBe("application/json");
  });

  it("omits the Authorization header when logged out", async () => {
    const fetchSpy = mockFetch(200, []);

    await apiRequest("/api/events");

    expect(new Headers(fetchSpy.mock.calls[0][1]?.headers).has("Authorization")).toBe(false);
  });

  it("throws an ApiError carrying the server's detail message", async () => {
    mockFetch(400, { detail: "Only 3 seats available" });

    await expect(apiRequest("/api/events/1/book")).rejects.toEqual(new ApiError(400, "Only 3 seats available"));
  });

  it("returns undefined for 204 No Content", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(null, { status: 204 }));

    await expect(apiRequest("/api/events/1", { method: "DELETE" })).resolves.toBeUndefined();
  });

  it("calls the unauthorized handler on 401 when a token was sent", async () => {
    tokenStore.set("expired");
    const onUnauthorized = vi.fn();
    setUnauthorizedHandler(onUnauthorized);
    mockFetch(401, { detail: "Invalid or expired token" });

    await expect(apiRequest("/api/auth/me")).rejects.toBeInstanceOf(ApiError);
    expect(onUnauthorized).toHaveBeenCalledOnce();
  });

  it("reports network failures as a readable error", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(apiRequest("/api/events")).rejects.toEqual(
      new ApiError(0, "Can't reach the server. Check your connection and try again."),
    );
  });
});
