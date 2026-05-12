export interface Tag {
  id: number
  name: string
  color: string
  user_id: number
  note_count: number
}

export interface TagCreate {
  name: string
  color?: string
}
