import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  completeOnboarding,
  consumeOnboardingGoogleReturn,
  isOnboarded,
} from "../lib/session";

export function GoogleConnectedPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const email = params.get("email");
  const connected = params.get("connected") === "1";
  const [fromOnboarding, setFromOnboarding] = useState(false);

  useEffect(() => {
    const pending = consumeOnboardingGoogleReturn();
    setFromOnboarding(pending);
    const timer = window.setTimeout(() => {
      if (pending || !isOnboarded()) {
        navigate("/welcome?from=google", { replace: true });
        return;
      }
      navigate("/settings", { replace: true });
    }, 1800);
    return () => window.clearTimeout(timer);
  }, [navigate]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-atmosphere px-6">
      <section className="animate-rise w-full max-w-lg rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-8 shadow-panel backdrop-blur">
        <p className="font-display text-2xl font-semibold text-ink-950">SuiteAssist</p>
        <h1 className="mt-4 font-display text-3xl font-semibold text-ink-950">
          {connected ? "Google connected" : "Google connection"}
        </h1>
        <p className="mt-3 text-sm text-ink-700">
          {connected
            ? `Gmail and Calendar are ready${email ? ` for ${email}` : ""}.`
            : "Returning…"}
        </p>
        <div className="mt-6 flex flex-wrap gap-4 text-sm font-medium">
          {fromOnboarding || !isOnboarded() ? (
            <Link to="/welcome?from=google" className="text-moss-700">
              Continue onboarding
            </Link>
          ) : (
            <Link to="/settings" className="text-moss-700">
              Continue to settings
            </Link>
          )}
          {!isOnboarded() && connected ? (
            <button
              type="button"
              className="text-ink-800"
              onClick={() => {
                completeOnboarding();
                navigate("/", { replace: true });
              }}
            >
              Enter app now
            </button>
          ) : null}
        </div>
      </section>
    </div>
  );
}
