export interface TagBrief {
  id: number
  name: string
  color: string
}

export interface Note {
  id: number
  title: string
  content: string
  user_id: number
  is_favorited: boolean
  is_pinned: boolean
  is_public: boolean
  share_token: string | null
  created_at: string
  updated_at: string
  tags: TagBrief[]
  owner_name: string | null
}

export interface NoteCreate {
  title: string
  content?: string
  tag_ids?: number[]
}

export interface NoteUpdate {
  title?: string
  content?: string
  tag_ids?: number[]
}

export interface NoteList {
  items: Note[]
  total: number
  page: number
  per_page: number
  pages: number
}
