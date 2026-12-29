import axios from 'axios'
import {
  getAccessToken,
  getRefreshToken,
  saveTokens,
  clearTokens,
} from './authStorage'

const apiClient = axios.create({
  baseURL: `${import.meta.env.VITE_API_BASE_URL}/api/token/refresh/`,
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use(
  (config) => {
    const accessToken = getAccessToken()

    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`
    }

    return config
  },
  (error) => {
    return Promise.reject(error)
  },
)

apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    const originalRequest = error.config

    if (
      error.response?.status !== 401 ||
      originalRequest?._retry
    ) {
      return Promise.reject(error)
    }

    originalRequest._retry = true

    const refreshToken = getRefreshToken()

    if (!refreshToken) {
      clearTokens()
      window.location.href = '/login'

      return Promise.reject(error)
    }

    try {
      const response = await axios.post<{
        access: string
      }>(
        `${import.meta.env.VITE_API_BASE_URL}/token/refresh/`,
        {
          refresh: refreshToken,
        },
      )

      const newAccessToken = response.data.access

      saveTokens(
        newAccessToken,
        refreshToken,
      )

      originalRequest.headers.Authorization =
        `Bearer ${newAccessToken}`

      return apiClient(originalRequest)
    } catch (refreshError) {
      clearTokens()

      window.location.href = '/login'

      return Promise.reject(refreshError)
    }
  },
)

export default apiClient