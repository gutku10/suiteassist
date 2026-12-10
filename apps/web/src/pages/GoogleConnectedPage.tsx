import { useEffect } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

export function GoogleConnectedPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const email = params.get("email");
  const connected = params.get("connected") === "1";

  useEffect(() => {
    const timer = window.setTimeout(() => navigate("/settings"), 2500);
    return () => window.clearTimeout(timer);
  }, [navigate]);

  return (
    <section className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-8 shadow-panel">
      <h1 className="font-display text-3xl font-semibold text-ink-950">
        {connected ? "Google connected" : "Google connection"}
      </h1>
      <p className="mt-3 text-sm text-ink-700">
        {connected
          ? `SuiteAssist can now use Gmail and Calendar${email ? ` for ${email}` : ""}.`
          : "Returning to settings…"}
      </p>
      <Link to="/settings" className="mt-6 inline-block text-sm font-medium text-moss-700">
        Continue to settings
      </Link>
    </section>
  );
}
