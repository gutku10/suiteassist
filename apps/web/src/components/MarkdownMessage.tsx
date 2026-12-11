import ReactMarkdown from "react-markdown";

type MarkdownMessageProps = {
  content: string;
  tone?: "user" | "assistant";
};

export function MarkdownMessage({ content, tone = "assistant" }: MarkdownMessageProps) {
  const linkClass =
    tone === "user"
      ? "underline decoration-mist-50/70 underline-offset-2"
      : "underline decoration-moss-600/70 underline-offset-2 text-moss-700";

  return (
    <ReactMarkdown
      components={{
        p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
        h1: ({ children }) => <h1 className="mb-2 text-base font-semibold">{children}</h1>,
        h2: ({ children }) => <h2 className="mb-2 text-sm font-semibold">{children}</h2>,
        h3: ({ children }) => <h3 className="mb-2 text-sm font-semibold">{children}</h3>,
        ul: ({ children }) => <ul className="mb-2 list-disc space-y-1 pl-5">{children}</ul>,
        ol: ({ children }) => <ol className="mb-2 list-decimal space-y-1 pl-5">{children}</ol>,
        li: ({ children }) => <li className="leading-relaxed">{children}</li>,
        strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
        a: ({ href, children }) => (
          <a href={href} target="_blank" rel="noreferrer" className={linkClass}>
            {children}
          </a>
        ),
        code: ({ children }) => (
          <code className="rounded bg-black/10 px-1 py-0.5 text-[0.9em]">{children}</code>
        ),
      }}
    >
      {content}
    </ReactMarkdown>
  );
}
