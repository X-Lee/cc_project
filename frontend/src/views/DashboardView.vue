<template>
  <div class="dashboard">
    <AppHeader
      :searchQuery="searchQuery"
      @toggleSidebar="sidebarVisible = !sidebarVisible"
      @search="handleSearch"
    />
    <div class="dashboard-body">
      <AppSidebar
        :visible="sidebarVisible"
        :activeView="activeView"
        :activeTag="activeTagId"
        :totalNotes="counts.total"
        :favoritesCount="counts.favorites"
        :pinnedCount="counts.pinned"
        :sharedCount="counts.shared"
        :tags="tagsStore.tags"
        @changeView="handleViewChange"
        @filterTag="handleTagFilter"
      />
      <div
        v-if="sidebarVisible"
        class="sidebar-backdrop"
        @click="sidebarVisible = false"
      />
      <main class="main-content">
        <div class="content-header">
          <h2>{{ viewTitle }}</h2>
          <div class="content-actions">
            <button class="btn-outline import-btn" @click="triggerImport">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17,8 12,3 7,8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
              导入 MD
            </button>
            <input
              ref="fileInput"
              type="file"
              accept=".md"
              multiple
              style="display: none"
              @change="handleImportFiles"
            />
            <select v-model="sortBy" @change="loadNotes">
              <option value="updated_at">最近更新</option>
              <option value="created_at">创建时间</option>
              <option value="title">标题</option>
            </select>
          </div>
        </div>
        <NoteList
          :notes="notesStore.notes"
          :loading="notesStore.isLoading"
          @select="openNote"
          @toggleFavorite="handleToggleFavorite"
          @togglePin="handleTogglePin"
        />
        <div v-if="notesStore.totalPages > 1" class="pagination">
          <button
            class="btn-outline"
            :disabled="notesStore.currentPage <= 1"
            @click="changePage(notesStore.currentPage - 1)"
          >上一页</button>
          <span>{{ notesStore.currentPage }} / {{ notesStore.totalPages }}</span>
          <button
            class="btn-outline"
            :disabled="notesStore.currentPage >= notesStore.totalPages"
            @click="changePage(notesStore.currentPage + 1)"
          >下一页</button>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppSidebar from '@/components/layout/AppSidebar.vue'
import NoteList from '@/components/notes/NoteList.vue'
import { useNotesStore } from '@/stores/notes'
import { useTagsStore } from '@/stores/tags'
import { useAuthStore } from '@/stores/auth'
import { notesApi } from '@/api/notes'

const router = useRouter()
const notesStore = useNotesStore()
const tagsStore = useTagsStore()
const authStore = useAuthStore()

const sidebarVisible = ref(window.innerWidth > 768)
const searchQuery = ref('')
const activeView = ref('all')
const activeTagId = ref<number | null>(null)
const sortBy = ref('updated_at')
const allNotesCount = ref(0)
const counts = ref({ total: 0, favorites: 0, pinned: 0, shared: 0 })
const fileInput = ref<HTMLInputElement | null>(null)

const viewTitle = computed(() => {
  if (activeView.value === 'favorites') return '收藏'
  if (activeView.value === 'pinned') return '置顶'
  if (activeView.value === 'shared') return '共享笔记'
  if (activeTagId.value) {
    const tag = tagsStore.tags.find((t) => t.id === activeTagId.value)
    return tag ? `标签: ${tag.name}` : '全部笔记'
  }
  return '全部笔记'
})

onMounted(async () => {
  if (!authStore.user) await authStore.fetchProfile()
  await Promise.all([loadNotes(), tagsStore.fetchTags(), refreshTotalCount()])
})

async function refreshTotalCount() {
  const { data } = await notesApi.count()
  counts.value = data
}

let searchTimer: ReturnType<typeof setTimeout>
function handleSearch(query: string) {
  searchQuery.value = query
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => loadNotes(), 300)
}

function handleViewChange(view: string) {
  activeView.value = view
  activeTagId.value = null
  if (view === 'shared') {
    loadSharedNotes()
  } else {
    loadNotes()
  }
}

function handleTagFilter(tagId: number) {
  activeTagId.value = activeTagId.value === tagId ? null : tagId
  activeView.value = 'all'
  loadNotes()
}

async function loadNotes() {
  await notesStore.fetchNotes({
    sort_by: sortBy.value,
    order: 'desc',
    search: searchQuery.value || undefined,
    tag_id: activeTagId.value || undefined,
    favorites_only: activeView.value === 'favorites',
    pinned_only: activeView.value === 'pinned',
  })
}

async function loadSharedNotes() {
  const { data } = await notesApi.sharedWithMe()
  notesStore.notes = data.items
  notesStore.totalCount = data.total
}

function openNote(id: number) {
  router.push(`/notes/${id}`)
}

async function handleToggleFavorite(id: number) {
  await notesStore.toggleFavorite(id)
  await refreshTotalCount()
}

async function handleTogglePin(id: number) {
  await notesStore.togglePin(id)
  await refreshTotalCount()
}

function changePage(page: number) {
  notesStore.fetchNotes({
    page,
    sort_by: sortBy.value,
    order: 'desc',
    search: searchQuery.value || undefined,
    tag_id: activeTagId.value || undefined,
    favorites_only: activeView.value === 'favorites',
    pinned_only: activeView.value === 'pinned',
  })
}

function triggerImport() {
  fileInput.value?.click()
}

async function handleImportFiles(event: Event) {
  const input = event.target as HTMLInputElement
  if (!input.files?.length) return
  for (const file of Array.from(input.files)) {
    try {
      await notesApi.importMd(file)
    } catch (e) {
      console.error('Failed to import:', file.name, e)
    }
  }
  input.value = ''
  await Promise.all([loadNotes(), refreshTotalCount()])
  activeView.value = 'all'
  activeTagId.value = null
}
</script>

<style scoped>
.dashboard { height: 100vh; display: flex; flex-direction: column; }

.dashboard-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.content-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px 0;
}
.content-header h2 { font-size: 18px; color: var(--gray-800); }
.content-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.content-actions select {
  width: auto;
  padding: 6px 10px;
  font-size: 13px;
}

.import-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  padding: 6px 12px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 20px;
  color: var(--gray-500);
  font-size: 14px;
}
.pagination button { padding: 6px 14px; font-size: 13px; }

.sidebar-backdrop { display: none; }

@media (max-width: 768px) {
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    top: var(--header-height);
    background: rgba(0, 0, 0, 0.3);
    z-index: 80;
  }

  .content-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    padding: 12px 12px 0;
  }

  .content-actions {
    width: 100%;
  }

  .content-actions select {
    flex: 1;
  }

  .pagination {
    padding: 16px 12px;
    gap: 12px;
  }
}
</style>
