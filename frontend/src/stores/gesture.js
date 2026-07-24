import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ttsApi } from '../utils/api'

export const useGestureStore = defineStore('gesture', () => {
  const mode = ref('static')
  const isRunning = ref(false)
  const currentResult = ref(null)
  const sentence = ref('')
  const handsData = ref([])
  const annotatedFrame = ref(null)
  // 会话稳定识别状态：来自后端 recognition.stability
  const stability = ref(null)

  const hasResult = computed(() => currentResult.value !== null)
  const hasSentence = computed(() => sentence.value.length > 0)
  const handsCount = computed(() => handsData.value.length)
  // 只有后端判定为 stable 时才是可正式发布的结果，否则只是瞬时猜测
  const isStable = computed(() => stability.value?.status === 'stable')
  const isPending = computed(
    () => stability.value != null && stability.value.status === 'pending'
  )

  function setMode(newMode) {
    mode.value = newMode
  }

  function setRunning(running) {
    isRunning.value = running
  }

  function setCurrentResult(result) {
    currentResult.value = result
  }

  function setStability(newStability) {
    stability.value = newStability
  }

  function setSentence(newSentence) {
    sentence.value = newSentence
  }

  function appendToSentence(text) {
    sentence.value += text
  }

  function clearSentence() {
    sentence.value = ''
    currentResult.value = null
    stability.value = null
  }

  function setHandsData(data) {
    handsData.value = data
  }

  function setAnnotatedFrame(frame) {
    annotatedFrame.value = frame
  }

  function reset() {
    mode.value = 'static'
    isRunning.value = false
    currentResult.value = null
    sentence.value = ''
    handsData.value = []
    annotatedFrame.value = null
    stability.value = null
  }

  async function speak(text) {
    if (!text) return
    
    try {
      const result = await ttsApi.synthesize(text)
      
      if (result.success && result.audio) {
        const audio = new Audio(result.audio)
        await audio.play()
      }
    } catch (error) {
      console.error('语音播放失败:', error)
    }
  }

  return {
    mode,
    isRunning,
    currentResult,
    sentence,
    handsData,
    annotatedFrame,
    stability,
    hasResult,
    hasSentence,
    handsCount,
    isStable,
    isPending,
    setMode,
    setRunning,
    setCurrentResult,
    setStability,
    setSentence,
    appendToSentence,
    clearSentence,
    setHandsData,
    setAnnotatedFrame,
    reset,
    speak
  }
})
