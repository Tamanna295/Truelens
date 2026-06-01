import React from "react";
import { ShieldCheck } from "lucide-react";

export default function AuthShell({ children, description, title }) {
  return (
    <main className="grid min-h-screen place-items-center bg-gray-100 px-4 py-8">
      <div className="w-full max-w-md">
        <div className="mb-6 flex items-center gap-3">
          <span className="rounded-md bg-teal-700 p-2 text-white">
            <ShieldCheck aria-hidden="true" size={22} />
          </span>
          <div>
            <p className="text-lg font-bold text-gray-950">TrueLens</p>
            <p className="text-xs text-gray-500">Verification workspace</p>
          </div>
        </div>
        <div className="rounded-md border border-gray-200 bg-white p-6 shadow-sm">
          <h1 className="text-xl font-bold text-gray-950">{title}</h1>
          <p className="mt-1 text-sm text-gray-600">{description}</p>
          <div className="mt-6">{children}</div>
        </div>
      </div>
    </main>
  );
}
