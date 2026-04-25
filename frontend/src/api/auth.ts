import apiClient from './client'
import type { User } from '../types/auth'

export interface AuthResponse {
  token: string
  user: User
}

export interface AuthError {
  error: string
  code: string
}

export async function register(email: string, password: string): Promise<AuthResponse> {
  const response = await apiClient.post<AuthResponse>('/auth/register', {
    email,
    password,
  })
  return response.data
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  const response = await apiClient.post<AuthResponse>('/auth/login', {
    email,
    password,
  })
  return response.data
}
