<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content share-dialog">
      <h3>分享笔记</h3>

      <div class="tabs">
        <button :class="{ active: tab === 'user' }" @click="tab = 'user'">分享给用户</button>
        <button :class="{ active: tab === 'link' }" @click="tab = 'link'">公开链接</button>
      </div>

      <div v-if="tab === 'user'" class="tab-content">
        <div class="share-form">
          <input v-model="username" placeholder="输入用户名搜索..." @input="searchUser" />
          <select v-model="permission">
            <option value="read">只读</option>
            <option value="write">可编辑</option>
          </select>
          <button class="btn-primary" @click="handleShare" :disabled="!username">分享</button>
        </div>
        <div v-if="searchResults.length" class="search-results">
          <button v-for="u in searchResults" :key="u.id" @click="username = u.username; searchResults = []">
            {{ u.username }} ({{ u.email }})
          </button>
        </div>
        <div class="shares-list">
          <div v-for="share in shares" :key="share.id" class="share-item">
            <span>{{ share.shared_with_username }}</span>
            <span class="share-perm">{{ share.permission === 'write' ? '可编辑' : '只读' }}</span>
            <button class="btn-ghost" @click="revokeShare(share.id)">移除</button>
          </div>
        </div>
      </div>

      <div v-if="tab === 'link'" class="tab-content">
        <div v-if="note?.is_public && note?.share_token" class="link-active">
          <div class="link-url">
            <input :value="shareUrl" readonly ref="linkInput" />
            <button class="btn-primary" @click="copyLink">复制</button>
          </div>
          <button class="btn-danger" @click="revokeLink">取消公开</button>
        </div>
        <div v-else class="link-inactive">
          <p>生成一个公开链接，任何人都可以查看此笔记</p>
          <button class="btn-primary" @click="generateLink">生成链接</button>
        </div>
      </div>

      <div class="dialog-footer">
        <button class="btn-outline" @click="$emit('close')">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import type { Note } from '@/types/note'
import type { ShareInfo } from '@/types/share'
import type { User } from '@/types/user'
import { sharesApi } from '@/api/shares'
import { authApi } from '@/api/auth'

const props = defineProps<{ note: Note }>()
const emit = defineEmits<{ close: []; updated: [] }>()

const tab = ref('user')
const username = ref('')
const permission = ref('read')
const shares = ref<ShareInfo[]>([])
const searchResults = ref<User[]>([])

const shareUrl = computed(() => {
  if (!props.note.share_token) return ''
  return `${window.location.origin}/shared/${props.note.share_token}`
})

onMounted(async () => {
  const { data } = await sharesApi.listForNote(props.note.id)
  shares.value = data
})

let searchTimer: ReturnType<typeof setTimeout>
function searchUser() {
  clearTimeout(searchTimer)
  if (!username.value.trim()) { searchResults.value = []; return }
  searchTimer = setTimeout(async () => {
    const { data } = await authApi.searchUsers(username.value)
    searchResults.value = data
  }, 300)
}

async function handleShare() {
  if (!username.value.trim()) return
  await sharesApi.create({ note_id: props.note.id, shared_with_username: username.value, permission: permission.value })
  const { data } = await sharesApi.listForNote(props.note.id)
  shares.value = data
  username.value = ''
  searchResults.value = []
}

async function revokeShare(id: number) {
  await sharesApi.revoke(id)
  shares.value = shares.value.filter((s) => s.id !== id)
}

async function generateLink() {
  await sharesApi.generateLink(props.note.id)
  emit('updated')
}

async function revokeLink() {
  await sharesApi.revokeLink(props.note.id)
  emit('updated')
}

function copyLink() {
  navigator.clipboard.writeText(shareUrl.value)
}
</script>

<style scoped>
.share-dialog { min-width: 480px; }

.tabs {
  display: flex;
  gap: 4px;
  margin-bottom: 16px;
  border-bottom: 1px solid var(--gray-200);
}
.tabs button {
  padding: 8px 16px;
  background: none;
  color: var(--gray-500);
  border-radius: 0;
  border-bottom: 2px solid transparent;
  margin-bottom: -1px;
}
.tabs button.active {
  color: var(--primary);
  border-bottom-color: var(--primary);
}

.share-form {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
.share-form input { flex: 1; }
.share-form select { width: 100px; }

.search-results {
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  margin-bottom: 12px;
  max-height: 120px;
  overflow-y: auto;
}
.search-results button {
  display: block;
  width: 100%;
  text-align: left;
  padding: 8px 12px;
  background: none;
  border-radius: 0;
  font-size: 13px;
}
.search-results button:hover { background: var(--gray-100); }

.share-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px solid var(--gray-100);
  font-size: 14px;
}
.share-perm { color: var(--gray-400); font-size: 12px; margin-left: auto; }

.link-url {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
.link-url input { font-size: 13px; }

.link-inactive { text-align: center; padding: 20px 0; }
.link-inactive p { margin-bottom: 12px; color: var(--gray-500); }

.dialog-footer { margin-top: 16px; text-align: right; }

@media (max-width: 768px) {
  .share-dialog {
    min-width: unset;
    width: calc(100vw - 32px);
  }

  .share-form {
    flex-direction: column;
  }

  .share-form select {
    width: 100%;
  }

  .link-url {
    flex-direction: column;
  }

  .tabs button {
    padding: 8px 12px;
    font-size: 13px;
  }
}
</style>
