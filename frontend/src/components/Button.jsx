import React from "react";

const variants = {
  primary: "bg-teal-700 text-white hover:bg-teal-800",
  secondary: "border border-gray-300 bg-white text-gray-700 hover:bg-gray-50",
  danger: "border border-rose-200 bg-white text-rose-700 hover:bg-rose-50",
  ghost: "text-gray-600 hover:bg-gray-100 hover:text-gray-900",
};

export default function Button({
  children,
  className = "",
  icon: Icon,
  type = "button",
  variant = "primary",
  ...props
}) {
  return (
    <button
      className={`inline-flex min-h-10 items-center justify-center gap-2 rounded-md px-4 py-2 text-sm font-semibold transition-colors disabled:cursor-not-allowed disabled:opacity-50 ${variants[variant]} ${className}`}
      type={type}
      {...props}
    >
      {Icon && <Icon aria-hidden="true" size={16} />}
      {children}
    </button>
  );
}
