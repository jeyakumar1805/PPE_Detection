import apiClient from "./apiClient";

export async function fetchViolations(params = {}) {
  const { data } = await apiClient.get("/violations", { params });
  return data; // { items, total, page, page_size }
}

export async function fetchViolationById(violationId) {
  const { data } = await apiClient.get(`/violations/${violationId}`);
  return data;
}

export async function updateViolation(violationId, payload) {
  const { data } = await apiClient.patch(`/violations/${violationId}`, payload);
  return data;
}

export async function fetchStats(days = 7) {
  const { data } = await apiClient.get("/stats", { params: { days } });
  return data;
}

export async function fetchCameras() {
  const { data } = await apiClient.get("/cameras");
  return data;
}

export async function fetchSystemHealth() {
  const { data } = await apiClient.get("/system");
  return data;
}
