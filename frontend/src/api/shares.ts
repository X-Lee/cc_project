import api from './index'
import type { ShareCreate, ShareInfo, ShareLink } from '@/types/share'

export const sharesApi = {
  create(data: ShareCreate) {
    return api.post<ShareInfo>('/shares', data)
  },
  listForNote(noteId: number) {
    return api.get<ShareInfo[]>(`/shares/note/${noteId}`)
  },
  revoke(shareId: number) {
    return api.delete(`/shares/${shareId}`)
  },
  generateLink(noteId: number) {
    return api.post<ShareLink>(`/shares/link/${noteId}`)
  },
  revokeLink(noteId: number) {
    return api.delete(`/shares/link/${noteId}`)
  },
}
