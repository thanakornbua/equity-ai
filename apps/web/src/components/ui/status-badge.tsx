interface StatusBadgeProps {
  label: string;
  tone: "ready" | "pending" | "neutral" | "error";
}

const toneClassName: Record<StatusBadgeProps["tone"], string> = {
  ready: "border-emerald-200 bg-emerald-50 text-emerald-800",
  pending: "border-amber-200 bg-amber-50 text-amber-800",
  neutral: "border-slate-200 bg-slate-50 text-slate-700",
  error: "border-red-200 bg-red-50 text-red-800"
};

export function StatusBadge({ label, tone }: StatusBadgeProps) {
  return (
    <span className={`inline-flex rounded border px-2 py-1 text-xs font-medium ${toneClassName[tone]}`}>
      {label}
    </span>
  );
}

