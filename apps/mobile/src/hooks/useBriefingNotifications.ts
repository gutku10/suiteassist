import { useEffect, useRef, useState } from "react";
import AsyncStorage from "@react-native-async-storage/async-storage";
import type { Briefing } from "@suiteassist/types";
import type { MobileApi } from "../lib/api";

const SEEN_KEY = "suiteassist.briefings.seenId";
const POLL_MS = 20_000;

export function useBriefingNotifications(api: MobileApi, enabled = true) {
  const [unseenCount, setUnseenCount] = useState(0);
  const [banner, setBanner] = useState<string | null>(null);
  const [latest, setLatest] = useState<Briefing | null>(null);
  const seenIdRef = useRef<number | null>(null);
  const primedRef = useRef(false);

  useEffect(() => {
    if (!enabled) return;
    let cancelled = false;
    let timer: ReturnType<typeof setInterval> | undefined;

    async function bootstrap() {
      const stored = await AsyncStorage.getItem(SEEN_KEY);
      if (stored) {
        const parsed = Number(stored);
        if (!Number.isNaN(parsed)) seenIdRef.current = parsed;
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
            await AsyncStorage.setItem(SEEN_KEY, String(newest.id));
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
          seenIdRef.current = newest.id;
          await AsyncStorage.setItem(SEEN_KEY, String(newest.id));
        }
      } catch {
        // ignore
      }
    }

    void bootstrap().then(poll);
    timer = setInterval(() => void poll(), POLL_MS);
    return () => {
      cancelled = true;
      if (timer) clearInterval(timer);
    };
  }, [api, enabled]);

  async function markBriefingsSeen() {
    if (latest) {
      seenIdRef.current = latest.id;
      await AsyncStorage.setItem(SEEN_KEY, String(latest.id));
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
