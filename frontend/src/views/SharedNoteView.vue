<template>
  <div class="shared-page">
    <div v-if="loading" class="shared-loading">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
    <div v-else-if="error" class="shared-error">
      <h2>无法访问</h2>
      <p>{{ error }}</p>
      <router-link to="/login" class="btn-primary">登录</router-link>
    </div>
    <div v-else-if="note" class="shared-content">
      <header class="shared-header">
        <div class="shared-logo">
          <svg width="28" height="28" viewBox="0 0 100 100"><rect width="100" height="100" rx="12" fill="#3B82F6"/><text x="50" y="68" text-anchor="middle" fill="white" font-size="52" font-weight="bold" font-family="serif">M</text></svg>
          <span>MD Notes</span>
        </div>
      </header>
      <article class="shared-article">
        <h1>{{ note.title }}</h1>
        <div class="shared-meta">
          <span v-if="note.owner_name">作者: {{ note.owner_name }}</span>
          <span>{{ formatDate(note.created_at) }}</span>
        </div>
        <div class="shared-tags" v-if="note.tags.length">
          <span v-for="tag in note.tags" :key="tag.id" class="tag-chip" :style="{ background: tag.color }">{{ tag.name }}</span>
        </div>
        <div class="markdown-body">
          <MdPreview :modelValue="note.content" />
        </div>
      </article>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { MdPreview } from 'md-editor-v3'
import 'md-editor-v3/lib/preview.css'
import { notesApi } from '@/api/notes'
import type { Note } from '@/types/note'

const route = useRoute()
const note = ref<Note | null>(null)
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    const { data } = await notesApi.getPublic(route.params.token as string)
    note.value = data
  } catch (e: any) {
    error.value = e.response?.data?.detail || '笔记不存在或已取消公开'
  } finally {
    loading.value = false
  }
})

function formatDate(dateStr: string) {
  const normalized = dateStr.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(dateStr) ? dateStr : dateStr + 'Z'
  return new Date(normalized).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })
}
</script>

<style scoped>
.shared-page {
  min-height: 100vh;
  background: var(--gray-50);
}

.shared-loading, .shared-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  color: var(--gray-500);
  gap: 12px;
}

.shared-error h2 { color: var(--gray-700); }

.shared-header {
  background: #fff;
  border-bottom: 1px solid var(--gray-200);
  padding: 12px 24px;
}

.shared-logo {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: var(--gray-700);
}

.shared-article {
  max-width: 800px;
  margin: 0 auto;
  padding: 40px 24px;
}

.shared-article h1 {
  font-size: 28px;
  margin-bottom: 12px;
  color: var(--gray-900);
}

.shared-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: var(--gray-500);
  margin-bottom: 16px;
}

.shared-tags {
  display: flex;
  gap: 6px;
  margin-bottom: 24px;
}

.markdown-body {
  background: #fff;
  border-radius: 12px;
  padding: 32px;
  box-shadow: var(--shadow);
}

@media (max-width: 768px) {
  .shared-header {
    padding: 12px 16px;
  }

  .shared-article {
    padding: 20px 16px;
  }

  .shared-article h1 {
    font-size: 22px;
  }

  .markdown-body {
    padding: 16px;
    border-radius: 8px;
  }
}
</style>
