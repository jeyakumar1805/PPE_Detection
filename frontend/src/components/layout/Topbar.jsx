import { useQuery } from "@tanstack/react-query";
import { Bell, Wifi, WifiOff } from "lucide-react";
import { fetchSystemHealth } from "../../services/violationService";
import { useAuth } from "../../hooks/useAuth";

export default function Topbar() {
  const { user } = useAuth();
  const { data: health } = useQuery({
    queryKey: ["system-health"],
    queryFn: fetchSystemHealth,
    refetchInterval: 15000,
  });

  const isHealthy = health?.status === "healthy";

  return (
    <header className="h-16 border-b border-surface-border bg-surface-1/60 backdrop-blur-xs flex items-center justify-between px-6 sticky top-0 z-10">
      <div className="flex items-center gap-2 text-sm">
        {isHealthy ? (
          <span className="flex items-center gap-1.5 text-success">
            <Wifi size={15} /> System online
          </span>
        ) : (
          <span className="flex items-center gap-1.5 text-danger">
            <WifiOff size={15} /> Connecting...
          </span>
        )}
      </div>

      <div className="flex items-center gap-4">
        <button className="text-gray-400 hover:text-gray-100 transition-colors">
          <Bell size={18} />
        </button>
        <div className="w-8 h-8 rounded-full bg-accent/20 text-accent flex items-center justify-center text-sm font-medium">
          {user?.username?.[0]?.toUpperCase() ?? "U"}
        </div>
      </div>
    </header>
  );
}
