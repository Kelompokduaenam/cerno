export class ApiError extends Error {
  constructor(public status: number, message: string, public title = "") { super(message); }
}
const base = (import.meta.env.VITE_API_BASE || "/api/v1").replace(/\/$/, "");
export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Accept", "application/json");
  if (options.body && !(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  let response: Response;
  try { response = await fetch(base + path, { ...options, credentials: "same-origin", cache: "no-store", headers }); }
  catch (error) { if (options.signal?.aborted || error instanceof DOMException && error.name === "AbortError") throw error; throw new ApiError(0, "Layanan belum dapat dihubungi. Coba lagi."); }
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, response.status === 429 ? "Terlalu banyak percobaan. Coba lagi nanti." : typeof data?.detail === "string" ? data.detail : response.status >= 500 ? "Layanan mengalami gangguan. Coba lagi nanti." : "Permintaan gagal. Coba lagi.", typeof data?.title === "string" ? data.title : "");
  if (data === null) throw new ApiError(response.status, "Respons API tidak valid. Periksa konfigurasi proxy dan layanan backend.");
  return data as T;
}
