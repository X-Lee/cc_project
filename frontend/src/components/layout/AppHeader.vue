<template>
  <header class="app-header">
    <div class="header-left">
      <button class="btn-ghost menu-btn" @click="$emit('toggleSidebar')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h18M3 6h18M3 18h18"/></svg>
      </button>
      <router-link to="/" class="logo">
        <svg width="24" height="24" viewBox="0 0 100 100"><rect width="100" height="100" rx="12" fill="#3B82F6"/><text x="50" y="68" text-anchor="middle" fill="white" font-size="52" font-weight="bold" font-family="serif">M</text></svg>
        <span>MD Notes</span>
      </router-link>
    </div>
    <div class="header-center">
      <div class="search-box">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        <input
          type="text"
          :value="searchQuery"
          @input="$emit('search', ($event.target as HTMLInputElement).value)"
          placeholder="搜索笔记..."
        />
      </div>
    </div>
    <div class="header-right">
      <button class="btn-primary new-note-btn" @click="$router.push('/notes/new')">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12h14"/></svg>
        <span>新建笔记</span>
      </button>
      <div class="user-menu" @click="showMenu = !showMenu">
        <div class="avatar">{{ user?.username?.[0]?.toUpperCase() || '?' }}</div>
        <div v-if="showMenu" class="dropdown-menu" @click.stop>
          <div class="dropdown-user">{{ user?.username }}</div>
          <div class="dropdown-email">{{ user?.email }}</div>
          <hr />
          <button @click="$router.push('/profile'); showMenu = false">个人设置</button>
          <button @click="handleLogout">退出登录</button>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

defineProps<{ searchQuery: string }>()
defineEmits<{
  toggleSidebar: []
  search: [query: string]
}>()

const auth = useAuthStore()
const router = useRouter()
const user = auth.user
const showMenu = ref(false)

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.app-header {
  height: var(--header-height);
  background: #fff;
  border-bottom: 1px solid var(--gray-200);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.menu-btn { padding: 6px; }

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 700;
  color: var(--gray-800);
}

.header-center { flex: 1; max-width: 480px; margin: 0 24px; }

.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--gray-100);
  border-radius: var(--radius);
  padding: 0 12px;
}

.search-box input {
  border: none;
  background: transparent;
  padding: 8px 0;
}
.search-box input:focus { box-shadow: none; }

.search-box svg { color: var(--gray-400); flex-shrink: 0; }

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.new-note-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
}

.user-menu { position: relative; }

.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--primary);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
}

.dropdown-menu {
  position: absolute;
  right: 0;
  top: 42px;
  background: #fff;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  box-shadow: var(--shadow-lg);
  min-width: 200px;
  padding: 8px 0;
  z-index: 200;
}

.dropdown-user { padding: 8px 16px; font-weight: 600; }
.dropdown-email { padding: 0 16px 8px; font-size: 12px; color: var(--gray-500); }
.dropdown-menu hr { border: none; border-top: 1px solid var(--gray-200); margin: 4px 0; }
.dropdown-menu button {
  display: block;
  width: 100%;
  text-align: left;
  padding: 8px 16px;
  background: none;
  border-radius: 0;
  font-size: 14px;
  color: var(--gray-700);
}
.dropdown-menu button:hover { background: var(--gray-100); }

@media (max-width: 768px) {
  .header-center {
    margin: 0 8px;
    flex: 1;
    max-width: none;
  }

  .logo span {
    display: none;
  }

  .new-note-btn span {
    display: none;
  }

  .new-note-btn {
    padding: 8px;
    justify-content: center;
  }

  .header-right {
    gap: 8px;
  }

  .search-box input {
    font-size: 16px;
  }
}
</style>
