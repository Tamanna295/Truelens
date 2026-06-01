import React from "react";

export default function Card({ children, className = "" }) {
  return (
    <section
      className={`rounded-md border border-gray-200 bg-white shadow-sm ${className}`}
    >
      {children}
    </section>
  );
}
