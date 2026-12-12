import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ApiError, createApiClient } from "@suiteassist/api-client";
import { getUserId, isOnboarded, markOnboardingGoogleReturn } from "../lib/session";

type Step = "welcome" | "google";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function OnboardingPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState<Step>("welcome");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const api = useMemo(
    () =>
      createApiClient({
        baseUrl: apiBaseUrl,
        getUserId,
      }),
    [],
  );

  useEffect(() => {
    if (isOnboarded()) {
      navigate("/", { replace: true });
    }
  }, [navigate]);

  async function connectGoogle() {
    setBusy(true);
    setError(null);
    try {
      getUserId();
      markOnboardingGoogleReturn();
      const payload = await api.startGoogleOAuth();
      window.location.href = payload.authorization_url;
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "OAuth start failed");
      setBusy(false);
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-atmosphere text-ink-900">
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -left-24 top-10 h-[42rem] w-[42rem] animate-drift rounded-full bg-copper-500/20 blur-3xl" />
        <div className="absolute -right-20 bottom-0 h-[36rem] w-[36rem] animate-drift-delayed rounded-full bg-moss-500/25 blur-3xl" />
      </div>

      <div className="relative mx-auto flex min-h-screen max-w-6xl flex-col justify-between px-6 py-10 md:px-10">
        <header className="animate-rise">
          <p className="font-display text-5xl font-semibold tracking-tight text-ink-950 md:text-7xl">
            SuiteAssist
          </p>
        </header>

        <main className="animate-rise max-w-2xl delay-100">
          {step === "welcome" && (
            <section>
              <h1 className="font-display text-3xl font-semibold leading-tight text-ink-950 md:text-5xl">
                Your day, already sorted.
              </h1>
              <p className="mt-5 max-w-xl text-base leading-relaxed text-ink-700 md:text-lg">
                Sign in with Google to connect Gmail and Calendar. Your email is your account —
                chats and memory stay private to that inbox.
              </p>
              <button
                type="button"
                onClick={() => setStep("google")}
                className="mt-10 rounded-full bg-ink-900 px-8 py-4 text-sm font-semibold text-mist-50 transition hover:bg-ink-800"
              >
                Begin
              </button>
            </section>
          )}

          {step === "google" && (
            <section>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-moss-700">
                Sign in
              </p>
              <h1 className="mt-3 font-display text-3xl font-semibold text-ink-950 md:text-4xl">
                Connect Google.
              </h1>
              <p className="mt-4 text-sm leading-relaxed text-ink-700 md:text-base">
                Tokens stay on the server — never in the browser or the model. After consent you’ll
                land on the dashboard.
              </p>
              <div className="mt-8 rounded-[28px] border border-ink-900/10 bg-white/55 p-6 backdrop-blur">
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => void connectGoogle()}
                  className="rounded-full bg-moss-600 px-6 py-3 text-sm font-semibold text-mist-50 disabled:opacity-50"
                >
                  {busy ? "Redirecting…" : "Continue with Google"}
                </button>
              </div>
              {error && <p className="mt-4 text-sm text-copper-600">{error}</p>}
            </section>
          )}
        </main>

        <footer className="animate-rise delay-200 text-xs text-ink-700">
          Signed-in identity is your Google email.
        </footer>
      </div>
    </div>
  );
}
