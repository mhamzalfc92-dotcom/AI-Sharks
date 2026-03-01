import { apiRequest } from './client'
import type { User } from './auth'
import type { Paginated } from './attendance'

export async function listUsers(params: {
  page?: number
  page_size?: number
  role?: string
  search?: string
}): Promise<Paginated<User>> {
  const q = new URLSearchParams()
  if (params.page) q.set('page', String(params.page))
  if (params.page_size) q.set('page_size', String(params.page_size))
  if (params.role) q.set('role', params.role)
  if (params.search) q.set('search', params.search)
  return apiRequest<Paginated<User>>(`/users?${q}`)
}

export async function getAssignedMembers(): Promise<User[]> {
  return apiRequest<User[]>('/users/assigned-members')
}

export async function createUser(data: {
  email: string
  password: string
  full_name: string
  role?: string
  trainer_id?: number
}): Promise<User> {
  return apiRequest<User>('/users', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}
