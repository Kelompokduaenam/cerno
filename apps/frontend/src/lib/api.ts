export class ApiError extends Error {
  constructor(public status: number, message: string, public title = "") { super(message); }
}
const base = (import.meta.env.VITE_API_BASE || "/api/v1").replace(/\/$/, "");
export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  let response: Response;
  try { response = await fetch(base + path, { ...options, credentials: "same-origin", cache: "no-store", headers: { ...(options.body ? { "Content-Type": "application/json" } : {}), ...options.headers } }); }
  catch (error) { if (error instanceof DOMException && error.name === "AbortError") throw error; throw new ApiError(0, "Layanan belum dapat dihubungi. Coba lagi."); }
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, response.status === 429 ? "Terlalu banyak percobaan. Coba lagi nanti." : data?.detail || "Permintaan gagal. Coba lagi.", data?.title || "");
  return data as T;
}
