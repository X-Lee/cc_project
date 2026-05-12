import api from './index'
import type { LoginData, RegisterData, Token, User } from '@/types/user'

export const authApi = {
  login(data: LoginData) {
    return api.post<Token>('/auth/login', data)
  },
  register(data: RegisterData) {
    return api.post<Token>('/auth/register', data)
  },
  refresh() {
    return api.post<Token>('/auth/refresh')
  },
  getMe() {
    return api.get<User>('/auth/me')
  },
  updateProfile(data: Partial<User>) {
    return api.put<User>('/auth/profile', data)
  },
  changePassword(data: { old_password: string; new_password: string }) {
    return api.put('/auth/password', data)
  },
  searchUsers(q: string) {
    return api.get<User[]>('/auth/users/search', { params: { q } })
  },
}
