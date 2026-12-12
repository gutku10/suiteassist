import { useMemo, useState } from "react";
import { Shell } from "./components/Shell";
import { useBriefingNotifications } from "./hooks/useBriefingNotifications";
import { createExtensionApi } from "./lib/api";
import { isOnboarded } from "./lib/session";
import { ApprovalsView } from "./pages/ApprovalsView";
import { BriefingsView } from "./pages/BriefingsView";
import { ChatView } from "./pages/ChatView";
import { OnboardingView } from "./pages/OnboardingView";
import { SettingsView } from "./pages/SettingsView";

export type PanelTab = "chat" | "approvals" | "briefings" | "settings";

export default function App() {
  const [onboarded, setOnboarded] = useState(isOnboarded);
  const [tab, setTab] = useState<PanelTab>("chat");
  const [apiEpoch, setApiEpoch] = useState(0);
  const api = useMemo(() => createExtensionApi(), [apiEpoch]);
  const { unseenCount, banner, markBriefingsSeen, dismissBanner } = useBriefingNotifications(
    api,
    onboarded,
  );

  if (!onboarded) {
    return (
      <OnboardingView
        onComplete={() => {
          setApiEpoch((value) => value + 1);
          setOnboarded(true);
        }}
      />
    );
  }

  return (
    <Shell
      tab={tab}
      onTabChange={(next) => {
        setTab(next);
        if (next === "briefings") void markBriefingsSeen();
      }}
      unseenBriefings={unseenCount}
      banner={banner}
      onOpenBriefings={() => {
        void markBriefingsSeen();
        setTab("briefings");
      }}
      onDismissBanner={dismissBanner}
    >
      {/* Keep tabs mounted so Chat retains history when switching panels. */}
      <div className={tab === "chat" ? "block" : "hidden"}>
        <ChatView api={api} />
      </div>
      <div className={tab === "approvals" ? "block" : "hidden"}>
        <ApprovalsView api={api} active={tab === "approvals"} />
      </div>
      <div className={tab === "briefings" ? "block" : "hidden"}>
        <BriefingsView api={api} />
      </div>
      <div className={tab === "settings" ? "block" : "hidden"}>
        <SettingsView
          api={api}
          onSessionChanged={() => setApiEpoch((value) => value + 1)}
          onFreshStart={() => {
            setTab("chat");
            setApiEpoch((value) => value + 1);
            setOnboarded(false);
          }}
        />
      </div>
    </Shell>
  );
}
