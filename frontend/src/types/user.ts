export interface User {
  id: number
  username: string
  email: string
  avatar_url: string | null
  is_active: boolean
  created_at: string
}

export interface LoginData {
  email: string
  password: string
}

export interface RegisterData {
  username: string
  email: string
  password: string
}

export interface Token {
  access_token: string
  token_type: string
  user: User
}
