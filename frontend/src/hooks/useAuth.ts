import { useCallback, useState } from 'react'
import {
  getAccessToken,
  clearTokens,
} from '../services/authStorage'

export const useAuth = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(
    Boolean(getAccessToken()),
  )

  const logout = useCallback(() => {
    clearTokens()
    setIsAuthenticated(false)
    window.location.href = '/login'
  }, [])

  return {
    isAuthenticated,
    logout,
  }
}