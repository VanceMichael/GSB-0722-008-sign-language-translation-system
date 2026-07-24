<template>
  <div class="app-container">
    <el-container>
      <el-header class="app-header">
        <div class="header-content">
          <div class="logo">
            <el-icon size="32" color="#409EFF"><Hand /></el-icon>
            <span class="title">手语识别翻译系统</span>
          </div>
          <div class="nav-menu">
            <el-menu
              :default-active="activeMenu"
              mode="horizontal"
              background-color="transparent"
              text-color="#606266"
              active-text-color="#409EFF"
              router
            >
              <el-menu-item index="/">
                <el-icon><VideoCamera /></el-icon>
                <span>实时识别</span>
              </el-menu-item>
              <el-menu-item index="/learning">
                <el-icon><Reading /></el-icon>
                <span>学习模式</span>
              </el-menu-item>
              <el-menu-item index="/about">
                <el-icon><InfoFilled /></el-icon>
                <span>关于</span>
              </el-menu-item>
            </el-menu>
          </div>
        </div>
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const activeMenu = computed(() => {
  return route.path
})
</script>

<style lang="scss" scoped>
.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.app-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid #e4e7ed;
  height: 60px;
  padding: 0;

  .header-content {
    max-width: 1400px;
    margin: 0 auto;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;

    .logo {
      display: flex;
      align-items: center;
      gap: 10px;

      .title {
        font-size: 20px;
        font-weight: 600;
        background: linear-gradient(135deg, #409EFF 0%, #67C23A 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }
    }

    .nav-menu {
      :deep(.el-menu) {
        border-bottom: none;
      }

      :deep(.el-menu-item) {
        border-bottom: none;
        font-weight: 500;

        &:hover {
          background: rgba(64, 158, 255, 0.1);
        }

        &.is-active {
          background: rgba(64, 158, 255, 0.15);
        }
      }
    }
  }
}

.app-main {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
  box-sizing: border-box;
}
</style>
