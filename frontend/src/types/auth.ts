export interface User {
  id: string
  email: string
  household_id: string | null
}

export interface AuthState {
  token: string | null
  user: User | null
}

export interface AuthContextType extends AuthState {
  login: (token: string, user: User) => void
  logout: () => void
  isAuthenticated: boolean
}
