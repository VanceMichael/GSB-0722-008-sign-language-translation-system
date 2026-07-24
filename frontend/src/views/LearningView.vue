<template>
  <div class="learning-view">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span class="title">手语学习模式</span>
              <div class="tabs">
                <button
                  :class="['tab-btn', activeTab === 'letters' ? 'active' : '']"
                  @click="activeTab = 'letters'"
                >
                  <el-icon><Document /></el-icon>
                  字母表 (A-Z)
                </button>
                <button
                  :class="['tab-btn', activeTab === 'words' ? 'active' : '']"
                  @click="activeTab = 'words'"
                >
                  <el-icon><Collection /></el-icon>
                  常用词汇
                </button>
              </div>
            </div>
          </template>
          
          <div v-if="activeTab === 'letters'" class="learning-content">
            <div class="learning-intro">
              <el-alert
                title="学习提示"
                type="info"
                :closable="false"
                show-icon
              >
                <template #default>
                  <p>点击下方的字母卡片，查看详细的手势说明。您可以对照标准手势进行练习。</p>
                </template>
              </el-alert>
            </div>
            
            <div class="learning-grid">
              <div
                v-for="letter in letters"
                :key="letter.char"
                class="learning-item"
                @click="showLetterDetail(letter)"
              >
                <div class="item-char">{{ letter.char }}</div>
                <div class="finger-preview">
                  <span 
                    v-for="(extended, finger) in letter.finger_states" 
                    :key="finger"
                    :class="['finger-dot', extended ? 'extended' : 'flexed']"
                    :title="getFingerName(finger) + ': ' + (extended ? '伸展' : '弯曲')"
                  ></span>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else class="learning-content">
            <div class="learning-intro">
              <el-alert
                title="学习提示"
                type="info"
                :closable="false"
                show-icon
              >
                <template #default>
                  <p>这些是常用的动态手语词汇。动态词汇通常包含手部的运动轨迹，请仔细阅读动作说明。</p>
                </template>
              </el-alert>
            </div>
            
            <div class="category-section" v-for="(words, category) in groupedWords" :key="category">
              <div class="category-title">
                <el-icon><FolderOpened /></el-icon>
                {{ getCategoryName(category) }}
                <span class="category-count">({{ words.length }}个)</span>
              </div>
              <div class="learning-grid word-grid">
                <div
                  v-for="word in words"
                  :key="word.word"
                  class="learning-item word-item"
                  @click="showWordDetail(word)"
                >
                  <div class="item-char">{{ word.word }}</div>
                  <div class="item-type">{{ getTypeName(word.type) }}</div>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-dialog
      v-model="detailDialogVisible"
      :title="dialogTitle"
      width="500px"
      :close-on-click-modal="false"
    >
      <div v-if="selectedLetter" class="detail-content">
        <div class="detail-header">
          <div class="detail-char">{{ selectedLetter.char }}</div>
        </div>
        
        <div class="detail-section">
          <div class="section-label">手势说明</div>
          <div class="section-value">{{ selectedLetter.description }}</div>
        </div>
        
        <div class="detail-section">
          <div class="section-label">手指状态</div>
          <div class="finger-state">
            <span 
              v-for="(extended, finger) in selectedLetter.finger_states" 
              :key="finger"
              :class="['finger-item', extended ? 'extended' : 'flexed']"
            >
              {{ getFingerName(finger) }}: {{ extended ? '伸展' : '弯曲' }}
            </span>
          </div>
        </div>
        
        <div class="detail-section">
          <div class="section-label">练习提示</div>
          <div class="section-tip">
            <el-icon><InfoFilled /></el-icon>
            请确保在光线充足的环境下进行练习，保持手掌正对摄像头，以便系统更好地识别您的手势。
          </div>
        </div>
      </div>
      
      <div v-if="selectedWord" class="detail-content">
        <div class="detail-header word-header">
          <div class="detail-char word-char">{{ selectedWord.word }}</div>
          <div class="detail-type">{{ getTypeName(selectedWord.type) }}</div>
        </div>
        
        <div class="detail-section">
          <div class="section-label">动作说明</div>
          <div class="section-value">{{ selectedWord.description }}</div>
        </div>
        
        <div class="detail-section">
          <div class="section-label">动作模式</div>
          <div class="motion-pattern">
            <el-icon><TrendCharts /></el-icon>
            {{ getMotionPatternName(selectedWord.motion_pattern) }}
          </div>
        </div>
        
        <div class="detail-section">
          <div class="section-label">练习提示</div>
          <div class="section-tip">
            <el-icon><InfoFilled /></el-icon>
            动态手语词汇需要注意动作的连贯性和轨迹。请缓慢而清晰地完成整个动作序列。
          </div>
        </div>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <button class="action-btn primary" @click="speakDetail">
            <el-icon><ChatDotRound /></el-icon>
            语音播放
          </button>
          <button class="action-btn" @click="detailDialogVisible = false">
            关闭
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { learningApi } from '../utils/api'
import { useGestureStore } from '../stores/gesture'

const gestureStore = useGestureStore()

const activeTab = ref('letters')
const letters = ref([])
const words = ref([])
const selectedLetter = ref(null)
const selectedWord = ref(null)
const detailDialogVisible = ref(false)

const dialogTitle = computed(() => {
  if (selectedLetter.value) {
    return `字母 ${selectedLetter.value.char}`
  }
  if (selectedWord.value) {
    return `词汇: ${selectedWord.value.word}`
  }
  return '详情'
})

const groupedWords = computed(() => {
  const groups = {}
  words.value.forEach(word => {
    if (!groups[word.type]) {
      groups[word.type] = []
    }
    groups[word.type].push(word)
  })
  return groups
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

const getTypeName = (type) => {
  const names = {
    greeting: '问候语',
    expression: '常用表达',
    pronoun: '代词',
    emotion: '情感表达',
    noun: '名词',
    verb: '动词'
  }
  return names[type] || type
}

const getCategoryName = (category) => {
  const names = {
    greeting: '问候语',
    expression: '常用表达',
    pronoun: '代词',
    emotion: '情感表达',
    noun: '名词',
    verb: '动词'
  }
  return names[category] || category
}

const getMotionPatternName = (pattern) => {
  const names = {
    thumb_wave: '拇指挥动',
    thumb_tap: '拇指点动',
    wave_bye: '挥手',
    palm_up_move: '手掌上移',
    fist_circle: '握拳画圈',
    cross_open: '交叉打开',
    point_chest: '指向胸口',
    point_forward: '指向前方',
    point_side: '指向侧方',
    heart_shape: '心形手势',
    thumbs_up: '竖起拇指',
    roof_shape: '屋顶形状',
    eat_motion: '进食动作',
    drink_motion: '喝水动作',
    sleep_motion: '睡眠动作'
  }
  return names[pattern] || pattern
}

const showLetterDetail = (letter) => {
  selectedLetter.value = letter
  selectedWord.value = null
  detailDialogVisible.value = true
}

const showWordDetail = (word) => {
  selectedWord.value = word
  selectedLetter.value = null
  detailDialogVisible.value = true
}

const speakDetail = async () => {
  let text = ''
  if (selectedLetter.value) {
    text = selectedLetter.value.description
  } else if (selectedWord.value) {
    text = selectedWord.value.description
  }
  
  if (text) {
    await gestureStore.speak(text)
  }
}

const loadData = async () => {
  try {
    const [lettersResult, wordsResult] = await Promise.all([
      learningApi.getLetters(),
      learningApi.getWords()
    ])
    
    if (lettersResult.success) {
      letters.value = lettersResult.letters
    }
    
    if (wordsResult.success) {
      words.value = wordsResult.words
    }
  } catch (error) {
    console.error('加载学习数据失败:', error)
    ElMessage.error('加载学习数据失败')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style lang="scss" scoped>
.learning-view {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
    
    .title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }
    
    .tabs {
      display: flex;
      gap: 8px;
      background: #e4e7ed;
      border-radius: 8px;
      padding: 4px;
      
      .tab-btn {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 20px;
        border: none;
        background: transparent;
        border-radius: 6px;
        cursor: pointer;
        font-size: 14px;
        font-weight: 500;
        color: #606266;
        transition: all 0.3s ease;
        
        &.active {
          background: #409EFF;
          color: white;
          box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
        }
        
        &:not(.active):hover {
          background: #dcdfe6;
        }
      }
    }
  }
  
  .learning-content {
    .learning-intro {
      margin-bottom: 24px;
    }
    
    .category-section {
      margin-bottom: 24px;
      
      .category-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: #409EFF;
        margin-bottom: 16px;
        
        .category-count {
          font-size: 13px;
          font-weight: normal;
          color: #909399;
        }
      }
    }
  }
  
  .learning-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
    gap: 16px;
    
    &.word-grid {
      grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    }
    
    .learning-item {
      aspect-ratio: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: white;
      border-radius: 12px;
      cursor: pointer;
      transition: all 0.3s ease;
      border: 2px solid #e4e7ed;
      padding: 16px;
      
      &:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
        border-color: #409EFF;
      }
      
      .item-char {
        font-size: 42px;
        font-weight: bold;
        color: #409EFF;
        margin-bottom: 12px;
      }
      
      .item-type {
        font-size: 12px;
        color: #909399;
        background: #f5f7fa;
        padding: 2px 8px;
        border-radius: 4px;
      }
      
      .finger-preview {
        display: flex;
        gap: 4px;
        
        .finger-dot {
          width: 10px;
          height: 10px;
          border-radius: 50%;
          
          &.extended {
            background: #67C23A;
          }
          
          &.flexed {
            background: #F56C6C;
          }
        }
      }
      
      &.word-item {
        .item-char {
          font-size: 24px;
          margin-bottom: 8px;
        }
      }
    }
  }
  
  .detail-content {
    .detail-header {
      text-align: center;
      padding: 20px;
      background: linear-gradient(135deg, #409EFF 0%, #67C23A 100%);
      border-radius: 12px;
      margin-bottom: 20px;
      
      &.word-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      }
      
      .detail-char {
        font-size: 72px;
        font-weight: bold;
        color: white;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
        
        &.word-char {
          font-size: 48px;
        }
      }
      
      .detail-type {
        font-size: 14px;
        color: rgba(255, 255, 255, 0.9);
        margin-top: 8px;
      }
    }
    
    .detail-section {
      margin-bottom: 20px;
      
      .section-label {
        font-size: 14px;
        font-weight: 600;
        color: #606266;
        margin-bottom: 8px;
      }
      
      .section-value {
        font-size: 15px;
        color: #303133;
        line-height: 1.8;
        background: #f5f7fa;
        padding: 12px 16px;
        border-radius: 8px;
      }
      
      .motion-pattern {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 14px;
        color: #409EFF;
        background: rgba(64, 158, 255, 0.1);
        padding: 8px 16px;
        border-radius: 6px;
      }
      
      .section-tip {
        display: flex;
        align-items: flex-start;
        gap: 8px;
        font-size: 13px;
        color: #909399;
        line-height: 1.6;
        background: #fdf6ec;
        padding: 12px 16px;
        border-radius: 8px;
        border-left: 3px solid #E6A23C;
      }
    }
  }
  
  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    
    .action-btn {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 10px 20px;
      border-radius: 8px;
      border: 1px solid #dcdfe6;
      background: white;
      cursor: pointer;
      font-size: 14px;
      font-weight: 500;
      color: #606266;
      transition: all 0.3s ease;
      
      &:hover {
        border-color: #409EFF;
        color: #409EFF;
      }
      
      &.primary {
        background: #409EFF;
        border-color: #409EFF;
        color: white;
        
        &:hover {
          background: #66b1ff;
          border-color: #66b1ff;
        }
      }
    }
  }
}
</style>
