import { apiRequest } from './client'

export interface WorkoutLog {
  id: number
  user_id: number
  exercise: string
  weight_kg: number
  reps: number
  sets: number
  notes: string | null
  created_at: string
}

export interface Paginated<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface WorkoutLogCreate {
  exercise: string
  weight_kg?: number
  reps?: number
  sets?: number
  notes?: string | null
}

export async function createWorkoutLog(data: WorkoutLogCreate): Promise<WorkoutLog> {
  return apiRequest<WorkoutLog>('/workout-logs', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function listWorkoutLogs(params: {
  page?: number
  page_size?: number
}): Promise<Paginated<WorkoutLog>> {
  const q = new URLSearchParams()
  if (params.page) q.set('page', String(params.page))
  if (params.page_size) q.set('page_size', String(params.page_size))
  return apiRequest<Paginated<WorkoutLog>>(`/workout-logs?${q}`)
}

export async function deleteWorkoutLog(id: number): Promise<void> {
  return apiRequest(`/workout-logs/${id}`, { method: 'DELETE' })
}
