export const root =
  import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
export type Session = {
  learner_id: string;
  csrf_token: string;
  expires_at: string;
};
export type Profile = {
  field_of_study: string | null;
  education_level: string | null;
};
export type Preferences = {
  language: "english" | "hindi" | "hinglish" | null;
  interface_language: "english" | "hindi" | null;
  pacing: "slow" | "standard" | null;
  depth: "concise" | "detailed" | null;
  example_choice: "standard" | "more" | null;
  text_size: "standard" | "large" | "extra_large" | null;
  narration: boolean | null;
  reduced_motion: boolean | null;
  revision: number;
};
export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export async function request<T>(path: string, init?: RequestInit) {
  const r = await fetch(root + path, {
    credentials: "include",
    cache: "no-store",
    signal: AbortSignal.timeout(20000),
    ...init,
  });
  if (!r.ok) {
    const problem = await r.json().catch(() => null);
    throw new ApiError(r.status, problem?.detail || "Please try again.");
  }
  const data: T = r.status === 204 ? null : (await r.json()).data;
  return { data, etag: r.headers.get("ETag") };
}
export function message(error: unknown) {
  return error instanceof ApiError
    ? error.message
    : "Connection failed. Please try again.";
}
export const api = {
  session: () => request<Session>("/session"),
  start: (register: boolean) =>
    request<{ authorization_url: string }>("/auth/transactions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        purpose: "sign_in_or_register",
        adult_eligible: register ? true : undefined,
      }),
    }),
  end: (csrf: string) =>
    request<void>("/session/sign-out", {
      method: "POST",
      headers: { "X-CSRF-Token": csrf },
    }),
  profile: () => request<Profile>("/me/profile"),
  preferences: () => request<Preferences>("/me/preferences"),
  save: (
    path: "profile" | "preferences",
    data: Partial<Profile> | Partial<Preferences>,
    etag: string | null,
    csrf: string,
  ) =>
    request("/me/" + path, {
      method: "PATCH",
      body: JSON.stringify(data),
      headers: {
        "Content-Type": "application/merge-patch+json",
        "X-CSRF-Token": csrf,
        "If-Match": etag ?? "",
        "Idempotency-Key": JSON.stringify(crypto.randomUUID()),
      },
    }),
};
export async function loadAccount() {
  const { data: session } = await api.session();
  const [profile, preferences] = await Promise.all([
    api.profile(),
    api.preferences(),
  ]);
  return { session, profile, preferences };
}
export type Account = Awaited<ReturnType<typeof loadAccount>>;
