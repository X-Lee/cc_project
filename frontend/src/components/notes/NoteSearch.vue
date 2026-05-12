<template>
  <div class="search-wrapper">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
    <input
      type="text"
      :value="modelValue"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      placeholder="搜索笔记..."
    />
    <button v-if="modelValue" class="clear-btn" @click="$emit('update:modelValue', '')">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
  </div>
</template>

<script setup lang="ts">
defineProps<{ modelValue: string }>()
defineEmits<{ 'update:modelValue': [value: string] }>()
</script>

<style scoped>
.search-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--gray-100);
  border-radius: var(--radius);
  padding: 0 12px;
}
.search-wrapper input {
  border: none;
  background: transparent;
  padding: 8px 0;
}
.search-wrapper input:focus { box-shadow: none; }
.search-wrapper svg { color: var(--gray-400); flex-shrink: 0; }
.clear-btn { padding: 2px; background: none; color: var(--gray-400); }
.clear-btn:hover { color: var(--gray-600); }
</style>
