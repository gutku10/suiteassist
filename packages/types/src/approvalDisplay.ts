export type ApprovalField = {
  label: string;
  value: string;
};

export type ApprovalDisplay = {
  title: string;
  fields: ApprovalField[];
};

const ACTION_TITLES: Record<string, string> = {
  send_email: "Send email",
  trash_email: "Move email to trash",
  create_calendar_event: "Create calendar event",
  update_calendar_event: "Update calendar event",
  delete_calendar_event: "Delete calendar event",
};

function asString(value: unknown): string {
  if (value == null) return "";
  if (typeof value === "string") return value.trim();
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  return "";
}

function asEmailList(value: unknown): string {
  if (Array.isArray(value)) {
    return value.map((item) => asString(item)).filter(Boolean).join(", ");
  }
  return asString(value);
}

function formatAttendees(value: unknown): string {
  if (!Array.isArray(value)) return asString(value);
  return value
    .map((item) => {
      if (typeof item === "string") return item.trim();
      if (item && typeof item === "object") {
        return asString((item as Record<string, unknown>).email);
      }
      return "";
    })
    .filter(Boolean)
    .join(", ");
}

function readDateTime(value: unknown): string {
  if (typeof value === "string") return value;
  if (value && typeof value === "object") {
    const record = value as Record<string, unknown>;
    return asString(record.dateTime || record.date);
  }
  return "";
}

function formatWhen(raw: string): string {
  if (!raw) return "";
  const date = new Date(raw);
  if (Number.isNaN(date.getTime())) return raw;
  try {
    return new Intl.DateTimeFormat(undefined, {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "numeric",
      minute: "2-digit",
    }).format(date);
  } catch {
    return raw;
  }
}

function formatRange(startRaw: string, endRaw: string): string {
  const start = formatWhen(startRaw);
  const end = formatWhen(endRaw);
  if (start && end) return `${start} → ${end}`;
  return start || end;
}

function pushField(fields: ApprovalField[], label: string, value: string) {
  const trimmed = value.trim();
  if (!trimmed) return;
  fields.push({ label, value: trimmed });
}

export function approvalTitle(actionType: string): string {
  return ACTION_TITLES[actionType] || actionType.split("_").join(" ");
}

export function describeApproval(
  actionType: string,
  payload: Record<string, unknown> | null | undefined,
): ApprovalDisplay {
  const data = payload || {};
  const fields: ApprovalField[] = [];
  const title = approvalTitle(actionType);

  switch (actionType) {
    case "send_email": {
      pushField(fields, "To", asEmailList(data.to));
      pushField(fields, "Subject", asString(data.subject));
      pushField(fields, "Message", asString(data.body));
      break;
    }
    case "trash_email": {
      pushField(fields, "Email ID", asString(data.message_id));
      break;
    }
    case "create_calendar_event":
    case "update_calendar_event": {
      const event =
        actionType === "update_calendar_event" &&
        data.event &&
        typeof data.event === "object"
          ? (data.event as Record<string, unknown>)
          : data;
      pushField(fields, "Title", asString(event.summary));
      pushField(
        fields,
        "When",
        formatRange(readDateTime(event.start), readDateTime(event.end)),
      );
      pushField(fields, "Where", asString(event.location));
      pushField(fields, "Guests", formatAttendees(event.attendees));
      pushField(fields, "Notes", asString(event.description));
      if (actionType === "update_calendar_event") {
        pushField(fields, "Event ID", asString(data.event_id));
      }
      break;
    }
    case "delete_calendar_event": {
      pushField(fields, "Event ID", asString(data.event_id));
      break;
    }
    default: {
      for (const [key, value] of Object.entries(data)) {
        if (value == null) continue;
        if (typeof value === "object") {
          pushField(fields, key.split("_").join(" "), JSON.stringify(value));
        } else {
          pushField(fields, key.split("_").join(" "), asString(value));
        }
      }
    }
  }

  if (fields.length === 0) {
    pushField(fields, "Details", "No extra details were provided.");
  }

  return { title, fields };
}
