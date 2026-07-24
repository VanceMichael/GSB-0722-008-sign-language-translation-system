<template>
  <div class="about-view">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span class="title">关于手语识别翻译系统</span>
            </div>
          </template>
          
          <div class="about-content">
            <div class="intro-section">
              <div class="intro-icon">
                <el-icon size="80" color="#409EFF"><Hand /></el-icon>
              </div>
              <div class="intro-text">
                <h2>手语识别翻译系统</h2>
                <p>
                  这是一个基于计算机视觉和机器学习技术的实时手语识别翻译系统，
                  旨在帮助听障人士与健听人士之间进行更便捷的交流。
                </p>
              </div>
            </div>
            
            <el-divider content-position="left">主要功能</el-divider>
            
            <div class="features-grid">
              <div class="feature-card">
                <div class="feature-icon" style="background: linear-gradient(135deg, #409EFF 0%, #67C23A 100%);">
                  <el-icon size="32"><VideoCamera /></el-icon>
                </div>
                <div class="feature-content">
                  <h3>实时摄像头捕捉</h3>
                  <p>通过设备摄像头实时捕捉用户的手势动作，支持前后摄像头切换。</p>
                </div>
              </div>
              
              <div class="feature-card">
                <div class="feature-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                  <el-icon size="32"><TrendCharts /></el-icon>
                </div>
                <div class="feature-content">
                  <h3>手部关键点检测</h3>
                  <p>使用 MediaPipe 技术检测手部21个关键点，实现精准的手势追踪。</p>
                </div>
              </div>
              
              <div class="feature-card">
                <div class="feature-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                  <el-icon size="32"><Document /></el-icon>
                </div>
                <div class="feature-content">
                  <h3>静态字母识别</h3>
                  <p>支持识别26个英文字母（A-Z）的静态手势，帮助用户进行字母拼写。</p>
                </div>
              </div>
              
              <div class="feature-card">
                <div class="feature-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                  <el-icon size="32"><Collection /></el-icon>
                </div>
                <div class="feature-content">
                  <h3>动态词汇识别</h3>
                  <p>支持识别常用动态手语词汇，包括问候语、代词、情感表达等。</p>
                </div>
              </div>
              
              <div class="feature-card">
                <div class="feature-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
                  <el-icon size="32"><ChatDotRound /></el-icon>
                </div>
                <div class="feature-content">
                  <h3>语音播报</h3>
                  <p>将识别结果转换为语音，实现文字到语音的无障碍播报功能。</p>
                </div>
              </div>
              
              <div class="feature-card">
                <div class="feature-icon" style="background: linear-gradient(135deg, #30cfd0 0%, #330867 100%);">
                  <el-icon size="32"><Reading /></el-icon>
                </div>
                <div class="feature-content">
                  <h3>学习模式</h3>
                  <p>提供标准手势参考，帮助用户学习和练习正确的手语姿势。</p>
                </div>
              </div>
            </div>
            
            <el-divider content-position="left">技术架构</el-divider>
            
            <div class="tech-section">
              <div class="tech-item">
                <h4>后端技术栈</h4>
                <div class="tech-tags">
                  <el-tag type="primary" effect="plain">Python</el-tag>
                  <el-tag type="success" effect="plain">Flask</el-tag>
                  <el-tag type="warning" effect="plain">MediaPipe</el-tag>
                  <el-tag type="danger" effect="plain">OpenCV</el-tag>
                  <el-tag type="info" effect="plain">NumPy</el-tag>
                  <el-tag effect="plain">gTTS</el-tag>
                </div>
              </div>
              
              <div class="tech-item">
                <h4>前端技术栈</h4>
                <div class="tech-tags">
                  <el-tag type="primary" effect="plain">Vue 3</el-tag>
                  <el-tag type="success" effect="plain">Vue Router</el-tag>
                  <el-tag type="warning" effect="plain">Pinia</el-tag>
                  <el-tag type="danger" effect="plain">Element Plus</el-tag>
                  <el-tag type="info" effect="plain">Vite</el-tag>
                  <el-tag effect="plain">SCSS</el-tag>
                </div>
              </div>
              
              <div class="tech-item">
                <h4>部署技术</h4>
                <div class="tech-tags">
                  <el-tag type="primary" effect="plain">Docker</el-tag>
                  <el-tag type="success" effect="plain">Docker Compose</el-tag>
                  <el-tag type="warning" effect="plain">Nginx</el-tag>
                  <el-tag type="info" effect="plain">跨平台支持</el-tag>
                </div>
              </div>
            </div>
            
            <el-divider content-position="left">技术原理说明</el-divider>
            
            <div class="principle-section">
              <el-alert
                title="手势识别技术原理"
                type="primary"
                :closable="false"
                show-icon
              >
                <div class="principle-content">
                  <div class="principle-step">
                    <div class="step-number">1</div>
                    <div class="step-content">
                      <h5>图像采集</h5>
                      <p>通过摄像头实时采集视频流，每一帧图像传递给后端进行处理。</p>
                    </div>
                  </div>
                  
                  <div class="principle-step">
                    <div class="step-number">2</div>
                    <div class="step-content">
                      <h5>手部检测与关键点提取</h5>
                      <p>
                        使用 MediaPipe Hands 模型进行手部检测。MediaPipe 使用轻量级的模型架构，
                        能够在 CPU 上实时运行，检测出手部的21个3D关键点坐标，包括手腕、手掌和每个手指的关节点。
                      </p>
                    </div>
                  </div>
                  
                  <div class="principle-step">
                    <div class="step-number">3</div>
                    <div class="step-content">
                      <h5>特征提取</h5>
                      <p>
                        从关键点坐标中提取特征：
                        <br>• 归一化坐标（相对于手腕的位置）
                        <br>• 各关节角度计算
                        <br>• 手指状态检测（伸展/弯曲）
                        <br>• 运动轨迹分析（动态手势）
                      </p>
                    </div>
                  </div>
                  
                  <div class="principle-step">
                    <div class="step-number">4</div>
                    <div class="step-content">
                      <h5>手势识别</h5>
                      <p>
                        <strong>静态手势（字母）：</strong>基于手指状态和关节角度的规则匹配。
                        每个字母对应特定的手指弯曲/伸展组合。
                        <br><br>
                        <strong>动态手势（词汇）：</strong>分析一段时间内的手部运动轨迹，
                        包括运动方向、速度、方向变化次数等特征，与预定义的运动模式进行匹配。
                      </p>
                    </div>
                  </div>
                  
                  <div class="principle-step">
                    <div class="step-number">5</div>
                    <div class="step-content">
                      <h5>结果平滑与输出</h5>
                      <p>
                        采用滑动窗口平滑机制，连续多帧识别到相同结果才输出，
                        提高识别稳定性。识别结果可转换为语音播报。
                      </p>
                    </div>
                  </div>
                </div>
              </el-alert>
            </div>
            
            <el-divider content-position="left">使用说明</el-divider>
            
            <div class="usage-section">
              <el-steps :active="4" align-center>
                <el-step title="开启摄像头" description="点击开始识别按钮，允许访问摄像头" />
                <el-step title="选择模式" description="选择静态字母或动态词汇识别模式" />
                <el-step title="做出手势" description="在摄像头前做出标准的手语手势" />
                <el-step title="查看结果" description="识别结果实时显示，支持语音播报" />
              </el-steps>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
</script>

<style lang="scss" scoped>
.about-view {
  .card-header {
    .title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .about-content {
    .intro-section {
      display: flex;
      align-items: center;
      gap: 30px;
      padding: 30px;
      background: linear-gradient(135deg, rgba(64, 158, 255, 0.05) 0%, rgba(103, 194, 58, 0.05) 100%);
      border-radius: 12px;
      margin-bottom: 30px;
      
      .intro-icon {
        flex-shrink: 0;
      }
      
      .intro-text {
        h2 {
          font-size: 28px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 12px;
        }
        
        p {
          font-size: 15px;
          color: #606266;
          line-height: 1.8;
          margin: 0;
        }
      }
    }
    
    .features-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
      gap: 20px;
      margin-bottom: 30px;
      
      .feature-card {
        display: flex;
        align-items: flex-start;
        gap: 16px;
        padding: 20px;
        background: #f5f7fa;
        border-radius: 12px;
        transition: all 0.3s ease;
        
        &:hover {
          transform: translateY(-4px);
          box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        }
        
        .feature-icon {
          flex-shrink: 0;
          width: 60px;
          height: 60px;
          border-radius: 12px;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
        }
        
        .feature-content {
          flex: 1;
          
          h3 {
            font-size: 16px;
            font-weight: 600;
            color: #303133;
            margin-bottom: 8px;
          }
          
          p {
            font-size: 13px;
            color: #606266;
            line-height: 1.6;
            margin: 0;
          }
        }
      }
    }
    
    .tech-section {
      display: flex;
      flex-direction: column;
      gap: 20px;
      margin-bottom: 30px;
      
      .tech-item {
        h4 {
          font-size: 14px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 12px;
        }
        
        .tech-tags {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
        }
      }
    }
    
    .principle-section {
      margin-bottom: 30px;
      
      .principle-content {
        margin-top: 16px;
        
        .principle-step {
          display: flex;
          gap: 16px;
          margin-bottom: 20px;
          
          &:last-child {
            margin-bottom: 0;
          }
          
          .step-number {
            flex-shrink: 0;
            width: 36px;
            height: 36px;
            background: #409EFF;
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 16px;
          }
          
          .step-content {
            flex: 1;
            padding-top: 4px;
            
            h5 {
              font-size: 14px;
              font-weight: 600;
              color: #303133;
              margin-bottom: 8px;
            }
            
            p {
              font-size: 13px;
              color: #606266;
              line-height: 1.8;
              margin: 0;
            }
          }
        }
      }
    }
    
    .usage-section {
      padding: 20px 0;
    }
  }
}
</style>
