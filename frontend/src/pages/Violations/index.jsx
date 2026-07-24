import { useState } from "react";
import PageWrapper from "../../components/layout/PageWrapper";
import Card from "../../components/common/Card";
import Badge from "../../components/common/Badge";
import Loader from "../../components/common/Loader";
import ViolationDetailModal from "../../components/violations/ViolationDetailModal";
import { useViolations } from "../../hooks/useViolations";
import { formatDateTime, formatConfidence } from "../../utils/formatters";
import { SEVERITY_COLORS, STATUS_COLORS } from "../../utils/constants";

export default function Violations() {
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [selected, setSelected] = useState(null);

  const { data, isLoading } = useViolations({
    page,
    page_size: 15,
    ...(statusFilter ? { status: statusFilter } : {}),
  });

  const totalPages = data ? Math.ceil(data.total / data.page_size) : 1;

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold text-gray-50">Violations</h1>
        <select
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value);
            setPage(1);
          }}
          className="bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-accent"
        >
          <option value="">All statuses</option>
          <option value="open">Open</option>
          <option value="acknowledged">Acknowledged</option>
          <option value="resolved">Resolved</option>
        </select>
      </div>

      <Card className="p-0 overflow-hidden">
        {isLoading ? (
          <Loader label="Loading violations..." />
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-gray-500 border-b border-surface-border">
                <th className="px-5 py-3 font-medium">Type</th>
                <th className="px-5 py-3 font-medium">Camera</th>
                <th className="px-5 py-3 font-medium">Time</th>
                <th className="px-5 py-3 font-medium">Confidence</th>
                <th className="px-5 py-3 font-medium">Severity</th>
                <th className="px-5 py-3 font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              {data?.items?.map((v) => (
                <tr
                  key={v.violation_id}
                  onClick={() => setSelected(v)}
                  className="border-b border-surface-border/60 hover:bg-surface-2/50 cursor-pointer transition-colors"
                >
                  <td className="px-5 py-3 text-gray-200">{v.violation_type}</td>
                  <td className="px-5 py-3 text-gray-400">{v.camera_id}</td>
                  <td className="px-5 py-3 text-gray-400">{formatDateTime(v.timestamp)}</td>
                  <td className="px-5 py-3 text-gray-400">{formatConfidence(v.confidence)}</td>
                  <td className="px-5 py-3">
                    <Badge label={v.severity} colorClasses={SEVERITY_COLORS[v.severity]} />
                  </td>
                  <td className="px-5 py-3">
                    <Badge label={v.status} colorClasses={STATUS_COLORS[v.status]} />
                  </td>
                </tr>
              ))}
              {data?.items?.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-5 py-10 text-center text-gray-500 text-xs">
                    No violations match this filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        )}
      </Card>

      {data && data.total > 0 && (
        <div className="flex items-center justify-between mt-4 text-xs text-gray-500">
          <span>
            Page {data.page} of {totalPages} ({data.total} total)
          </span>
          <div className="flex gap-2">
            <button
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
              className="px-3 py-1.5 rounded-lg bg-surface-2 border border-surface-border disabled:opacity-40"
            >
              Previous
            </button>
            <button
              disabled={page >= totalPages}
              onClick={() => setPage((p) => p + 1)}
              className="px-3 py-1.5 rounded-lg bg-surface-2 border border-surface-border disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {selected && <ViolationDetailModal violation={selected} onClose={() => setSelected(null)} />}
    </PageWrapper>
  );
}
