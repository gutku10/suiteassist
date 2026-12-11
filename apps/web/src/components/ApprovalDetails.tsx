import { describeApproval } from "@suiteassist/types";

type ApprovalDetailsProps = {
  actionType: string;
  payload: Record<string, unknown>;
  compact?: boolean;
};

export function ApprovalDetails({ actionType, payload, compact = false }: ApprovalDetailsProps) {
  const display = describeApproval(actionType, payload);

  return (
    <div
      className={
        compact
          ? "mt-3 space-y-2 rounded-xl bg-ink-900/5 p-3"
          : "mt-4 space-y-3 rounded-2xl bg-ink-900/5 p-4"
      }
    >
      {display.fields.map((field) => (
        <div key={`${field.label}-${field.value.slice(0, 24)}`}>
          <p
            className={
              compact
                ? "text-[10px] font-semibold uppercase tracking-wide text-ink-700"
                : "text-xs font-semibold uppercase tracking-wide text-ink-700"
            }
          >
            {field.label}
          </p>
          <p
            className={
              compact
                ? "mt-0.5 whitespace-pre-wrap text-xs leading-relaxed text-ink-900"
                : "mt-1 whitespace-pre-wrap text-sm leading-relaxed text-ink-900"
            }
          >
            {field.value}
          </p>
        </div>
      ))}
    </div>
  );
}
