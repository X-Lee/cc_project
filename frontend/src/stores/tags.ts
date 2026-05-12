import { defineStore } from 'pinia'
import { ref } from 'vue'
import { tagsApi } from '@/api/tags'
import type { Tag } from '@/types/tag'

export const useTagsStore = defineStore('tags', () => {
  const tags = ref<Tag[]>([])

  async function fetchTags() {
    const { data } = await tagsApi.list()
    tags.value = data
  }

  async function createTag(name: string, color?: string) {
    const { data } = await tagsApi.create({ name, color })
    tags.value.push(data)
    return data
  }

  async function updateTag(id: number, updates: { name?: string; color?: string }) {
    const { data } = await tagsApi.update(id, updates)
    const idx = tags.value.findIndex((t) => t.id === id)
    if (idx !== -1) tags.value[idx] = data
    return data
  }

  async function deleteTag(id: number) {
    await tagsApi.delete(id)
    tags.value = tags.value.filter((t) => t.id !== id)
  }

  return { tags, fetchTags, createTag, updateTag, deleteTag }
})
