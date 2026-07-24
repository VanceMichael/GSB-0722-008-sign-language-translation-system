<template>
  <div class="home-view">
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card class="video-card">
          <template #header>
            <div class="card-header">
              <span class="title">实时摄像头捕捉</span>
              <div class="header-actions">
                <div 
                  :class="['status-indicator', isRunning ? 'running' : 'stopped']"
                >
                  <span :class="['dot', isRunning ? 'running' : 'stopped']"></span>
                  <span>{{ isRunning ? '识别中' : '已停止' }}</span>
                </div>
              </div>
            </div>
          </template>
          
          <div class="video-container">
            <video
              ref="videoElement"
              v-show="!showAnnotatedFrame"
              class="video-element"
              autoplay
              playsinline
              muted
            ></video>
            <img
              v-show="showAnnotatedFrame"
              :src="annotatedFrame"
              class="annotated-image"
              alt="标注图像"
            />
            <canvas
              ref="canvasElement"
              class="canvas-element"
              style="display: none;"
            ></canvas>
            
            <div v-if="!cameraActive" class="placeholder">
              <el-icon class="icon" size="64"><VideoCamera /></el-icon>
              <span class="text">点击下方按钮开启摄像头</span>
            </div>
          </div>
          
          <div class="control-section">
            <div class="mode-selector">
              <span class="mode-label">识别模式：</span>
              <div class="mode-switch">
                <button
                  :class="['mode-btn', mode === 'static' ? 'active' : '']"
                  @click="handleModeChange('static')"
                >
                  <el-icon><Document /></el-icon>
                  静态字母
                </button>
                <button
                  :class="['mode-btn', mode === 'dynamic' ? 'active' : '']"
                  @click="handleModeChange('dynamic')"
                >
                  <el-icon><TrendCharts /></el-icon>
                  动态词汇
                </button>
              </div>
            </div>
            
            <div class="action-buttons">
              <button
                :class="['action-btn', isRunning ? 'warning' : 'primary']"
                @click="toggleCamera"
              >
                <el-icon v-if="!isRunning"><VideoCamera /></el-icon>
                <el-icon v-else><VideoCameraFilled /></el-icon>
                {{ isRunning ? '停止识别' : '开始识别' }}
              </button>
              <button
                class="action-btn danger"
                @click="handleClear"
                :disabled="!hasSentence"
              >
                <el-icon><Delete /></el-icon>
                清空
              </button>
              <button
                class="action-btn success"
                @click="handleSpeak"
                :disabled="!hasSentence"
              >
                <el-icon><ChatDotRound /></el-icon>
                语音播报
              </button>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card class="result-card">
          <template #header>
            <div class="card-header">
              <span class="title">识别结果</span>
            </div>
          </template>
          
          <div class="recognition-result">
            <div v-if="currentResult" :class="['current-result', isPending ? 'pending' : 'stable']">
              <div class="result-value">
                {{ displayValue }}
                <span v-if="isPending" class="stability-badge pending-badge">识别中</span>
                <span v-else class="stability-badge stable-badge">已确认</span>
              </div>
              <div class="result-info">
                <div class="description">{{ currentResult.description }}</div>
                <div class="confidence">
                  置信度: {{ (currentResult.confidence * 100).toFixed(1) }}%
                </div>
                <div v-if="isPending && consensusRatio > 0" class="consensus-bar">
                  <div class="consensus-label">稳定度: {{ (consensusRatio * 100).toFixed(0) }}%</div>
                  <div class="consensus-track">
                    <div class="consensus-fill" :style="{ width: (consensusRatio * 100) + '%' }"></div>
                    <div class="consensus-threshold" :style="{ left: '70%' }"></div>
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="current-result empty-result">
              <div class="empty-icon">
                <el-icon size="48"><Hand /></el-icon>
              </div>
              <div class="empty-text">请做出手势进行识别</div>
            </div>
            
            <div class="sentence-section">
              <div class="section-title">已识别文本（仅包含稳定结果）</div>
              <div class="sentence-display">
                <span :class="['sentence-text', !hasSentence ? 'empty' : '']">
                  {{ hasSentence ? sentence : '暂无稳定识别结果' }}
                </span>
              </div>
            </div>
          </div>
          
          <div v-if="handsData.length > 0" class="hands-info-section">
            <div class="section-title">手部信息</div>
            <div v-for="(hand, index) in handsData" :key="index" class="hand-info">
              <div class="hand-header">
                <span class="hand-name">{{ hand.handedness === 'Left' ? '左手' : '右手' }}</span>
                <span class="hand-confidence">
                  置信度: {{ (hand.confidence * 100).toFixed(1) }}%
                </span>
              </div>
              <div class="finger-state">
                <span 
                  v-for="(extended, finger) in hand.finger_states" 
                  :key="finger"
                  :class="['finger-item', extended ? 'extended' : 'flexed']"
                >
                  {{ getFingerName(finger) }}: {{ extended ? '伸展' : '弯曲' }}
                </span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useGestureStore } from '../stores/gesture'
import { signLanguageApi } from '../utils/api'

const gestureStore = useGestureStore()

const videoElement = ref(null)
const canvasElement = ref(null)
const stream = ref(null)
const animationFrameId = ref(null)
const cameraActive = ref(false)
const showAnnotatedFrame = ref(false)

const mode = computed(() => gestureStore.mode)
const isRunning = computed(() => gestureStore.isRunning)
const sessionId = computed(() => gestureStore.sessionId)
const currentResult = computed(() => gestureStore.currentResult)
const sentence = computed(() => gestureStore.sentence)
const hasSentence = computed(() => gestureStore.hasSentence)
const handsData = computed(() => gestureStore.handsData)
const annotatedFrame = computed(() => gestureStore.annotatedFrame)
const isStable = computed(() => gestureStore.isStable)
const isPending = computed(() => gestureStore.isPending)
const pendingValue = computed(() => gestureStore.pendingValue)
const stableValue = computed(() => gestureStore.stableValue)
const consensusRatio = computed(() => gestureStore.consensusRatio)
const displayValue = computed(() => {
  if (isStable.value && stableValue.value) return stableValue.value
  if (pendingValue.value) return pendingValue.value
  return currentResult.value?.value || '?'
})

const getFingerName = (finger) => {
  const names = {
    thumb: '拇指',
    index: '食指',
    middle: '中指',
    ring: '无名指',
    pinky: '小指'
  }
  return names[finger] || finger
}

const handleModeChange = async (newMode) => {
  if (!sessionId.value) return
  try {
    await signLanguageApi.setMode(newMode, sessionId.value)
    gestureStore.setMode(newMode)
    ElMessage.success(`已切换到${newMode === 'static' ? '静态字母' : '动态词汇'}模式`)
  } catch (error) {
    console.error('切换模式失败:', error)
  }
}

const toggleCamera = async () => {
  if (isRunning.value) {
    await stopRecognition()
  } else {
    await startRecognition()
  }
}

const startRecognition = async () => {
  try {
    stream.value = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 640 },
        height: { ideal: 480 },
        facingMode: 'user'
      },
      audio: false
    })
    
    if (videoElement.value) {
      videoElement.value.srcObject = stream.value
    }
    
    gestureStore.generateSessionId()
    gestureStore.resetLocalState()
    
    cameraActive.value = true
    showAnnotatedFrame.value = false
    gestureStore.setRunning(true)
    
    ElMessage.success('摄像头已开启，开始新会话识别')
    
    processFrames()
  } catch (error) {
    console.error('无法访问摄像头:', error)
    ElMessage.error('无法访问摄像头，请检查权限设置')
  }
}

const stopRecognition = async () => {
  if (animationFrameId.value) {
    cancelAnimationFrame(animationFrameId.value)
    animationFrameId.value = null
  }
  
  if (sessionId.value) {
    try {
      await signLanguageApi.endSession(sessionId.value)
    } catch (e) {
      // ignore cleanup errors
    }
  }
  
  if (stream.value) {
    stream.value.getTracks().forEach(track => track.stop())
    stream.value = null
  }
  
  if (videoElement.value) {
    videoElement.value.srcObject = null
  }
  
  cameraActive.value = false
  showAnnotatedFrame.value = false
  gestureStore.setRunning(false)
  gestureStore.resetLocalState()
  
  ElMessage.info('摄像头已关闭，会话已结束')
}

const processFrames = async () => {
  if (!isRunning.value || !videoElement.value || !canvasElement.value || !sessionId.value) return
  
  const video = videoElement.value
  const canvas = canvasElement.value
  
  if (video.readyState >= 2) {
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    
    const ctx = canvas.getContext('2d')
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
    
    const frameData = canvas.toDataURL('image/jpeg', 0.7)
    
    try {
      const result = await signLanguageApi.processFrame(frameData, sessionId.value, mode.value)
      
      if (result.success) {
        gestureStore.setHandsData(result.tracking.hands)
        gestureStore.setAnnotatedFrame(result.annotated_frame)
        showAnnotatedFrame.value = true
        
        gestureStore.setStability(result.recognition)
        
        if (result.recognition.result) {
          const newResult = result.recognition.result
          
          if (!gestureStore.currentResult || 
              gestureStore.currentResult.value !== newResult.value) {
            gestureStore.setCurrentResult(newResult)
          }
        }
        
        gestureStore.setSentence(result.recognition.sentence)
      }
    } catch (error) {
      console.error('处理帧失败:', error)
    }
  }
  
  animationFrameId.value = requestAnimationFrame(processFrames)
}

const handleClear = async () => {
  if (!sessionId.value) return
  try {
    await signLanguageApi.clearSentence(sessionId.value)
    gestureStore.clearSentence()
    ElMessage.success('已清空识别结果')
  } catch (error) {
    console.error('清空失败:', error)
  }
}

const handleSpeak = async () => {
  if (!sentence.value) return
  
  await gestureStore.speak(sentence.value)
}

watch(annotatedFrame, (newVal) => {
  if (newVal) {
    showAnnotatedFrame.value = true
  }
})

onUnmounted(() => {
  stopRecognition()
})
</script>

<style lang="scss" scoped>
.home-view {
  .video-card, .result-card {
    margin-bottom: 20px;
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .video-container {
    position: relative;
    background: #1a1a2e;
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 20px;
    min-height: 400px;
    display: flex;
    align-items: center;
    justify-content: center;
    
    .video-element, .annotated-image {
      max-width: 100%;
      max-height: 400px;
      object-fit: contain;
      transform: scaleX(-1);
    }
    
    .placeholder {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      
      .icon {
        margin-bottom: 16px;
        opacity: 0.8;
      }
      
      .text {
        font-size: 16px;
        opacity: 0.9;
      }
    }
  }
  
  .control-section {
    display: flex;
    flex-direction: column;
    gap: 16px;
    
    .mode-selector {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .mode-label {
        font-size: 14px;
        font-weight: 500;
        color: #606266;
      }
    }
  }
  
  .recognition-result {
    .current-result {
      display: flex;
      align-items: center;
      gap: 20px;
      padding: 20px;
      background: linear-gradient(135deg, #409EFF 0%, #67C23A 100%);
      border-radius: 12px;
      color: white;
      margin-bottom: 20px;
      transition: all 0.3s ease;
      
      &.pending {
        background: linear-gradient(135deg, #E6A23C 0%, #F56C6C 100%);
        opacity: 0.9;
      }
      
      &.stable {
        background: linear-gradient(135deg, #409EFF 0%, #67C23A 100%);
        animation: stablePulse 0.5s ease-out;
      }
      
      &.empty-result {
        flex-direction: column;
        background: linear-gradient(135deg, #909399 0%, #c0c4cc 100%);
        
        .empty-icon {
          opacity: 0.6;
          margin-bottom: 12px;
        }
        
        .empty-text {
          font-size: 14px;
          opacity: 0.9;
        }
      }
      
      .result-value {
        font-size: 56px;
        font-weight: bold;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
        display: flex;
        align-items: center;
        gap: 12px;
        
        .stability-badge {
          font-size: 12px;
          font-weight: 600;
          padding: 4px 10px;
          border-radius: 12px;
          white-space: nowrap;
          
          &.pending-badge {
            background: rgba(255, 255, 255, 0.25);
            color: #fff;
            animation: pulse 1.5s ease-in-out infinite;
          }
          
          &.stable-badge {
            background: rgba(255, 255, 255, 0.3);
            color: #fff;
          }
        }
      }
      
      .result-info {
        flex: 1;
        
        .description {
          font-size: 15px;
          margin-bottom: 8px;
        }
        
        .confidence {
          font-size: 13px;
          opacity: 0.9;
        }
        
        .consensus-bar {
          margin-top: 8px;
          
          .consensus-label {
            font-size: 12px;
            opacity: 0.85;
            margin-bottom: 4px;
          }
          
          .consensus-track {
            position: relative;
            height: 6px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 3px;
            overflow: visible;
            
            .consensus-fill {
              height: 100%;
              background: rgba(255, 255, 255, 0.7);
              border-radius: 3px;
              transition: width 0.3s ease;
            }
            
            .consensus-threshold {
              position: absolute;
              top: -2px;
              width: 2px;
              height: 10px;
              background: rgba(255, 255, 255, 0.9);
              border-radius: 1px;
            }
          }
        }
      }
    }
    
    .section-title {
      font-size: 14px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 12px;
    }
    
    .sentence-display {
      padding: 16px;
      background: #f5f7fa;
      border-radius: 8px;
      min-height: 60px;
      display: flex;
      align-items: center;
      
      .sentence-text {
        font-size: 20px;
        color: #303133;
        word-break: break-all;
        line-height: 1.6;
        
        &.empty {
          color: #909399;
          font-size: 14px;
          font-style: italic;
        }
      }
    }
  }
  
  .hands-info-section {
    margin-top: 20px;
    
    .section-title {
      font-size: 14px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 12px;
    }
    
    .hand-info {
      background: #f5f7fa;
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 12px;
      
      .hand-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
        
        .hand-name {
          font-size: 15px;
          font-weight: 600;
          color: #409EFF;
        }
        
        .hand-confidence {
          font-size: 13px;
          color: #909399;
        }
      }
    }
  }
}

@keyframes pulse {
  0%, 100% { opacity: 0.7; }
  50% { opacity: 1; }
}

@keyframes stablePulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.03); }
  100% { transform: scale(1); }
}
</style>
