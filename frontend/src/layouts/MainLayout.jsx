import React from "react";
import {
  FileImage,
  FileText,
  History,
  LayoutDashboard,
  LogOut,
  ShieldCheck,
} from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";
import Button from "../components/Button";
import { useAuth } from "../hooks/useAuth";

const navItems = [
  { icon: LayoutDashboard, label: "Dashboard", to: "/dashboard" },
  { icon: FileText, label: "News analyzer", to: "/news" },
  { icon: FileImage, label: "Image analyzer", to: "/images" },
  { icon: History, label: "History", to: "/history" },
];

function Navigation() {
  return navItems.map(({ icon: Icon, label, to }) => (
    <NavLink
      className={({ isActive }) =>
        `flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
          isActive
            ? "bg-teal-50 text-teal-800"
            : "text-gray-600 hover:bg-gray-100 hover:text-gray-950"
        }`
      }
      key={to}
      to={to}
    >
      <Icon aria-hidden="true" size={17} />
      <span>{label}</span>
    </NavLink>
  ));
}

export default function MainLayout() {
  const { logout, user } = useAuth();

  return (
    <div className="min-h-screen bg-gray-100 text-gray-900">
      <header className="border-b border-gray-200 bg-white">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2">
            <span className="rounded-md bg-teal-700 p-2 text-white">
              <ShieldCheck aria-hidden="true" size={20} />
            </span>
            <div>
              <p className="font-bold text-gray-950">TrueLens</p>
              <p className="text-xs text-gray-500">Verification workspace</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-gray-600 sm:inline">
              {user?.full_name}
            </span>
            <Button icon={LogOut} onClick={logout} variant="ghost">
              Sign out
            </Button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl grid-cols-1 gap-0 sm:px-6 lg:grid-cols-[220px_1fr]">
        <aside className="border-b border-gray-200 bg-white p-3 lg:min-h-[calc(100vh-64px)] lg:border-b-0 lg:border-r">
          <nav className="flex gap-1 overflow-x-auto lg:flex-col">
            <Navigation />
          </nav>
        </aside>
        <main className="min-w-0 p-4 sm:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
