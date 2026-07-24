import { NavLink } from "react-router-dom";
import { LayoutDashboard, Video, ShieldAlert, FileBarChart, Settings as SettingsIcon, LogOut, HardHat } from "lucide-react";
import { ROUTES } from "../../utils/constants";
import { useAuth } from "../../hooks/useAuth";

const NAV_ITEMS = [
  { to: ROUTES.DASHBOARD, label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: ROUTES.LIVE, label: "Live monitoring", icon: Video },
  { to: ROUTES.VIOLATIONS, label: "Violations", icon: ShieldAlert },
  { to: ROUTES.REPORTS, label: "Reports", icon: FileBarChart },
  { to: ROUTES.SETTINGS, label: "Settings", icon: SettingsIcon },
];

export default function Sidebar() {
  const { logout } = useAuth();

  return (
    <aside className="w-60 shrink-0 h-screen sticky top-0 border-r border-surface-border bg-surface-1/60 backdrop-blur-xs flex flex-col">
      <div className="flex items-center gap-2 px-5 py-5">
        <HardHat className="text-accent" size={22} />
        <span className="font-semibold text-gray-50 text-sm">PPE Monitor</span>
      </div>

      <nav className="flex-1 px-3 space-y-1">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                isActive
                  ? "bg-accent/15 text-accent"
                  : "text-gray-400 hover:text-gray-100 hover:bg-surface-2"
              }`
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>

      <button
        onClick={logout}
        className="flex items-center gap-3 px-3 py-2.5 mx-3 mb-5 rounded-lg text-sm text-gray-400 hover:text-danger hover:bg-danger/10 transition-colors"
      >
        <LogOut size={18} />
        Logout
      </button>
    </aside>
  );
}
