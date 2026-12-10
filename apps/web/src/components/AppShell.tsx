import { NavLink, Outlet } from "react-router-dom";
import { getUserId } from "../lib/session";

const links = [
  { to: "/", label: "Chat" },
  { to: "/approvals", label: "Approvals" },
  { to: "/briefings", label: "Briefings" },
  { to: "/settings", label: "Settings" },
];

export function AppShell() {
  const userId = getUserId();

  return (
    <div className="min-h-screen bg-atmosphere text-ink-900">
      <div className="mx-auto flex min-h-screen max-w-7xl flex-col gap-6 px-4 py-6 md:flex-row md:px-8">
        <aside className="animate-rise w-full shrink-0 md:w-64">
          <div className="rounded-[28px] border border-ink-900/10 bg-mist-50/80 p-6 shadow-panel backdrop-blur">
            <p className="font-display text-3xl font-semibold tracking-tight text-ink-950">
              SuiteAssist
            </p>
            <p className="mt-2 text-sm leading-relaxed text-ink-700">
              Your memory-driven executive assistant for Gmail and Calendar.
            </p>
            <nav className="mt-8 flex flex-col gap-2">
              {links.map((link) => (
                <NavLink
                  key={link.to}
                  to={link.to}
                  end={link.to === "/"}
                  className={({ isActive }) =>
                    [
                      "rounded-2xl px-4 py-3 text-sm font-medium transition",
                      isActive
                        ? "bg-ink-900 text-mist-50"
                        : "text-ink-800 hover:bg-ink-900/5",
                    ].join(" ")
                  }
                >
                  {link.label}
                </NavLink>
              ))}
            </nav>
            <div className="mt-8 border-t border-ink-900/10 pt-4 text-xs text-ink-700">
              Signed in as
              <div className="mt-1 font-medium text-ink-900">{userId}</div>
            </div>
          </div>
        </aside>
        <main className="animate-rise min-w-0 flex-1 delay-100">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
