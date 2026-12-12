import { useEffect, useState } from "react";
import { approvalTitle, type PendingApproval } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { ApprovalDetails } from "../components/ApprovalDetails";
import type { ExtensionApi } from "../lib/api";

type ApprovalsViewProps = {
  api: ExtensionApi;
  active?: boolean;
};

export function ApprovalsView({ api, active = true }: ApprovalsViewProps) {
  const [items, setItems] = useState<PendingApproval[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  async function load() {
    try {
      setError(null);
      setItems(await api.listApprovals());
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to load approvals");
    }
  }

  useEffect(() => {
    if (!active) return;
    void load();
  }, [api, active]);

  async function onApprove(id: number) {
    setBusyId(id);
    try {
      await api.approve(id);
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Approve failed");
    } finally {
      setBusyId(null);
    }
  }

  async function onReject(id: number) {
    setBusyId(id);
    try {
      await api.reject(id);
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Reject failed");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <section className="rounded-[22px] border border-ink-900/10 bg-mist-50/85 p-4 shadow-panel backdrop-blur">
      <h1 className="font-display text-xl font-semibold text-ink-950">Approvals</h1>
      <p className="mt-1 text-xs text-ink-700">
        Confirm side-effecting actions before they run.
      </p>

      {error && <p className="mt-3 text-xs text-copper-600">{error}</p>}

      <div className="mt-4 space-y-3">
        {items.length === 0 && (
          <div className="rounded-2xl border border-dashed border-ink-900/15 px-3 py-5 text-xs text-ink-700">
            No pending approvals.
          </div>
        )}
        {items.map((item) => (
          <article key={item.id} className="rounded-2xl border border-ink-900/10 bg-white/70 p-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <h2 className="text-sm font-semibold text-ink-900">
                  {approvalTitle(item.action_type)}
                </h2>
                <p className="mt-1 text-[11px] text-ink-700">Approval #{item.id}</p>
              </div>
            </div>
            <ApprovalDetails actionType={item.action_type} payload={item.payload} />
            <div className="mt-3 flex gap-2">
              <button
                type="button"
                disabled={busyId === item.id}
                onClick={() => void onApprove(item.id)}
                className="rounded-xl bg-moss-600 px-3 py-2 text-xs font-medium text-mist-50 disabled:opacity-50"
              >
                Approve
              </button>
              <button
                type="button"
                disabled={busyId === item.id}
                onClick={() => void onReject(item.id)}
                className="rounded-xl border border-ink-900/15 px-3 py-2 text-xs font-medium text-ink-800 disabled:opacity-50"
              >
                Reject
              </button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
