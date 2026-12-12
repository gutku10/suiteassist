import { useLayoutEffect } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  completeOnboarding,
  consumeOnboardingGoogleReturn,
  setSignedInEmail,
} from "../lib/session";

export function GoogleConnectedPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const email = (params.get("email") || "").trim().toLowerCase();
  const connected = params.get("connected") === "1";

  useLayoutEffect(() => {
    consumeOnboardingGoogleReturn();
    if (connected && email) {
      setSignedInEmail(email);
      completeOnboarding();
      navigate("/", { replace: true });
      return;
    }
    const timer = window.setTimeout(() => {
      navigate(connected ? "/" : "/welcome", { replace: true });
    }, 800);
    return () => window.clearTimeout(timer);
  }, [connected, email, navigate]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-atmosphere px-6">
      <section className="animate-rise w-full max-w-lg rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-8 shadow-panel backdrop-blur">
        <p className="font-display text-2xl font-semibold text-ink-950">SuiteAssist</p>
        <h1 className="mt-4 font-display text-3xl font-semibold text-ink-950">
          {connected ? "Signed in" : "Finishing sign-in…"}
        </h1>
        <p className="mt-3 text-sm text-ink-700">
          {connected
            ? `Taking you to SuiteAssist${email ? ` as ${email}` : ""}.`
            : "Returning…"}
        </p>
        <div className="mt-6 text-sm font-medium">
          <Link to="/" className="text-moss-700">
            Continue to dashboard
          </Link>
        </div>
      </section>
    </div>
  );
}
