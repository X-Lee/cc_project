<template>
  <div class="note-card" @click="$emit('click')">
    <div class="card-header">
      <h3 class="card-title">{{ note.title || '无标题' }}</h3>
      <div class="card-actions">
        <button
          class="icon-btn"
          :class="{ active: note.is_pinned }"
          @click.stop="$emit('togglePin')"
          title="置顶"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" :stroke="note.is_pinned ? 'var(--primary)' : 'currentColor'" stroke-width="2"><path d="m15 4.5-8 8L4 10l-.5.5 5 5 .5-.5-2.5-3 8-8"/><line x1="9" y1="15" x2="4.5" y2="19.5"/></svg>
        </button>
        <button
          class="icon-btn"
          :class="{ active: note.is_favorited }"
          @click.stop="$emit('toggleFavorite')"
          title="收藏"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" :fill="note.is_favorited ? '#F59E0B' : 'none'" :stroke="note.is_favorited ? '#F59E0B' : 'currentColor'" stroke-width="2"><path d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
        </button>
      </div>
    </div>
    <p class="card-content">{{ contentPreview }}</p>
    <div class="card-footer">
      <div class="card-tags">
        <span
          v-for="tag in note.tags"
          :key="tag.id"
          class="tag-chip"
          :style="{ background: tag.color }"
        >{{ tag.name }}</span>
      </div>
      <time class="card-time">{{ formatDate(note.updated_at) }}</time>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Note } from '@/types/note'

const props = defineProps<{ note: Note }>()
defineEmits<{
  click: []
  toggleFavorite: []
  togglePin: []
}>()

const contentPreview = computed(() => {
  const text = props.note.content
    .replace(/[#*`\[\]()>_~|\\-]/g, '')
    .replace(/!\[.*?\]\(.*?\)/g, '')
    .replace(/\n+/g, ' ')
    .trim()
  return text.length > 120 ? text.slice(0, 120) + '...' : text
})

function formatDate(dateStr: string) {
  const normalized = dateStr.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(dateStr) ? dateStr : dateStr + 'Z'
  const date = new Date(normalized)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`
  return date.toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.note-card {
  background: #fff;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  padding: 16px;
  cursor: pointer;
  transition: all .15s;
}
.note-card:hover {
  border-color: var(--primary);
  box-shadow: var(--shadow);
  transform: translateY(-1px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--gray-800);
  line-height: 1.4;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-actions { display: flex; gap: 2px; flex-shrink: 0; }

.icon-btn {
  padding: 4px;
  background: none;
  color: var(--gray-400);
  border-radius: 4px;
}
.icon-btn:hover { color: var(--gray-600); background: var(--gray-100); }
.icon-btn.active { color: var(--primary); }

.card-content {
  font-size: 13px;
  color: var(--gray-500);
  line-height: 1.5;
  margin-bottom: 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-tags { display: flex; gap: 4px; flex-wrap: wrap; }

.card-time { font-size: 12px; color: var(--gray-400); flex-shrink: 0; }

@media (max-width: 768px) {
  .note-card {
    padding: 14px;
  }

  .icon-btn {
    padding: 8px;
    min-width: 44px;
    min-height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}
</style>
