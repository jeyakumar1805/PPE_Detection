import apiClient from "./apiClient";

export async function generateReport(payload) {
  const { data } = await apiClient.post("/report", payload);
  return data; // { report_id, status }
}

export async function getReportStatus(reportId) {
  const { data } = await apiClient.get(`/report/${reportId}`);
  return data;
}

export function getExportUrl(fromDate, toDate) {
  const params = new URLSearchParams();
  if (fromDate) params.set("from_date", fromDate);
  if (toDate) params.set("to_date", toDate);
  return `/api/v1/export?${params.toString()}`;
}
