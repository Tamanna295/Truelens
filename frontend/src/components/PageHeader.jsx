import React from "react";

export default function PageHeader({ actions, description, title }) {
  return (
    <div className="flex flex-col justify-between gap-3 border-b border-gray-200 pb-4 sm:flex-row sm:items-center">
      <div>
        <h1 className="text-2xl font-bold text-gray-950">{title}</h1>
        <p className="mt-1 text-sm text-gray-600">{description}</p>
      </div>
      {actions}
    </div>
  );
}
