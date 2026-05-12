export interface ShareCreate {
  note_id: number
  shared_with_username: string
  permission?: string
}

export interface ShareInfo {
  id: number
  note_id: number
  owner_id: number
  shared_with_id: number | null
  shared_with_username: string | null
  permission: string
  created_at: string
}

export interface ShareLink {
  share_token: string
  url: string
}
