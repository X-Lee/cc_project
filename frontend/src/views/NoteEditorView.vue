<template>
  <div class="editor-page">
    <header class="editor-header">
      <div class="editor-header-left">
        <button class="btn-ghost" @click="goBack" title="返回">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m15 18-6-6 6-6"/></svg>
        </button>
        <input
          v-model="title"
          class="title-input"
          placeholder="请输入标题..."
          @input="debouncedSave"
        />
      </div>
      <div class="editor-header-right">
        <div class="tag-selector">
          <button class="btn-ghost tag-btn" @click="showTagMenu = !showTagMenu">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg>
            <span>标签</span>
          </button>
          <div v-if="showTagMenu" class="tag-dropdown">
            <label v-for="tag in allTags" :key="tag.id" class="tag-option">
              <input
                type="checkbox"
                :checked="selectedTagIds.includes(tag.id)"
                @change="toggleTag(tag.id)"
              />
              <span class="tag-dot" :style="{ background: tag.color }"></span>
              {{ tag.name }}
            </label>
          </div>
        </div>

        <button class="btn-ghost icon-action" :class="{ active: note?.is_favorited }" @click="handleToggleFavorite" title="收藏">
          <svg width="18" height="18" viewBox="0 0 24 24" :fill="note?.is_favorited ? '#F59E0B' : 'none'" :stroke="note?.is_favorited ? '#F59E0B' : 'currentColor'" stroke-width="2"><path d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
        </button>
        <button class="btn-ghost icon-action" :class="{ active: note?.is_pinned }" @click="handleTogglePin" title="置顶">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" :stroke="note?.is_pinned ? 'var(--primary)' : 'currentColor'" stroke-width="2"><path d="m15 4.5-8 8L4 10l-.5.5 5 5 .5-.5-2.5-3 8-8"/><line x1="9" y1="15" x2="4.5" y2="19.5"/></svg>
        </button>
        <button class="btn-ghost icon-action" @click="showShareDialog = true" title="分享">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>
        </button>
        <button class="btn-ghost icon-action" @click="handleExport" title="导出">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7,10 12,15 17,10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
        </button>
        <button class="btn-ghost icon-action danger" @click="showDeleteConfirm = true" title="删除">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3,6 5,6 21,6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
        </button>

        <span class="save-status" :class="saveStatus">
          {{ saveStatus === 'saving' ? '保存中...' : saveStatus === 'saved' ? '已保存' : '' }}
        </span>
      </div>
    </header>

    <div class="editor-tags" v-if="note?.tags?.length">
      <span v-for="tag in note.tags" :key="tag.id" class="tag-chip" :style="{ background: tag.color }">
        {{ tag.name }}
      </span>
    </div>

    <MarkdownEditor
      v-model="content"
      @update:modelValue="debouncedSave"
      @save="saveNote"
    />

    <ShareDialog
      v-if="showShareDialog && note"
      :note="note"
      @close="showShareDialog = false"
      @updated="refreshNote"
    />

    <ConfirmDialog
      v-if="showDeleteConfirm"
      title="删除笔记"
      message="确定要删除这篇笔记吗？此操作不可撤销。"
      @confirm="handleDelete"
      @cancel="showDeleteConfirm = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MarkdownEditor from '@/components/editor/MarkdownEditor.vue'
import ShareDialog from '@/components/share/ShareDialog.vue'
import ConfirmDialog from '@/components/common/ConfirmDialog.vue'
import { useNotesStore } from '@/stores/notes'
import { useTagsStore } from '@/stores/tags'
import { notesApi } from '@/api/notes'
import type { Note } from '@/types/note'

const route = useRoute()
const router = useRouter()
const notesStore = useNotesStore()
const tagsStore = useTagsStore()

const note = ref<Note | null>(null)
const title = ref('')
const content = ref('')
const selectedTagIds = ref<number[]>([])
const allTags = ref(tagsStore.tags)
const saveStatus = ref<'idle' | 'saving' | 'saved'>('idle')
const showShareDialog = ref(false)
const showDeleteConfirm = ref(false)
const showTagMenu = ref(false)
const isNew = ref(!route.params.id)

let saveTimer: ReturnType<typeof setTimeout>

onMounted(async () => {
  await tagsStore.fetchTags()
  allTags.value = tagsStore.tags

  if (route.params.id) {
    const data = await notesStore.fetchNote(Number(route.params.id))
    note.value = data
    title.value = data.title
    content.value = data.content
    selectedTagIds.value = data.tags.map((t) => t.id)
  }
})

onUnmounted(() => {
  clearTimeout(saveTimer)
})

function debouncedSave() {
  clearTimeout(saveTimer)
  saveTimer = setTimeout(() => saveNote(), 2000)
}

async function saveNote() {
  if (!title.value.trim() && !content.value.trim()) return
  saveStatus.value = 'saving'
  try {
    if (isNew.value) {
      const data = await notesStore.createNote(
        title.value || '无标题',
        content.value,
        selectedTagIds.value.length ? selectedTagIds.value : undefined
      )
      note.value = data
      isNew.value = false
      router.replace(`/notes/${data.id}`)
    } else if (note.value) {
      const data = await notesStore.updateNote(note.value.id, {
        title: title.value,
        content: content.value,
        tag_ids: selectedTagIds.value,
      })
      note.value = data
    }
    saveStatus.value = 'saved'
    setTimeout(() => { if (saveStatus.value === 'saved') saveStatus.value = 'idle' }, 2000)
  } catch {
    saveStatus.value = 'idle'
  }
}

function toggleTag(tagId: number) {
  const idx = selectedTagIds.value.indexOf(tagId)
  if (idx === -1) selectedTagIds.value.push(tagId)
  else selectedTagIds.value.splice(idx, 1)
  debouncedSave()
}

async function handleToggleFavorite() {
  if (!note.value) return
  const data = await notesStore.toggleFavorite(note.value.id)
  note.value = data
}

async function handleTogglePin() {
  if (!note.value) return
  const data = await notesStore.togglePin(note.value.id)
  note.value = data
}

async function handleExport() {
  if (!note.value) return
  const { data } = await notesApi.export(note.value.id)
  const url = URL.createObjectURL(data)
  const a = document.createElement('a')
  a.href = url
  a.download = `${note.value.title || 'note'}.md`
  a.click()
  URL.revokeObjectURL(url)
}

async function handleDelete() {
  if (!note.value) return
  await notesStore.deleteNote(note.value.id)
  router.push('/')
}

async function refreshNote() {
  if (!note.value) return
  note.value = await notesStore.fetchNote(note.value.id)
}

function goBack() {
  router.push('/')
}
</script>

<style scoped>
.editor-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.editor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  border-bottom: 1px solid var(--gray-200);
  flex-shrink: 0;
}

.editor-header-left {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.title-input {
  border: none;
  font-size: 18px;
  font-weight: 600;
  padding: 8px;
  flex: 1;
}
.title-input:focus { box-shadow: none; }

.editor-header-right {
  display: flex;
  align-items: center;
  gap: 4px;
}

.icon-action {
  padding: 6px;
  color: var(--gray-500);
}
.icon-action:hover { color: var(--gray-700); background: var(--gray-100); }
.icon-action.active { color: var(--primary); }
.icon-action.danger:hover { color: var(--danger); }

.tag-selector { position: relative; }
.tag-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: var(--gray-500);
}

.tag-dropdown {
  position: absolute;
  top: 36px;
  right: 0;
  background: #fff;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  box-shadow: var(--shadow-lg);
  min-width: 180px;
  padding: 8px 0;
  z-index: 200;
  max-height: 240px;
  overflow-y: auto;
}

.tag-option {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  font-size: 13px;
  cursor: pointer;
}
.tag-option:hover { background: var(--gray-100); }
.tag-option input { width: auto; }

.tag-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.editor-tags {
  display: flex;
  gap: 6px;
  padding: 8px 16px;
  flex-wrap: wrap;
  border-bottom: 1px solid var(--gray-100);
}

.save-status {
  font-size: 12px;
  color: var(--gray-400);
  margin-left: 8px;
  min-width: 60px;
}
.save-status.saved { color: var(--success); }
.save-status.saving { color: var(--warning); }

@media (max-width: 768px) {
  .editor-header {
    padding: 8px 12px;
  }

  .editor-header-left {
    min-width: 0;
    flex: 0 1 auto;
  }

  .title-input {
    font-size: 16px;
    min-width: 0;
  }

  .editor-header-right {
    overflow-x: auto;
    flex-shrink: 0;
    gap: 2px;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
  }

  .editor-header-right::-webkit-scrollbar {
    display: none;
  }

  .icon-action {
    min-width: 44px;
    min-height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .tag-btn span {
    display: none;
  }

  .save-status {
    display: none;
  }
}
</style>
