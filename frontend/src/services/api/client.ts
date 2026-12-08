import { usePlatformStore } from '../../stores/usePlatformStore';

/**
 * Phase 2 FastAPI Client Boundary
 * Strictly separates HTTP transport from local mock services (src/services/mock/).
 */
export const API_CONFIG = {
  baseUrl: import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1',
  healthUrl:
    (import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1').replace(
      /\/api\/v1\/?$/,
      '',
    ) + '/health',
} as const;

export class ApiClientError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = 'ApiClientError';
    this.status = status;
  }
}

export async function apiRequest<T>(
  endpoint: string,
  options?: { method?: 'GET' | 'POST'; body?: unknown },
): Promise<T> {
  const { roleContext, authToken, setBackendReachable, clearAuthSession, setAuthNotice } =
    usePlatformStore.getState();

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };
  if (authToken) {
    headers.Authorization = `Bearer ${authToken}`;
  } else {
    headers['X-SDG-Role'] = roleContext;
  }

  const res = await fetch(`${API_CONFIG.baseUrl}${endpoint}`, {
    method: options?.method ?? 'GET',
    headers,
    body: options?.body !== undefined ? JSON.stringify(options.body) : undefined,
  });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const errJson = (await res.json()) as { detail?: string };
      if (errJson.detail) detail = errJson.detail;
    } catch {
      // ignore non-json error body
    }

    if (res.status === 401 && endpoint !== '/auth/login') {
      if (authToken) {
        clearAuthSession('Session expired or revoked. Please sign in again.');
      } else {
        setAuthNotice('Authentication required. Please sign in on the Settings page.');
      }
    }

    throw new ApiClientError(res.status, detail);
  }

  setBackendReachable(true);
  return (await res.json()) as T;
}

export async function probeBackendHealth(): Promise<boolean> {
  try {
    const res = await fetch(API_CONFIG.healthUrl);
    const ok = res.ok;
    usePlatformStore.getState().setBackendReachable(ok);
    return ok;
  } catch {
    usePlatformStore.getState().setBackendReachable(false);
    return false;
  }
}
