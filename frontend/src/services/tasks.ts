import type { Task, TaskCreate, TaskUpdate } from '../types/task';

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:5000';

async function request<T>(path: string, token: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error ?? `Request failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const tasksService = {
  list: (token: string, status?: string, sortBy?: string): Promise<Task[]> => {
    const params = new URLSearchParams();
    if (status) params.set('status', status);
    if (sortBy) params.set('sort_by', sortBy);
    const qs = params.toString() ? `?${params.toString()}` : '';
    return request<Task[]>(`/api/tasks${qs}`, token);
  },

  get: (token: string, id: number): Promise<Task> =>
    request<Task>(`/api/tasks/${id}`, token),

  create: (token: string, data: TaskCreate): Promise<Task> =>
    request<Task>('/api/tasks', token, { method: 'POST', body: JSON.stringify(data) }),

  update: (token: string, id: number, data: TaskUpdate): Promise<Task> =>
    request<Task>(`/api/tasks/${id}`, token, { method: 'PUT', body: JSON.stringify(data) }),

  delete: (token: string, id: number): Promise<void> =>
    request<void>(`/api/tasks/${id}`, token, { method: 'DELETE' }),

  archiveCompleted: (token: string): Promise<{ archived: number }> =>
    request<{ archived: number }>('/api/tasks/archive/completed', token, { method: 'POST' }),
};
