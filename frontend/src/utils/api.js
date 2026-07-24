import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const message = error.response?.data?.message || error.message || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export const signLanguageApi = {
  processFrame: (frame, sessionId, mode = 'static') => {
    return api.post('/sign-language/process-frame', {
      frame,
      session_id: sessionId,
      mode
    })
  },

  setMode: (mode, sessionId) => {
    return api.post('/sign-language/set-mode', { mode, session_id: sessionId })
  },

  clearSentence: (sessionId) => {
    return api.post('/sign-language/clear-sentence', { session_id: sessionId })
  },

  endSession: (sessionId) => {
    return api.post('/sign-language/end-session', { session_id: sessionId })
  },

  getStatus: (sessionId) => {
    return api.get('/sign-language/status', { params: { session_id: sessionId } })
  }
}

export const learningApi = {
  getContent: () => {
    return api.get('/learning/content')
  },

  getLetters: () => {
    return api.get('/learning/letters')
  },

  getLetterDetail: (char) => {
    return api.get(`/learning/letters/${char}`)
  },

  getWords: () => {
    return api.get('/learning/words')
  },

  getWordDetail: (word) => {
    return api.get(`/learning/words/${word}`)
  },

  getCategories: () => {
    return api.get('/learning/categories')
  }
}

export const ttsApi = {
  synthesize: (text, language = 'zh-CN', slow = false) => {
    return api.post('/tts/synthesize', {
      text,
      language,
      slow
    })
  },

  batchSynthesize: (texts, language = 'zh-CN', slow = false) => {
    return api.post('/tts/batch-synthesize', {
      texts,
      language,
      slow
    })
  },

  getLanguages: () => {
    return api.get('/tts/languages')
  }
}

export default api
