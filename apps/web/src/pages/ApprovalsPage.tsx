import { useEffect, useState } from "react";
import { approvalTitle, type PendingApproval } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { ApprovalDetails } from "../components/ApprovalDetails";
import { api } from "../lib/api";

type ApprovalsPageProps = {
  active?: boolean;
};

export function ApprovalsPage({ active = true }: ApprovalsPageProps) {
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
  }, [active]);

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
    <section className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-6 shadow-panel backdrop-blur md:p-8">
      <h1 className="font-display text-3xl font-semibold text-ink-950">Approvals</h1>
      <p className="mt-1 text-sm text-ink-700">
        Side-effecting actions wait here until you confirm them.
      </p>

      {error && <p className="mt-4 text-sm text-copper-600">{error}</p>}

      <div className="mt-6 space-y-4">
        {items.length === 0 && (
          <div className="rounded-3xl border border-dashed border-ink-900/15 px-5 py-8 text-sm text-ink-700">
            No pending approvals.
          </div>
        )}
        {items.map((item) => (
          <article
            key={item.id}
            className="rounded-3xl border border-ink-900/10 bg-white/70 p-5"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="font-semibold text-ink-900">{approvalTitle(item.action_type)}</h2>
                <p className="mt-1 text-xs text-ink-700">Approval #{item.id}</p>
              </div>
              <div className="flex gap-2">
                <button
                  type="button"
                  disabled={busyId === item.id}
                  onClick={() => void onApprove(item.id)}
                  className="rounded-2xl bg-moss-600 px-4 py-2 text-sm font-medium text-mist-50 disabled:opacity-50"
                >
                  Approve
                </button>
                <button
                  type="button"
                  disabled={busyId === item.id}
                  onClick={() => void onReject(item.id)}
                  className="rounded-2xl border border-ink-900/15 px-4 py-2 text-sm font-medium text-ink-800 disabled:opacity-50"
                >
                  Reject
                </button>
              </div>
            </div>
            <ApprovalDetails actionType={item.action_type} payload={item.payload} />
          </article>
        ))}
      </div>
    </section>
  );
}
