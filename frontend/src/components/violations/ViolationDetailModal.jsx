import { useState } from "react";
import { X } from "lucide-react";
import Button from "../common/Button";
import Badge from "../common/Badge";
import { formatDateTime, formatConfidence } from "../../utils/formatters";
import { SEVERITY_COLORS, STATUS_COLORS } from "../../utils/constants";
import { useUpdateViolation } from "../../hooks/useViolations";

export default function ViolationDetailModal({ violation, onClose }) {
  const [remarks, setRemarks] = useState(violation.remarks ?? "");
  const { mutate, isPending } = useUpdateViolation();

  function handleStatusChange(status) {
    mutate(
      { violationId: violation.violation_id, payload: { status, remarks } },
      { onSuccess: onClose }
    );
  }

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
      <div className="glass-card w-full max-w-lg p-6 relative">
        <button onClick={onClose} className="absolute top-4 right-4 text-gray-400 hover:text-gray-100">
          <X size={18} />
        </button>

        <h2 className="text-lg font-medium text-gray-50 mb-1">{violation.violation_type}</h2>
        <p className="text-xs text-gray-500 mb-4">{formatDateTime(violation.timestamp)}</p>

        <div className="flex gap-2 mb-4">
          <Badge label={violation.severity} colorClasses={SEVERITY_COLORS[violation.severity]} />
          <Badge label={violation.status} colorClasses={STATUS_COLORS[violation.status]} />
        </div>

        <div className="aspect-video bg-surface-2 rounded-lg flex items-center justify-center text-xs text-gray-600 mb-4">
          {violation.image_url ? (
            <img src={violation.image_url} alt="Violation screenshot" className="w-full h-full object-cover rounded-lg" />
          ) : (
            "No screenshot available (mock mode)"
          )}
        </div>

        <div className="grid grid-cols-2 gap-3 text-xs text-gray-400 mb-4">
          <div>Camera: <span className="text-gray-200">{violation.camera_id}</span></div>
          <div>Confidence: <span className="text-gray-200">{formatConfidence(violation.confidence)}</span></div>
        </div>

        <label className="text-xs text-gray-400 mb-1.5 block">Remarks</label>
        <textarea
          value={remarks}
          onChange={(e) => setRemarks(e.target.value)}
          rows={3}
          className="w-full bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-100 focus:outline-none focus:border-accent mb-4"
        />

        <div className="flex gap-2 justify-end">
          <Button variant="secondary" disabled={isPending} onClick={() => handleStatusChange("acknowledged")}>
            Acknowledge
          </Button>
          <Button disabled={isPending} onClick={() => handleStatusChange("resolved")}>
            Resolve
          </Button>
        </div>
      </div>
    </div>
  );
}
