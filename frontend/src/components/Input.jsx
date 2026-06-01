import React from "react";

export default function Input({ className = "", error, label, id, ...props }) {
  return (
    <label className="block text-sm font-medium text-gray-700" htmlFor={id}>
      <span>{label}</span>
      <input
        className={`mt-1 block min-h-10 w-full rounded-md border bg-white px-3 py-2 text-sm text-gray-900 outline-none transition-colors placeholder:text-gray-400 focus:border-teal-600 focus:ring-2 focus:ring-teal-100 ${
          error ? "border-rose-400" : "border-gray-300"
        } ${className}`}
        id={id}
        {...props}
      />
      {error && <span className="mt-1 block text-xs text-rose-700">{error}</span>}
    </label>
  );
}
