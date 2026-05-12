<template>
  <aside class="sidebar" :class="{ collapsed: !visible }">
    <nav class="sidebar-nav">
      <button class="nav-item" :class="{ active: activeView === 'all' }" @click="$emit('changeView', 'all')">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14,2 14,8 20,8"/></svg>
        全部笔记
        <span class="count">{{ totalNotes }}</span>
      </button>
      <button class="nav-item" :class="{ active: activeView === 'favorites' }" @click="$emit('changeView', 'favorites')">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
        收藏
        <span class="count">{{ favoritesCount }}</span>
      </button>
      <button class="nav-item" :class="{ active: activeView === 'pinned' }" @click="$emit('changeView', 'pinned')">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m15 4.5-8 8L4 10l-.5.5 5 5 .5-.5-2.5-3 8-8"/><line x1="9" y1="15" x2="4.5" y2="19.5"/></svg>
        置顶
        <span class="count">{{ pinnedCount }}</span>
      </button>
      <button class="nav-item" :class="{ active: activeView === 'shared' }" @click="$emit('changeView', 'shared')">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
        共享笔记
        <span class="count">{{ sharedCount }}</span>
      </button>
    </nav>

    <div class="sidebar-section">
      <div class="section-header">
        <span>标签</span>
        <button class="btn-ghost add-tag-btn" @click="showAddTag = true" title="新建标签">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12h14"/></svg>
        </button>
      </div>
      <div v-if="showAddTag" class="add-tag-form">
        <input v-model="newTagName" placeholder="标签名称" @keyup.enter="handleAddTag" />
        <input v-model="newTagColor" type="color" class="color-input" />
        <button class="btn-primary btn-sm" @click="handleAddTag">添加</button>
        <button class="btn-ghost btn-sm" @click="showAddTag = false; newTagName = ''">取消</button>
      </div>
      <div class="tag-list">
        <button
          v-for="tag in tags"
          :key="tag.id"
          class="nav-item tag-item"
          :class="{ active: activeTag === tag.id }"
          @click="$emit('filterTag', tag.id)"
        >
          <span class="tag-dot" :style="{ background: tag.color }"></span>
          {{ tag.name }}
          <span class="count">{{ tag.note_count }}</span>
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { Tag } from '@/types/tag'
import { useTagsStore } from '@/stores/tags'

defineProps<{
  visible: boolean
  activeView: string
  activeTag: number | null
  totalNotes: number
  favoritesCount: number
  pinnedCount: number
  sharedCount: number
  tags: Tag[]
}>()

defineEmits<{
  changeView: [view: string]
  filterTag: [tagId: number]
}>()

const tagsStore = useTagsStore()
const showAddTag = ref(false)
const newTagName = ref('')
const newTagColor = ref('#3B82F6')

async function handleAddTag() {
  if (!newTagName.value.trim()) return
  await tagsStore.createTag(newTagName.value.trim(), newTagColor.value)
  newTagName.value = ''
  showAddTag.value = false
}
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  background: #fff;
  border-right: 1px solid var(--gray-200);
  height: calc(100vh - var(--header-height));
  overflow-y: auto;
  transition: transform .2s, width .2s;
  flex-shrink: 0;
}

.sidebar.collapsed {
  width: 0;
  transform: translateX(calc(-1 * var(--sidebar-width)));
  overflow: hidden;
}

.sidebar-nav { padding: 12px 8px; }

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 8px 12px;
  border-radius: 6px;
  background: none;
  color: var(--gray-600);
  font-size: 14px;
  text-align: left;
}
.nav-item:hover { background: var(--gray-100); }
.nav-item.active { background: var(--primary-light); color: var(--primary); font-weight: 500; }
.nav-item .count {
  margin-left: auto;
  font-size: 12px;
  color: var(--gray-400);
  background: var(--gray-100);
  padding: 1px 8px;
  border-radius: 10px;
}

.sidebar-section { padding: 0 8px 12px; }

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 12px 8px;
  font-size: 12px;
  text-transform: uppercase;
  color: var(--gray-400);
  font-weight: 600;
  letter-spacing: .5px;
}

.add-tag-btn { padding: 2px 4px; }

.add-tag-form {
  display: flex;
  gap: 6px;
  padding: 4px 12px 8px;
  align-items: center;
}
.add-tag-form input { padding: 6px 8px; font-size: 13px; }
.color-input { width: 32px !important; padding: 2px !important; height: 32px; cursor: pointer; }
.btn-sm { padding: 5px 10px; font-size: 12px; }

.tag-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    top: var(--header-height);
    left: 0;
    z-index: 90;
    height: calc(100vh - var(--header-height));
    box-shadow: var(--shadow-lg);
  }

  .sidebar.collapsed {
    transform: translateX(-100%);
  }
}
</style>
