
import apiClient from './api'
import {
  saveTokens,
  getRefreshToken,
  clearTokens,
} from './authStorage'

interface LoginResponse {
  access: string
  refresh: string
}

export interface RegisterData {
  first_name: string
  last_name: string
  username: string
  email: string
  password: string
  password_confirm: string
}

export interface UserProfile {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  profile_image: string | null
  created_at: string
}

export const register = async (
  data: RegisterData,
): Promise<void> => {
  await apiClient.post('/register/', data)
}

export const login = async (
  username: string,
  password: string,
): Promise<LoginResponse> => {
  const response = await apiClient.post<LoginResponse>(
    '/token/',
    {
      username,
      password,
    },
  )

  const { access, refresh } = response.data

  saveTokens(access, refresh)

  return response.data
}

export const getUserProfile = async (): Promise<UserProfile> => {
  const response = await apiClient.get<UserProfile>('/profile/')
  return response.data
}

export const refreshAccessToken = async (): Promise<string> => {
  const refreshToken = getRefreshToken()

  if (!refreshToken) {
    throw new Error('No refresh token available.')
  }

  const response = await apiClient.post<{
    access: string
  }>(
    '/token/refresh/',
    {
      refresh: refreshToken,
    },
  )

  const newAccessToken = response.data.access

  localStorage.setItem(
    'cryptovision_access_token',
    newAccessToken,
  )

  return newAccessToken
}

export const logout = (): void => {
  clearTokens()
}
