import { describeApproval } from "@suiteassist/types";

type ApprovalDetailsProps = {
  actionType: string;
  payload: Record<string, unknown>;
};

export function ApprovalDetails({ actionType, payload }: ApprovalDetailsProps) {
  const display = describeApproval(actionType, payload);

  return (
    <div className="mt-2 space-y-2 rounded-xl bg-ink-900/5 p-3">
      {display.fields.map((field) => (
        <div key={`${field.label}-${field.value.slice(0, 24)}`}>
          <p className="text-[10px] font-semibold uppercase tracking-wide text-ink-700">
            {field.label}
          </p>
          <p className="mt-0.5 whitespace-pre-wrap text-xs leading-relaxed text-ink-900">
            {field.value}
          </p>
        </div>
      ))}
    </div>
  );
}
