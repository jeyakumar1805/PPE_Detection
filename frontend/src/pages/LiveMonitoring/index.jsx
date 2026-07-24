import { useEffect, useRef } from "react";
import { toast } from "react-toastify";
import { Radio } from "lucide-react";
import PageWrapper from "../../components/layout/PageWrapper";
import Card from "../../components/common/Card";
import { useWebSocket } from "../../hooks/useWebSocket";
import { formatConfidence, timeAgo } from "../../utils/formatters";

const VIOLATION_CLASSES = new Set([
  "No Hard Hat",
  "No Vest",
  "No Gloves",
  "No Mask",
  "No Goggles",
  "Fall Detected",
]);

export default function LiveMonitoring() {
  const { frames, status } = useWebSocket(15);
  const lastToastedRef = useRef(new Set());

  useEffect(() => {
    const latest = frames[0];
    if (!latest) return;

    const hasViolation = latest.detections.some((d) => VIOLATION_CLASSES.has(d.class));
    const key = `${latest.camera_id}-${latest.timestamp}`;

    if (hasViolation && !lastToastedRef.current.has(key)) {
      lastToastedRef.current.add(key);
      toast.error(`Violation detected on ${latest.camera_id}`);
    }
  }, [frames]);

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold text-gray-50">Live monitoring</h1>
        <div className="flex items-center gap-1.5 text-xs">
          <Radio size={14} className={status === "open" ? "text-success" : "text-danger"} />
          <span className={status === "open" ? "text-success" : "text-danger"}>
            {status === "open" ? "Streaming" : "Reconnecting..."}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {frames.map((frame, idx) => {
          const violations = frame.detections.filter((d) => VIOLATION_CLASSES.has(d.class));
          return (
            <Card key={`${frame.camera_id}-${frame.timestamp}-${idx}`}>
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-medium text-gray-200">{frame.camera_id}</span>
                <span className="text-xs text-gray-500">{timeAgo(frame.timestamp)}</span>
              </div>

              <div className="aspect-video bg-surface-2 rounded-lg flex items-center justify-center text-xs text-gray-600 mb-3">
                Camera feed placeholder
              </div>

              <div className="space-y-1.5">
                {frame.detections.map((d, i) => (
                  <div key={i} className="flex items-center justify-between text-xs">
                    <span className={VIOLATION_CLASSES.has(d.class) ? "text-danger" : "text-gray-400"}>
                      {d.class}
                    </span>
                    <span className="text-gray-500">{formatConfidence(d.confidence)}</span>
                  </div>
                ))}
              </div>

              {violations.length > 0 && (
                <div className="mt-3 pt-3 border-t border-surface-border text-xs text-danger">
                  {violations.length} violation{violations.length > 1 ? "s" : ""} detected
                </div>
              )}
            </Card>
          );
        })}

        {frames.length === 0 && (
          <p className="text-sm text-gray-500 col-span-full text-center py-16">
            Waiting for live detection frames...
          </p>
        )}
      </div>
    </PageWrapper>
  );
}
