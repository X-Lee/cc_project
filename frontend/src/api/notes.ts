import api from './index'
import type { Note, NoteCreate, NoteUpdate, NoteList } from '@/types/note'

export interface NoteListParams {
  page?: number
  per_page?: number
  sort_by?: string
  order?: string
  tag_id?: number
  search?: string
  favorites_only?: boolean
  pinned_only?: boolean
}

export const notesApi = {
  list(params?: NoteListParams) {
    return api.get<NoteList>('/notes', { params })
  },
  get(id: number) {
    return api.get<Note>(`/notes/${id}`)
  },
  create(data: NoteCreate) {
    return api.post<Note>('/notes', data)
  },
  update(id: number, data: NoteUpdate) {
    return api.put<Note>(`/notes/${id}`, data)
  },
  delete(id: number) {
    return api.delete(`/notes/${id}`)
  },
  toggleFavorite(id: number) {
    return api.patch<Note>(`/notes/${id}/favorite`)
  },
  togglePin(id: number) {
    return api.patch<Note>(`/notes/${id}/pin`)
  },
  export(id: number) {
    return api.get(`/notes/${id}/export`, { responseType: 'blob' })
  },
  sharedWithMe(params?: { page?: number; per_page?: number }) {
    return api.get<NoteList>('/notes/shared-with-me', { params })
  },
  getPublic(shareToken: string) {
    return api.get<Note>(`/notes/public/${shareToken}`)
  },
  count() {
    return api.get<{ total: number; favorites: number; pinned: number; shared: number }>('/notes/count')
  },
  importMd(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<Note>('/notes/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}
