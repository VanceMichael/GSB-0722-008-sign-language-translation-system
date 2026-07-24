import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ttsApi } from '../utils/api'

const IDLE_STABILITY = {
  state: 'idle',
  instantGuess: null,
  instantConfidence: 0,
  stableValue: null,
  stableConfidence: 0,
  topSign: null,
  windowFrames: 0,
  windowSize: 10,
  topCount: 0,
  topRatio: 0,
  requiredCount: 7,
  threshold: 0.7,
  isStable: false,
}

export const useGestureStore = defineStore('gesture', () => {
  const mode = ref('static')
  const isRunning = ref(false)
  const currentResult = ref(null)
  const sentence = ref('')
  const handsData = ref([])
  const annotatedFrame = ref(null)
  const stability = ref({ ...IDLE_STABILITY })
  const sessionId = ref(null)

  const hasResult = computed(() => currentResult.value !== null)
  const hasSentence = computed(() => sentence.value.length > 0)
  const handsCount = computed(() => handsData.value.length)
  const stabilityState = computed(() => stability.value.state)
  const isStable = computed(() => stability.value.isStable)
  const isPending = computed(() => stability.value.state === 'pending')
  const isIdle = computed(() => stability.value.state === 'idle')

  function setMode(newMode) {
    mode.value = newMode
  }

  function setRunning(running) {
    isRunning.value = running
  }

  function setSessionId(id) {
    sessionId.value = id || null
  }

  function clearSessionId() {
    sessionId.value = null
  }

  function setCurrentResult(result) {
    currentResult.value = result
  }

  function setStability(stab, resultObj = null) {
    if (!stab) {
      stability.value = { ...IDLE_STABILITY }
      currentResult.value = null
      return
    }
    stability.value = {
      state: stab.state || 'idle',
      instantGuess: stab.instant_guess ?? null,
      instantConfidence: stab.instant_confidence ?? 0,
      stableValue: stab.stable_value ?? null,
      stableConfidence: stab.stable_confidence ?? 0,
      topSign: stab.top_sign ?? null,
      windowFrames: stab.window_frames ?? 0,
      windowSize: stab.window_size ?? 10,
      topCount: stab.top_count ?? 0,
      topRatio: stab.top_ratio ?? 0,
      requiredCount: stab.required_count ?? 7,
      threshold: stab.threshold ?? 0.7,
      isStable: stab.is_stable ?? false,
    }
    currentResult.value = stab.is_stable ? resultObj : null
  }

  function clearStability() {
    stability.value = { ...IDLE_STABILITY }
    currentResult.value = null
  }

  function setSentence(newSentence) {
    sentence.value = newSentence
  }

  function appendToSentence(text) {
    sentence.value += text
  }

  function clearSentence() {
    sentence.value = ''
    clearStability()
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
    sentence.value = ''
    handsData.value = []
    annotatedFrame.value = null
    sessionId.value = null
    clearStability()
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
    sessionId,
    hasResult,
    hasSentence,
    handsCount,
    stabilityState,
    isStable,
    isPending,
    isIdle,
    setMode,
    setRunning,
    setSessionId,
    clearSessionId,
    setCurrentResult,
    setStability,
    clearStability,
    setSentence,
    appendToSentence,
    clearSentence,
    setHandsData,
    setAnnotatedFrame,
    reset,
    speak
  }
})
