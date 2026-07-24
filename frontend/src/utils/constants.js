export const ROUTES = {
  LOGIN: "/login",
  DASHBOARD: "/",
  LIVE: "/live",
  VIOLATIONS: "/violations",
  REPORTS: "/reports",
  SETTINGS: "/settings",
};

export const VIOLATION_STATUS = {
  OPEN: "open",
  ACKNOWLEDGED: "acknowledged",
  RESOLVED: "resolved",
};

export const SEVERITY_COLORS = {
  high: { text: "text-danger", bg: "bg-danger/15", border: "border-danger/40" },
  medium: { text: "text-warning", bg: "bg-warning/15", border: "border-warning/40" },
  low: { text: "text-success", bg: "bg-success/15", border: "border-success/40" },
};

export const STATUS_COLORS = {
  open: { text: "text-danger", bg: "bg-danger/15" },
  acknowledged: { text: "text-warning", bg: "bg-warning/15" },
  resolved: { text: "text-success", bg: "bg-success/15" },
};

export const AUTH_TOKEN_KEY = "ppe_access_token";
