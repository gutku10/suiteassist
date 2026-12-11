import { useEffect, useRef, useState } from "react";
import type { Briefing } from "@suiteassist/types";
import { api } from "../lib/api";

const SEEN_KEY = "suiteassist.briefings.seenId";
const POLL_MS = 20_000;

export function useBriefingNotifications(enabled = true) {
  const [latest, setLatest] = useState<Briefing | null>(null);
  const [unseenCount, setUnseenCount] = useState(0);
  const [banner, setBanner] = useState<string | null>(null);
  const seenIdRef = useRef<number | null>(null);
  const primedRef = useRef(false);

  useEffect(() => {
    if (!enabled) return;

    const stored = localStorage.getItem(SEEN_KEY);
    if (stored) {
      const parsed = Number(stored);
      if (!Number.isNaN(parsed)) seenIdRef.current = parsed;
    }

    let cancelled = false;

    async function ensurePermission() {
      if (typeof Notification === "undefined") return;
      if (Notification.permission === "default") {
        try {
          await Notification.requestPermission();
        } catch {
          // Permission prompt can be blocked; in-app banner still works.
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
            localStorage.setItem(SEEN_KEY, String(newest.id));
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
          if (typeof Notification !== "undefined" && Notification.permission === "granted") {
            new Notification("SuiteAssist briefing", {
              body: newest.subject,
            });
          }
          seenIdRef.current = newest.id;
          localStorage.setItem(SEEN_KEY, String(newest.id));
        }
      } catch {
        // Keep UI quiet on transient poll failures.
      }
    }

    void ensurePermission();
    void poll();
    const timer = window.setInterval(() => void poll(), POLL_MS);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [enabled]);

  function markBriefingsSeen() {
    if (latest) {
      seenIdRef.current = latest.id;
      localStorage.setItem(SEEN_KEY, String(latest.id));
    }
    setUnseenCount(0);
    setBanner(null);
  }

  function dismissBanner() {
    setBanner(null);
  }

  return { latest, unseenCount, banner, markBriefingsSeen, dismissBanner };
}
