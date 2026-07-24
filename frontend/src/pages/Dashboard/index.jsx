import { useQuery } from "@tanstack/react-query";
import { ShieldAlert, ShieldCheck, Camera, TrendingUp } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import PageWrapper from "../../components/layout/PageWrapper";
import StatCard from "../../components/common/StatCard";
import Card from "../../components/common/Card";
import Badge from "../../components/common/Badge";
import Loader from "../../components/common/Loader";
import { fetchStats, fetchViolations } from "../../services/violationService";
import { formatDateTime } from "../../utils/formatters";
import { SEVERITY_COLORS } from "../../utils/constants";

export default function Dashboard() {
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ["stats", 7],
    queryFn: () => fetchStats(7),
    refetchInterval: 10000,
  });

  const { data: recentViolations, isLoading: violationsLoading } = useQuery({
    queryKey: ["violations", { page: 1, page_size: 5 }],
    queryFn: () => fetchViolations({ page: 1, page_size: 5 }),
    refetchInterval: 10000,
  });

  const chartData = stats
    ? Object.entries(stats.by_type).map(([type, count]) => ({ type, count }))
    : [];

  return (
    <PageWrapper>
      <h1 className="text-xl font-semibold text-gray-50 mb-6">Dashboard</h1>

      {statsLoading ? (
        <Loader label="Loading stats..." />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <StatCard icon={ShieldAlert} label="Violations today" value={stats?.total_violations_today ?? 0} accent="text-danger" />
          <StatCard icon={ShieldCheck} label="Compliance rate" value={`${stats?.compliance_pct ?? 0}%`} accent="text-success" />
          <StatCard icon={Camera} label="Active cameras" value={3} accent="text-accent" />
          <StatCard icon={TrendingUp} label="Trend window" value={`${stats?.window_days ?? 7}d`} accent="text-warning" />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card className="lg:col-span-2">
          <h2 className="text-sm font-medium text-gray-200 mb-4">Violations by type</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#262C3A" />
              <XAxis dataKey="type" tick={{ fill: "#9CA3AF", fontSize: 12 }} />
              <YAxis tick={{ fill: "#9CA3AF", fontSize: 12 }} allowDecimals={false} />
              <Tooltip contentStyle={{ background: "#1A1F2B", border: "1px solid #262C3A", borderRadius: 8 }} />
              <Bar dataKey="count" fill="#5B7FFF" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        <Card>
          <h2 className="text-sm font-medium text-gray-200 mb-4">Recent alerts</h2>
          {violationsLoading ? (
            <Loader label="Loading alerts..." />
          ) : (
            <div className="space-y-3">
              {recentViolations?.items?.map((v) => (
                <div key={v.violation_id} className="flex items-center justify-between text-sm">
                  <div>
                    <div className="text-gray-200">{v.violation_type}</div>
                    <div className="text-xs text-gray-500">{formatDateTime(v.timestamp)}</div>
                  </div>
                  <Badge label={v.severity} colorClasses={SEVERITY_COLORS[v.severity]} />
                </div>
              ))}
              {recentViolations?.items?.length === 0 && (
                <p className="text-xs text-gray-500">No recent violations.</p>
              )}
            </div>
          )}
        </Card>
      </div>
    </PageWrapper>
  );
}
