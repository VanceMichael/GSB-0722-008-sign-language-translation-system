import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ttsApi } from '../utils/api'

export const useGestureStore = defineStore('gesture', () => {
  const mode = ref('static')
  const isRunning = ref(false)
  const sessionId = ref(null)
  const currentResult = ref(null)
  const sentence = ref('')
  const handsData = ref([])
  const annotatedFrame = ref(null)
  const stabilityStatus = ref('pending')
  const pendingValue = ref(null)
  const stableValue = ref(null)
  const consensusRatio = ref(0)

  const hasResult = computed(() => currentResult.value !== null)
  const hasSentence = computed(() => sentence.value.length > 0)
  const handsCount = computed(() => handsData.value.length)
  const isStable = computed(() => stabilityStatus.value === 'stable')
  const isPending = computed(() => stabilityStatus.value === 'pending')

  function generateSessionId() {
    if (typeof crypto !== 'undefined' && crypto.randomUUID) {
      sessionId.value = crypto.randomUUID()
    } else {
      sessionId.value = 'sess_' + Date.now() + '_' + Math.random().toString(36).substring(2, 11)
    }
    return sessionId.value
  }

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

  function setStability(status) {
    stabilityStatus.value = status.stability_status || 'pending'
    pendingValue.value = status.pending_value ?? null
    stableValue.value = status.stable_value ?? null
    consensusRatio.value = status.consensus_ratio ?? 0
  }

  function appendToSentence(text) {
    sentence.value += text
  }

  function clearSentence() {
    sentence.value = ''
    currentResult.value = null
    stabilityStatus.value = 'pending'
    pendingValue.value = null
    stableValue.value = null
    consensusRatio.value = 0
  }

  function setHandsData(data) {
    handsData.value = data
  }

  function setAnnotatedFrame(frame) {
    annotatedFrame.value = frame
  }

  function resetLocalState() {
    currentResult.value = null
    sentence.value = ''
    handsData.value = []
    annotatedFrame.value = null
    stabilityStatus.value = 'pending'
    pendingValue.value = null
    stableValue.value = null
    consensusRatio.value = 0
  }

  function reset() {
    mode.value = 'static'
    isRunning.value = false
    sessionId.value = null
    resetLocalState()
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
    sessionId,
    currentResult,
    sentence,
    handsData,
    annotatedFrame,
    stabilityStatus,
    pendingValue,
    stableValue,
    consensusRatio,
    hasResult,
    hasSentence,
    handsCount,
    isStable,
    isPending,
    generateSessionId,
    setMode,
    setRunning,
    setCurrentResult,
    setSentence,
    setStability,
    appendToSentence,
    clearSentence,
    setHandsData,
    setAnnotatedFrame,
    resetLocalState,
    reset,
    speak
  }
})
