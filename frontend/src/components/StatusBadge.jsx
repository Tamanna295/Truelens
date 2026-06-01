import React from "react";

const badgeStyles = {
  authentic: "bg-emerald-50 text-emerald-800 ring-emerald-200",
  fake: "bg-rose-50 text-rose-800 ring-rose-200",
  manipulated: "bg-rose-50 text-rose-800 ring-rose-200",
  real: "bg-emerald-50 text-emerald-800 ring-emerald-200",
};

export default function StatusBadge({ label }) {
  return (
    <span
      className={`inline-flex rounded-full px-2 py-1 text-xs font-semibold capitalize ring-1 ring-inset ${badgeStyles[label] || "bg-gray-100 text-gray-700 ring-gray-200"}`}
    >
      {label}
    </span>
  );
}
