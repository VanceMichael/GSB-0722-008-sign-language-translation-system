import axios from 'axios'
import { ElMessage } from 'element-plus'

// 每个浏览器标签页生成一个独立的 session_id，用于隔离各用户的识别过程。
// 后端按此 id 维护各自的识别会话，互不影响。
const SESSION_KEY = 'sign-language-session-id'

function createSessionId() {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) {
    return crypto.randomUUID()
  }
  return `sess-${Date.now()}-${Math.random().toString(36).slice(2)}`
}

let sessionId = sessionStorage.getItem(SESSION_KEY)
if (!sessionId) {
  sessionId = createSessionId()
  sessionStorage.setItem(SESSION_KEY, sessionId)
}

export function getSessionId() {
  return sessionId
}

// 开启一次全新识别时可轮换 id，确保和历史/其他会话彻底隔离
export function renewSessionId() {
  sessionId = createSessionId()
  sessionStorage.setItem(SESSION_KEY, sessionId)
  return sessionId
}

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 所有请求都带上当前标签页的 session_id
api.interceptors.request.use((config) => {
  config.headers = config.headers || {}
  config.headers['X-Session-Id'] = sessionId
  return config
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
  processFrame: (frame, mode = 'static') => {
    return api.post('/sign-language/process-frame', {
      frame,
      mode
    })
  },

  setMode: (mode) => {
    return api.post('/sign-language/set-mode', { mode })
  },

  clearSentence: () => {
    return api.post('/sign-language/clear-sentence')
  },

  startSession: () => {
    return api.post('/sign-language/start-session')
  },

  endSession: () => {
    return api.post('/sign-language/end-session')
  },

  getStatus: () => {
    return api.get('/sign-language/status')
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
