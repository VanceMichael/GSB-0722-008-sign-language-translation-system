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

  const hasResult = computed(() => currentResult.value !== null)
  const hasSentence = computed(() => sentence.value.length > 0)
  const handsCount = computed(() => handsData.value.length)

  function setMode(newMode) {
    mode.value = newMode
  }

  function setRunning(running) {
    isRunning.value = running
  }

  function setCurrentResult(result) {
    currentResult.value = result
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
    hasResult,
    hasSentence,
    handsCount,
    setMode,
    setRunning,
    setCurrentResult,
    setSentence,
    appendToSentence,
    clearSentence,
    setHandsData,
    setAnnotatedFrame,
    reset,
    speak
  }
})
