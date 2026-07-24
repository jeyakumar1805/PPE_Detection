import apiClient from "./apiClient";

export async function login(username, password) {
  const { data } = await apiClient.post("/auth/login", { username, password });
  return data; // { access_token, token_type, expires_in }
}

export async function getCurrentUser() {
  const { data } = await apiClient.get("/auth/me");
  return data;
}
