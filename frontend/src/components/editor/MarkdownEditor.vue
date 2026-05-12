<template>
  <div class="markdown-editor-wrap">
    <MdEditor
      v-model="content"
      :theme="theme"
      language="en-US"
      :preview="true"
      :toolbarsExclude="['github']"
      @onUploadImg="handleUploadImg"
      @onSave="$emit('save')"
    />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { MdEditor } from 'md-editor-v3'
import 'md-editor-v3/lib/style.css'
import { uploadApi } from '@/api/upload'

const props = defineProps<{
  modelValue: string
  theme?: 'light' | 'dark'
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  save: []
}>()

const content = computed({
  get: () => props.modelValue,
  set: (v: string) => emit('update:modelValue', v),
})

const theme = computed(() => props.theme || 'light')

async function handleUploadImg(files: File[], callback: (urls: string[]) => void) {
  const urls: string[] = []
  for (const file of files) {
    try {
      const { data } = await uploadApi.uploadImage(file)
      urls.push(data.url)
    } catch {
      console.error('Upload failed for', file.name)
    }
  }
  callback(urls)
}
</script>

<style scoped>
.markdown-editor-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.markdown-editor-wrap :deep(.md-editor) {
  flex: 1;
  border: none;
}
</style>
