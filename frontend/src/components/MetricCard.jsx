import React from "react";

export default function MetricCard({ icon: Icon, label, tone = "teal", value }) {
  const tones = {
    emerald: "bg-emerald-50 text-emerald-700",
    rose: "bg-rose-50 text-rose-700",
    teal: "bg-teal-50 text-teal-700",
    violet: "bg-violet-50 text-violet-700",
  };

  return (
    <div className="rounded-md border border-gray-200 bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between gap-3">
        <span className="text-sm font-medium text-gray-600">{label}</span>
        <span className={`rounded-md p-2 ${tones[tone]}`}>
          <Icon aria-hidden="true" size={16} />
        </span>
      </div>
      <strong className="mt-3 block text-3xl font-bold text-gray-950">
        {value}
      </strong>
    </div>
  );
}
