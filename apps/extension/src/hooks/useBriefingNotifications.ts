import { useEffect, useRef, useState } from "react";
import type { Briefing } from "@suiteassist/types";
import type { ExtensionApi } from "../lib/api";

const SEEN_KEY = "suiteassist.briefings.seenId";
const POLL_MS = 20_000;

async function readSeenId(): Promise<number | null> {
  if (typeof chrome !== "undefined" && chrome.storage?.local) {
    const stored = await chrome.storage.local.get(SEEN_KEY);
    const value = Number(stored[SEEN_KEY]);
    return Number.isNaN(value) ? null : value;
  }
  const raw = localStorage.getItem(SEEN_KEY);
  if (!raw) return null;
  const value = Number(raw);
  return Number.isNaN(value) ? null : value;
}

async function writeSeenId(id: number): Promise<void> {
  if (typeof chrome !== "undefined" && chrome.storage?.local) {
    await chrome.storage.local.set({ [SEEN_KEY]: id });
    return;
  }
  localStorage.setItem(SEEN_KEY, String(id));
}

function notify(title: string, body: string) {
  if (typeof chrome !== "undefined" && chrome.notifications?.create) {
    chrome.notifications.create({
      type: "basic",
      iconUrl: "icons/icon128.png",
      title,
      message: body,
    });
    return;
  }
  if (typeof Notification !== "undefined" && Notification.permission === "granted") {
    new Notification(title, { body });
  }
}

export function useBriefingNotifications(api: ExtensionApi, enabled = true) {
  const [unseenCount, setUnseenCount] = useState(0);
  const [banner, setBanner] = useState<string | null>(null);
  const [latest, setLatest] = useState<Briefing | null>(null);
  const seenIdRef = useRef<number | null>(null);
  const primedRef = useRef(false);

  useEffect(() => {
    if (!enabled) return;
    let cancelled = false;

    async function bootstrap() {
      seenIdRef.current = await readSeenId();
      if (typeof Notification !== "undefined" && Notification.permission === "default") {
        try {
          await Notification.requestPermission();
        } catch {
          // ignore
        }
      }
    }

    async function poll() {
      try {
        const items = await api.listBriefings();
        if (cancelled || items.length === 0) return;
        const newest = items[0];
        setLatest(newest);

        if (!primedRef.current) {
          primedRef.current = true;
          if (seenIdRef.current == null) {
            seenIdRef.current = newest.id;
            await writeSeenId(newest.id);
          }
          const unseen = items.filter(
            (item) => seenIdRef.current != null && item.id > seenIdRef.current,
          ).length;
          setUnseenCount(unseen);
          return;
        }

        if (seenIdRef.current != null && newest.id > seenIdRef.current) {
          setUnseenCount((count) => count + 1);
          setBanner(`New briefing: ${newest.subject}`);
          notify("SuiteAssist briefing", newest.subject);
          seenIdRef.current = newest.id;
          await writeSeenId(newest.id);
        }
      } catch {
        // ignore transient poll errors
      }
    }

    void bootstrap().then(poll);
    const timer = window.setInterval(() => void poll(), POLL_MS);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [api, enabled]);

  async function markBriefingsSeen() {
    if (latest) {
      seenIdRef.current = latest.id;
      await writeSeenId(latest.id);
    }
    setUnseenCount(0);
    setBanner(null);
  }

  return {
    unseenCount,
    banner,
    markBriefingsSeen,
    dismissBanner: () => setBanner(null),
  };
}
