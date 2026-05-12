import { defineStore } from 'pinia'
import { ref } from 'vue'
import { notesApi, type NoteListParams } from '@/api/notes'
import type { Note } from '@/types/note'

export const useNotesStore = defineStore('notes', () => {
  const notes = ref<Note[]>([])
  const currentNote = ref<Note | null>(null)
  const totalCount = ref(0)
  const currentPage = ref(1)
  const totalPages = ref(0)
  const isLoading = ref(false)

  async function fetchNotes(params?: NoteListParams) {
    isLoading.value = true
    try {
      const { data } = await notesApi.list(params)
      notes.value = data.items
      totalCount.value = data.total
      currentPage.value = data.page
      totalPages.value = data.pages
    } finally {
      isLoading.value = false
    }
  }

  async function fetchNote(id: number) {
    const { data } = await notesApi.get(id)
    currentNote.value = data
    return data
  }

  async function createNote(title: string, content: string = '', tag_ids?: number[]) {
    const { data } = await notesApi.create({ title, content, tag_ids })
    return data
  }

  async function updateNote(id: number, updates: { title?: string; content?: string; tag_ids?: number[] }) {
    const { data } = await notesApi.update(id, updates)
    currentNote.value = data
    const idx = notes.value.findIndex((n) => n.id === id)
    if (idx !== -1) notes.value[idx] = data
    return data
  }

  async function deleteNote(id: number) {
    await notesApi.delete(id)
    notes.value = notes.value.filter((n) => n.id !== id)
    if (currentNote.value?.id === id) currentNote.value = null
  }

  async function toggleFavorite(id: number) {
    const { data } = await notesApi.toggleFavorite(id)
    const idx = notes.value.findIndex((n) => n.id === id)
    if (idx !== -1) notes.value[idx] = data
    if (currentNote.value?.id === id) currentNote.value = data
    return data
  }

  async function togglePin(id: number) {
    const { data } = await notesApi.togglePin(id)
    const idx = notes.value.findIndex((n) => n.id === id)
    if (idx !== -1) notes.value[idx] = data
    if (currentNote.value?.id === id) currentNote.value = data
    return data
  }

  return {
    notes, currentNote, totalCount, currentPage, totalPages, isLoading,
    fetchNotes, fetchNote, createNote, updateNote, deleteNote, toggleFavorite, togglePin,
  }
})
