import React from "react";
import { LoaderCircle } from "lucide-react";

export default function LoadingState({ label = "Loading..." }) {
  return (
    <div className="flex min-h-40 items-center justify-center gap-2 text-sm text-gray-500">
      <LoaderCircle aria-hidden="true" className="animate-spin" size={18} />
      <span>{label}</span>
    </div>
  );
}
