import React from "react";
import { AlertCircle } from "lucide-react";

export default function Alert({ children, variant = "error" }) {
  const styles =
    variant === "error"
      ? "border-rose-200 bg-rose-50 text-rose-800"
      : "border-amber-200 bg-amber-50 text-amber-900";

  return (
    <div
      className={`flex items-start gap-2 rounded-md border px-3 py-2 text-sm ${styles}`}
      role="alert"
    >
      <AlertCircle aria-hidden="true" className="mt-0.5 shrink-0" size={16} />
      <span>{children}</span>
    </div>
  );
}
