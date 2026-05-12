import { ref, watch } from 'vue'

export function useDebounce<T>(value: () => T, delay: number = 300) {
  const debounced = ref<T>(value()) as any
  let timer: ReturnType<typeof setTimeout>

  watch(value, (newVal) => {
    clearTimeout(timer)
    timer = setTimeout(() => {
      debounced.value = newVal
    }, delay)
  })

  return debounced
}
