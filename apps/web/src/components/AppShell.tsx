import { Navigate, NavLink, useLocation, useNavigate } from "react-router-dom";
import { useBriefingNotifications } from "../hooks/useBriefingNotifications";
import { getUserId } from "../lib/session";
import { ApprovalsPage } from "../pages/ApprovalsPage";
import { BriefingsPage } from "../pages/BriefingsPage";
import { ChatPage } from "../pages/ChatPage";
import { SettingsPage } from "../pages/SettingsPage";

const links = [
  { to: "/", label: "Chat" },
  { to: "/approvals", label: "Approvals" },
  { to: "/briefings", label: "Briefings" },
  { to: "/settings", label: "Settings" },
];

const knownPaths = new Set(links.map((link) => link.to));

export function AppShell() {
  const userId = getUserId();
  const location = useLocation();
  const navigate = useNavigate();
  const { unseenCount, banner, markBriefingsSeen, dismissBanner } = useBriefingNotifications(true);
  const path = location.pathname === "" ? "/" : location.pathname;

  if (!knownPaths.has(path)) {
    return <Navigate to="/" replace />;
  }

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
                  onClick={() => {
                    if (link.to === "/briefings") markBriefingsSeen();
                  }}
                  className={({ isActive }) =>
                    [
                      "rounded-2xl px-4 py-3 text-sm font-medium transition",
                      isActive
                        ? "bg-ink-900 text-mist-50"
                        : "text-ink-800 hover:bg-ink-900/5",
                    ].join(" ")
                  }
                >
                  <span className="flex items-center justify-between gap-2">
                    <span>{link.label}</span>
                    {link.to === "/briefings" &&
                    unseenCount > 0 &&
                    location.pathname !== "/briefings" ? (
                      <span className="rounded-full bg-copper-500 px-2 py-0.5 text-[11px] font-semibold text-white">
                        {unseenCount}
                      </span>
                    ) : null}
                  </span>
                </NavLink>
              ))}
            </nav>
            <div className="mt-8 border-t border-ink-900/10 pt-4 text-xs text-ink-700">
              Signed in as
              <div className="mt-1 break-all font-medium text-ink-900">{userId}</div>
            </div>
          </div>
        </aside>
        <main className="animate-rise min-w-0 flex-1 delay-100">
          {banner ? (
            <div className="mb-4 flex items-center justify-between gap-3 rounded-[22px] border border-moss-600/20 bg-moss-600/10 px-4 py-3 text-sm text-ink-900">
              <button
                type="button"
                className="text-left font-medium"
                onClick={() => {
                  markBriefingsSeen();
                  navigate("/briefings");
                }}
              >
                {banner}
              </button>
              <button type="button" className="text-xs text-ink-700" onClick={dismissBanner}>
                Dismiss
              </button>
            </div>
          ) : null}
          {/* Keep tabs mounted so Chat (and others) retain state across navigations. */}
          <div className={path === "/" ? "block" : "hidden"}>
            <ChatPage />
          </div>
          <div className={path === "/approvals" ? "block" : "hidden"}>
            <ApprovalsPage active={path === "/approvals"} />
          </div>
          <div className={path === "/briefings" ? "block" : "hidden"}>
            <BriefingsPage />
          </div>
          <div className={path === "/settings" ? "block" : "hidden"}>
            <SettingsPage />
          </div>
        </main>
      </div>
    </div>
  );
}
