/**
 * Future API Client Boundary (Phase 2+)
 *
 * Phase 1 runs strictly against local mock services (src/services/mock/).
 * Do NOT claim or simulate live backend connectivity.
 */

export const API_CONFIG = {
  baseUrl: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1',
  mode: (import.meta.env.VITE_DATA_SOURCE_MODE as string | undefined) ?? 'mock',
  isConnected: false,
} as const;

export class BackendNotConnectedError extends Error {
  constructor(endpoint: string) {
    super(
      `[Phase 1 Boundary] Backend API is not connected (${endpoint}). Use mock researchService instead.`,
    );
    this.name = 'BackendNotConnectedError';
  }
}

export async function apiRequest<T>(_endpoint: string): Promise<T> {
  throw new BackendNotConnectedError(_endpoint);
}
