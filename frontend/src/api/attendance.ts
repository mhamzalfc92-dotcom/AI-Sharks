import { apiRequest } from './client'

export interface Attendance {
  id: number
  user_id: number
  check_in_time: string
  check_out_time: string | null
  notes: string | null
  marked_by_id: number | null
  created_at: string
}

export interface Paginated<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export async function checkIn(notes?: string): Promise<Attendance> {
  return apiRequest<Attendance>('/attendance/check-in', {
    method: 'POST',
    body: JSON.stringify(notes ? { notes } : {}),
  })
}

export async function markAttendance(userId: number, notes?: string): Promise<Attendance> {
  return apiRequest<Attendance>('/attendance', {
    method: 'POST',
    body: JSON.stringify({ user_id: userId, notes }),
  })
}

export async function listAttendance(params: {
  page?: number
  page_size?: number
  user_id?: number
  start_date?: string
  end_date?: string
}): Promise<Paginated<Attendance>> {
  const q = new URLSearchParams()
  if (params.page) q.set('page', String(params.page))
  if (params.page_size) q.set('page_size', String(params.page_size))
  if (params.user_id) q.set('user_id', String(params.user_id))
  if (params.start_date) q.set('start_date', params.start_date)
  if (params.end_date) q.set('end_date', params.end_date)
  return apiRequest<Paginated<Attendance>>(`/attendance?${q}`)
}

export async function getMonthlySummary(month: number, year: number, userId?: number): Promise<{
  total_visits: number
  month: number
  year: number
}> {
  const q = new URLSearchParams({ month: String(month), year: String(year) })
  if (userId) q.set('user_id', String(userId))
  return apiRequest(`/attendance/summary?${q}`)
}
