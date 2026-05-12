import api from './index'
import type { Tag, TagCreate } from '@/types/tag'

export const tagsApi = {
  list() {
    return api.get<Tag[]>('/tags')
  },
  create(data: TagCreate) {
    return api.post<Tag>('/tags', data)
  },
  update(id: number, data: Partial<TagCreate>) {
    return api.put<Tag>(`/tags/${id}`, data)
  },
  delete(id: number) {
    return api.delete(`/tags/${id}`)
  },
}
