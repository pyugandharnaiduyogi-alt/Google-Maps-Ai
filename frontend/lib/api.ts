export type TripRequest = {
  origin: string;
  destination: string;
  duration_days: number;
  budget: number;
  interests: string;
};

export type Stop = {
  name: string;
  type: string;
  duration: string;
};

export type TripPlan = {
  title: string;
  summary: string;
  source: string;
  warnings: string[];
  estimated_cost: number;
  days: Array<{
    day: number;
    theme: string;
    route: string;
    stops: Stop[];
    estimated_cost: number;
  }>;
};

export type SavedTrip = TripPlan & {
  id: number;
  origin: string;
  destination: string;
  duration_days: number;
  budget: number;
  interests: string;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL || "/api";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(body.detail || "Request failed");
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export function authRequest(path: "/auth/register" | "/auth/login", email: string, password: string) {
  return request<{ access_token: string; email: string }>(path, {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function planTrip(payload: TripRequest) {
  return request<TripPlan>("/trips/plan", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function saveTrip(payload: TripRequest, token: string) {
  return request<SavedTrip>("/trips", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload),
  });
}

export function savedTrips(token: string) {
  return request<SavedTrip[]>("/trips", {
    headers: { Authorization: `Bearer ${token}` },
  });
}

export function deleteTrip(id: number, token: string) {
  return request<void>(`/trips/${id}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
}

export function renameTrip(id: number, title: string, token: string) {
  return request<SavedTrip>(`/trips/${id}`, {
    method: "PATCH",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify({ title }),
  });
}

