import { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { ApiError, createApiClient } from "@suiteassist/api-client";
import {
  completeOnboarding,
  getUserId,
  isOnboarded,
  markOnboardingGoogleReturn,
} from "../lib/session";

type Step = "welcome" | "google" | "ready";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function OnboardingPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [step, setStep] = useState<Step>("welcome");
  const [userId] = useState(() => getUserId());
  const [googleEmail, setGoogleEmail] = useState<string | null>(null);
  const [googleConnected, setGoogleConnected] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const api = useMemo(
    () =>
      createApiClient({
        baseUrl: apiBaseUrl,
        getUserId: () => userId,
      }),
    [userId],
  );

  useEffect(() => {
    if (isOnboarded()) {
      navigate("/", { replace: true });
      return;
    }
    if (params.get("from") !== "google") return;

    setStep("google");
    let cancelled = false;
    (async () => {
      try {
        setError(null);
        const status = await api.getGoogleStatus();
        if (cancelled) return;
        setGoogleConnected(Boolean(status.connected));
        setGoogleEmail(status.google_email || null);
        if (status.connected) setStep("ready");
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.detail : "Could not check Google status");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [api, navigate, params]);

  function onContinueWelcome() {
    setStep("google");
    void (async () => {
      try {
        const status = await api.getGoogleStatus();
        setGoogleConnected(Boolean(status.connected));
        setGoogleEmail(status.google_email || null);
        if (status.connected) setStep("ready");
      } catch {
        // Fresh workspace is fine.
      }
    })();
  }

  async function connectGoogle() {
    setBusy(true);
    setError(null);
    try {
      markOnboardingGoogleReturn();
      const payload = await api.startGoogleOAuth();
      window.location.href = payload.authorization_url;
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "OAuth start failed");
      setBusy(false);
    }
  }

  function finish() {
    completeOnboarding();
    navigate("/", { replace: true });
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
                Connect Gmail and Calendar. Remember preferences. Approve actions. Wake up to a
                briefing that actually knows you.
              </p>
              <button
                type="button"
                onClick={onContinueWelcome}
                className="mt-10 rounded-full bg-ink-900 px-8 py-4 text-sm font-semibold text-mist-50 transition hover:bg-ink-800"
              >
                Begin
              </button>
            </section>
          )}

          {step === "google" && (
            <section>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-moss-700">
                Connect
              </p>
              <h1 className="mt-3 font-display text-3xl font-semibold text-ink-950 md:text-4xl">
                Connect Google.
              </h1>
              <p className="mt-4 text-sm leading-relaxed text-ink-700 md:text-base">
                Any Google account can sign in. Tokens stay on the server — never in the browser or
                the model. Your workspace is isolated automatically.
              </p>
              <div className="mt-8 rounded-[28px] border border-ink-900/10 bg-white/55 p-6 backdrop-blur">
                <p className="text-sm text-ink-800">
                  {googleConnected
                    ? `Connected${googleEmail ? ` as ${googleEmail}` : ""}.`
                    : "Not connected yet."}
                </p>
                <div className="mt-5 flex flex-wrap gap-3">
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => void connectGoogle()}
                    className="rounded-full bg-moss-600 px-6 py-3 text-sm font-semibold text-mist-50 disabled:opacity-50"
                  >
                    {googleConnected ? "Reconnect Google" : "Connect Google"}
                  </button>
                  <button
                    type="button"
                    onClick={() => setStep("ready")}
                    className="rounded-full border border-ink-900/15 px-6 py-3 text-sm font-medium"
                  >
                    Skip for now
                  </button>
                </div>
              </div>
              {error && <p className="mt-4 text-sm text-copper-600">{error}</p>}
            </section>
          )}

          {step === "ready" && (
            <section>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-moss-700">
                Ready
              </p>
              <h1 className="mt-3 font-display text-3xl font-semibold text-ink-950 md:text-4xl">
                You’re set.
              </h1>
              <p className="mt-4 text-sm leading-relaxed text-ink-700 md:text-base">
                {googleConnected && googleEmail
                  ? `Google linked (${googleEmail}). `
                  : "You can connect Google later in Settings. "}
                Chat, approvals, and briefings are waiting.
              </p>
              <button
                type="button"
                onClick={finish}
                className="mt-10 rounded-full bg-ink-900 px-8 py-4 text-sm font-semibold text-mist-50"
              >
                Enter SuiteAssist
              </button>
            </section>
          )}
        </main>

        <footer className="animate-rise delay-200 text-xs text-ink-700">
          New visitors get a private workspace automatically — no shared demo account required.
        </footer>
      </div>
    </div>
  );
}
