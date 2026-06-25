import type { AllocationResult, Leaderboard, SystemInfo } from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`${path} ${res.status}`);
  return res.json();
}

export const api = {
  getSystem: () => getJson<SystemInfo>('/coordinator/system'),

  getLeaderboard: () => getJson<Leaderboard>('/coordinator/leaderboard'),

  allocate: async (body: { prompt?: string; capital: number; risk: string }): Promise<AllocationResult> => {
    const res = await fetch(`${API_BASE}/coordinator/allocate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(`allocate ${res.status}`);
    return res.json();
  },
};
