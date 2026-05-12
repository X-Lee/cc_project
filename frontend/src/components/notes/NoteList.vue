<template>
  <div class="note-list">
    <div v-if="loading" class="empty-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
    <div v-else-if="notes.length === 0" class="empty-state">
      <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14,2 14,8 20,8"/></svg>
      <h3>暂无笔记</h3>
      <p>点击「新建笔记」开始写作</p>
    </div>
    <div v-else class="notes-grid">
      <NoteCard
        v-for="note in notes"
        :key="note.id"
        :note="note"
        @click="$emit('select', note.id)"
        @toggleFavorite="$emit('toggleFavorite', note.id)"
        @togglePin="$emit('togglePin', note.id)"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Note } from '@/types/note'
import NoteCard from './NoteCard.vue'

defineProps<{
  notes: Note[]
  loading: boolean
}>()

defineEmits<{
  select: [id: number]
  toggleFavorite: [id: number]
  togglePin: [id: number]
}>()
</script>

<style scoped>
.notes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
  padding: 16px;
}

@media (max-width: 768px) {
  .notes-grid {
    grid-template-columns: 1fr;
    gap: 12px;
    padding: 12px;
  }
}
</style>
