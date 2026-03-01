import { apiRequest } from './client'
import type { Paginated } from './attendance'

export interface WorkoutTip {
  id: number
  title: string
  content: string
  category: string
  visibility: string
  created_by: number
  created_at: string
}

export async function listWorkoutTips(params: {
  page?: number
  page_size?: number
  category?: string
}): Promise<Paginated<WorkoutTip>> {
  const q = new URLSearchParams()
  if (params.page) q.set('page', String(params.page))
  if (params.page_size) q.set('page_size', String(params.page_size))
  if (params.category) q.set('category', params.category)
  return apiRequest<Paginated<WorkoutTip>>(`/workout-tips?${q}`)
}

export async function createWorkoutTip(data: {
  title: string
  content: string
  category: string
  visibility?: string
}): Promise<WorkoutTip> {
  return apiRequest<WorkoutTip>('/workout-tips', {
    method: 'POST',
    body: JSON.stringify({ ...data, visibility: data.visibility || 'all' }),
  })
}
