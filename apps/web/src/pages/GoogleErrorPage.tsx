import { Link, useSearchParams } from "react-router-dom";

const MESSAGES: Record<string, string> = {
  workspace_already_linked_to_another_google_account:
    "This account is already linked to a different Google inbox. Sign out and connect again.",
  google_account_already_linked_to_another_workspace:
    "That Google account is already signed in. Sign out first, then connect again.",
  missing_code_or_state: "Google sign-in did not complete. Please try Connect Google again.",
  missing_google_email: "Google did not return an email address. Try again with a different account.",
  token_exchange_failed: "Google token exchange failed. Please try again.",
};

export function GoogleErrorPage() {
  const [params] = useSearchParams();
  const code = params.get("error") || "unknown";
  const detail = MESSAGES[code] || `Google connection failed (${code}).`;

  return (
    <div className="flex min-h-screen items-center justify-center bg-atmosphere px-6">
      <section className="w-full max-w-lg rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-8 shadow-panel backdrop-blur">
        <p className="font-display text-2xl font-semibold text-ink-950">SuiteAssist</p>
        <h1 className="mt-4 font-display text-3xl font-semibold text-ink-950">
          Couldn’t connect Google
        </h1>
        <p className="mt-3 text-sm text-ink-700">{detail}</p>
        <div className="mt-6 flex flex-wrap gap-4 text-sm font-medium">
          <Link to="/welcome" className="text-moss-700">
            Try again
          </Link>
        </div>
      </section>
    </div>
  );
}
