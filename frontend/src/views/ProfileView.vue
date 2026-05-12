<template>
  <div class="profile-page">
    <header class="profile-header">
      <button class="btn-ghost" @click="$router.push('/')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m15 18-6-6 6-6"/></svg>
        返回
      </button>
      <h1>个人设置</h1>
    </header>

    <div class="profile-content">
      <div class="profile-section">
        <h3>基本信息</h3>
        <form @submit.prevent="handleUpdateProfile">
          <div class="form-group">
            <label>用户名</label>
            <input v-model="username" type="text" required />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input v-model="email" type="email" required />
          </div>
          <p v-if="profileMsg" :class="profileMsg.startsWith('错误') ? 'error-msg' : 'success-msg'">{{ profileMsg }}</p>
          <button type="submit" class="btn-primary">保存修改</button>
        </form>
      </div>

      <div class="profile-section">
        <h3>修改密码</h3>
        <form @submit.prevent="handleChangePassword">
          <div class="form-group">
            <label>当前密码</label>
            <input v-model="oldPassword" type="password" required />
          </div>
          <div class="form-group">
            <label>新密码</label>
            <input v-model="newPassword" type="password" required minlength="6" />
          </div>
          <div class="form-group">
            <label>确认新密码</label>
            <input v-model="confirmNewPassword" type="password" required />
          </div>
          <p v-if="passwordMsg" :class="passwordMsg.startsWith('错误') ? 'error-msg' : 'success-msg'">{{ passwordMsg }}</p>
          <button type="submit" class="btn-primary">修改密码</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/api/auth'

const auth = useAuthStore()
const username = ref('')
const email = ref('')
const oldPassword = ref('')
const newPassword = ref('')
const confirmNewPassword = ref('')
const profileMsg = ref('')
const passwordMsg = ref('')

onMounted(async () => {
  if (!auth.user) await auth.fetchProfile()
  if (auth.user) {
    username.value = auth.user.username
    email.value = auth.user.email
  }
})

async function handleUpdateProfile() {
  profileMsg.value = ''
  try {
    const { data } = await authApi.updateProfile({ username: username.value, email: email.value })
    auth.user = data
    profileMsg.value = '修改成功'
  } catch (e: any) {
    profileMsg.value = '错误: ' + (e.response?.data?.detail || '修改失败')
  }
}

async function handleChangePassword() {
  passwordMsg.value = ''
  if (newPassword.value !== confirmNewPassword.value) {
    passwordMsg.value = '错误: 两次密码不一致'
    return
  }
  try {
    await authApi.changePassword({ old_password: oldPassword.value, new_password: newPassword.value })
    passwordMsg.value = '密码修改成功'
    oldPassword.value = ''
    newPassword.value = ''
    confirmNewPassword.value = ''
  } catch (e: any) {
    passwordMsg.value = '错误: ' + (e.response?.data?.detail || '修改失败')
  }
}
</script>

<style scoped>
.profile-page { min-height: 100vh; background: var(--gray-50); }

.profile-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid var(--gray-200);
}
.profile-header .btn-ghost { display: flex; align-items: center; gap: 4px; }
.profile-header h1 { font-size: 18px; }

.profile-content {
  max-width: 560px;
  margin: 24px auto;
  padding: 0 24px;
}

.profile-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: var(--shadow);
}
.profile-section h3 { margin-bottom: 16px; font-size: 16px; }

.form-group { margin-bottom: 14px; }
.form-group label {
  display: block;
  margin-bottom: 4px;
  font-size: 14px;
  color: var(--gray-600);
  font-weight: 500;
}

.success-msg { color: var(--success); font-size: 13px; margin-bottom: 10px; }
.error-msg { color: var(--danger); font-size: 13px; margin-bottom: 10px; }

@media (max-width: 768px) {
  .profile-header {
    padding: 12px 16px;
  }

  .profile-content {
    padding: 0 12px;
    margin: 16px auto;
  }

  .profile-section {
    padding: 16px;
  }
}
</style>
