import { apiRequest, setTokens, clearTokens } from './client'

export interface User {
  id: number
  email: string
  full_name: string
  phone: string | null
  bio: string | null
  is_active: boolean
  role: string
  role_id: number
  trainer_id: number | null
  created_at: string
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const data = await apiRequest<LoginResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
  setTokens(data.access_token, data.refresh_token)
  return data
}

export async function register(email: string, password: string, full_name: string, phone?: string): Promise<User> {
  const body: Record<string, string> = { email, password, full_name }
  if (phone) body.phone = phone
  return apiRequest<User>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function logout(): Promise<void> {
  const refresh = localStorage.getItem('refresh_token')
  if (refresh) {
    try {
      await apiRequest('/auth/logout', {
        method: 'POST',
        body: JSON.stringify({ refresh_token: refresh }),
      })
    } catch {
      /* ignore */
    }
  }
  clearTokens()
}

export async function getMe(): Promise<User> {
  return apiRequest<User>('/auth/me')
}
