import { FormEvent, useMemo, useState } from "react";
import { ApiError, createApiClient } from "@suiteassist/api-client";
import {
  completeOnboarding,
  getApiBaseUrl,
  getUserId,
  setApiBaseUrl,
  setUserId,
} from "../lib/session";

type Step = "welcome" | "setup" | "google" | "ready";

type OnboardingViewProps = {
  onComplete: () => void;
};

async function openExternal(url: string): Promise<void> {
  if (typeof chrome !== "undefined" && chrome.tabs?.create) {
    await chrome.tabs.create({ url });
    return;
  }
  window.open(url, "_blank", "noopener,noreferrer");
}

export function OnboardingView({ onComplete }: OnboardingViewProps) {
  const [step, setStep] = useState<Step>("welcome");
  const [userId, setUserIdState] = useState(getUserId());
  const [apiBaseUrl, setApiBaseUrlState] = useState(getApiBaseUrl());
  const [googleEmail, setGoogleEmail] = useState<string | null>(null);
  const [googleConnected, setGoogleConnected] = useState(false);
  const [busy, setBusy] = useState(false);
  const [hint, setHint] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const api = useMemo(
    () =>
      createApiClient({
        baseUrl: apiBaseUrl.trim() || "http://localhost:8000",
        getUserId: () => userId,
      }),
    [apiBaseUrl, userId],
  );

  async function persistSetup() {
    const nextUser = userId.trim() || getUserId();
    const nextApi = apiBaseUrl.trim() || "http://localhost:8000";
    await setUserId(nextUser);
    await setApiBaseUrl(nextApi);
    setUserIdState(nextUser);
    setApiBaseUrlState(nextApi);
  }

  async function onSaveSetup(event: FormEvent) {
    event.preventDefault();
    setError(null);
    await persistSetup();
    setStep("google");
    try {
      const status = await createApiClient({
        baseUrl: apiBaseUrl.trim() || "http://localhost:8000",
        getUserId: () => userId,
      }).getGoogleStatus();
      setGoogleConnected(Boolean(status.connected));
      setGoogleEmail(status.google_email || null);
      if (status.connected) setStep("ready");
    } catch {
      // Fresh workspace is fine.
    }
  }

  async function connectGoogle() {
    setBusy(true);
    setError(null);
    try {
      await persistSetup();
      const payload = await api.startGoogleOAuth();
      await openExternal(payload.authorization_url);
      setHint("Finish Google consent in the new tab, then tap Check connection.");
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "OAuth start failed");
    } finally {
      setBusy(false);
    }
  }

  async function refreshGoogle() {
    setBusy(true);
    setError(null);
    try {
      await persistSetup();
      const status = await api.getGoogleStatus();
      setGoogleConnected(Boolean(status.connected));
      setGoogleEmail(status.google_email || null);
      if (status.connected) {
        setHint(null);
        setStep("ready");
      } else {
        setHint("Still waiting for Google. Finish consent, then check again.");
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not check Google status");
    } finally {
      setBusy(false);
    }
  }

  async function finish() {
    await persistSetup();
    await completeOnboarding();
    onComplete();
  }

  return (
    <div className="relative flex h-full min-h-full flex-col overflow-hidden bg-atmosphere text-ink-900">
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -left-16 top-0 h-64 w-64 animate-drift rounded-full bg-copper-500/20 blur-3xl" />
        <div className="absolute -right-10 bottom-10 h-56 w-56 animate-drift-delayed rounded-full bg-moss-500/25 blur-3xl" />
      </div>

      <div className="relative flex min-h-full flex-1 flex-col justify-between px-4 py-5">
        <header className="animate-rise">
          <p className="font-display text-3xl font-semibold tracking-tight text-ink-950">
            SuiteAssist
          </p>
        </header>

        <main className="animate-rise my-6 delay-75">
          {step === "welcome" && (
            <section>
              <h1 className="font-display text-2xl font-semibold leading-tight text-ink-950">
                Your day, already sorted.
              </h1>
              <p className="mt-3 text-sm leading-relaxed text-ink-700">
                Side-panel assistant for Gmail, Calendar, approvals, and briefings. Any Google
                account can connect — a private workspace is created automatically.
              </p>
              <button
                type="button"
                onClick={() => setStep("setup")}
                className="mt-8 w-full rounded-full bg-ink-900 px-5 py-3 text-sm font-semibold text-mist-50"
              >
                Begin
              </button>
            </section>
          )}

          {step === "setup" && (
            <section>
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-moss-700">
                Setup
              </p>
              <h1 className="mt-2 font-display text-2xl font-semibold text-ink-950">
                Point at your API.
              </h1>
              <p className="mt-3 text-xs leading-relaxed text-ink-700">
                Defaults work with the local Docker demo. Paste the same workspace id from the web
                app only if you want shared history.
              </p>
              <form onSubmit={(event) => void onSaveSetup(event)} className="mt-5 space-y-3">
                <label className="block text-xs">
                  <span className="mb-1 block font-medium">API base URL</span>
                  <input
                    value={apiBaseUrl}
                    onChange={(event) => setApiBaseUrlState(event.target.value)}
                    placeholder="http://localhost:8000"
                    className="w-full rounded-2xl border border-ink-900/10 bg-white/70 px-3 py-2.5 outline-none ring-moss-500 backdrop-blur focus:ring-2"
                  />
                </label>
                <label className="block text-xs">
                  <span className="mb-1 block font-medium">Workspace id (optional sync)</span>
                  <input
                    value={userId}
                    onChange={(event) => setUserIdState(event.target.value)}
                    className="w-full rounded-2xl border border-ink-900/10 bg-white/70 px-3 py-2.5 outline-none ring-moss-500 backdrop-blur focus:ring-2"
                  />
                </label>
                <button
                  type="submit"
                  className="w-full rounded-full bg-ink-900 px-5 py-3 text-sm font-semibold text-mist-50"
                >
                  Continue
                </button>
              </form>
            </section>
          )}

          {step === "google" && (
            <section>
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-moss-700">
                Connect
              </p>
              <h1 className="mt-2 font-display text-2xl font-semibold text-ink-950">
                Connect Google.
              </h1>
              <p className="mt-3 text-xs leading-relaxed text-ink-700">
                Consent opens in a browser tab. OAuth returns to the web app; then come back here and
                check connection. Tokens stay on the server.
              </p>
              <div className="mt-5 rounded-[22px] border border-ink-900/10 bg-white/55 p-4 backdrop-blur">
                <p className="text-xs text-ink-800">
                  {googleConnected
                    ? `Connected${googleEmail ? ` as ${googleEmail}` : ""}.`
                    : "Not connected yet."}
                </p>
                <div className="mt-4 space-y-2">
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => void connectGoogle()}
                    className="w-full rounded-full bg-moss-600 px-4 py-2.5 text-xs font-semibold text-mist-50 disabled:opacity-50"
                  >
                    {googleConnected ? "Reconnect Google" : "Connect Google"}
                  </button>
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => void refreshGoogle()}
                    className="w-full rounded-full border border-ink-900/15 px-4 py-2.5 text-xs font-medium disabled:opacity-50"
                  >
                    Check connection
                  </button>
                  <button
                    type="button"
                    onClick={() => setStep("ready")}
                    className="w-full rounded-full border border-ink-900/15 px-4 py-2.5 text-xs font-medium"
                  >
                    Skip for now
                  </button>
                </div>
              </div>
              {hint && <p className="mt-3 text-xs text-moss-700">{hint}</p>}
              {error && <p className="mt-3 text-xs text-copper-600">{error}</p>}
            </section>
          )}

          {step === "ready" && (
            <section>
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-moss-700">
                Ready
              </p>
              <h1 className="mt-2 font-display text-2xl font-semibold text-ink-950">You’re set.</h1>
              <p className="mt-3 text-xs leading-relaxed text-ink-700">
                {googleConnected && googleEmail
                  ? `Google linked (${googleEmail}).`
                  : "You can connect Google later in Settings."}
              </p>
              <button
                type="button"
                onClick={() => void finish()}
                className="mt-8 w-full rounded-full bg-ink-900 px-5 py-3 text-sm font-semibold text-mist-50"
              >
                Enter SuiteAssist
              </button>
            </section>
          )}
        </main>

        <footer className="animate-rise delay-150 text-[10px] text-ink-700">
          Unknown evaluators get an isolated workspace automatically.
        </footer>
      </div>
    </div>
  );
}
