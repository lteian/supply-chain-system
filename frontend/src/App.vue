<template>
  <div id="app">
    <el-config-provider :locale="zhCn">
      <div class="layout-container" v-if="token">
        <el-container>
          <el-aside width="220px" class="aside">
            <div class="sidebar-header">
              <h2>供应链系统</h2>
            </div>
            <el-menu
              :default-active="activeMenu"
              @select="handleMenuSelect"
              background-color="#304156"
              text-color="#bfcbd9"
              active-text-color="#409eff">
              <el-menu-item index="/contacts">
                <el-icon><User /></el-icon>
                <span>联系人管理</span>
              </el-menu-item>
              <el-menu-item index="/settings" v-if="isAdmin">
                <el-icon><Setting /></el-icon>
                <span>系统设置</span>
              </el-menu-item>
            </el-menu>
          </el-aside>
          <el-container>
            <el-header class="header">
              <div class="header-content">
                <span class="username">欢迎，{{ username }}</span>
                <span class="role-badge">{{ username }}</span>
                <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
              </div>
            </el-header>
            <el-main>
              <router-view />
            </el-main>
          </el-container>
        </el-container>
      </div>
      <div id="login-container" class="login-container">
        <el-card class="login-card">
          <template #header>
            <h2>供应链管理系统登录</h2>
            <p>请输入账号信息进行登录</p>
          </template>
          <el-form :model="loginForm" @submit.prevent="handleLogin">
            <el-form-item label="用户名">
              <el-input v-model="loginForm.username" placeholder="请输入用户名" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" native-type="submit" :loading="loading">登录</el-button>
            </el-form-item>
          </el-form>
          <el-divider />
          <el-alert type="info" :closable="false">
            <p>管理员账号：admin / admin123</p>
          </el-alert>
        </el-card>
      </div>
    </el-config-provider>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'

const router = useRouter()
const route = useRoute()

// Login state
const loginForm = ref({ username: '', password: '' })
const loading = ref(false)
const token = ref(localStorage.getItem('token'))
const currentUser = ref(JSON.parse(localStorage.getItem('user') || 'null'))

// Computed
const username = computed(() => currentUser.value?.username || '')
const isAdmin = computed(() => currentUser.value?.role === 'admin')
const activeMenu = computed(() => route.path)

// API client
const api = axios.create({ baseURL: '/api' })
api.interceptors.request.use((config) => {
  config.headers.Authorization = `Bearer ${localStorage.getItem('token')}`
  return config
})

// Methods
const handleLogin = async () => {
  loading.value = true
  try {
    const formData = new URLSearchParams()
    formData.append('username', loginForm.value.username)
    formData.append('password', loginForm.value.password)
    
    const res = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
    
    localStorage.setItem('token', res.data.access_token)
    const user = { username: loginForm.value.username, role: 'admin' }
    localStorage.setItem('user', JSON.stringify(user))
    
    token.value = res.data.access_token
    currentUser.value = user
    
    ElMessage.success('登录成功')
    router.push('/contacts')
  } catch (error) {
    ElMessage.error('用户名或密码错误')
    console.error('Login error:', error)
  } finally {
    loading.value = false
  }
}

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  token.value = null
  currentUser.value = null
  router.push('/')
}

const handleMenuSelect = (index) => {
  router.push(index)
}

// Auto login check
onMounted(() => {
  if (!token.value && route.path !== '/') {
    router.push('/')
  }
})
</script>

<style>
#app { font-family: Avenir, Helvetica, Arial, sans-serif; }

.layout-container { height: 100vh; }
.aside { background-color: #304156; color: #fff; }
.aside .sidebar-header { padding: 20px; text-align: center; border-bottom: 1px solid #1f2d3d; }
.aside h2 { margin: 0; color: #fff; }
.aside .el-menu { border-right: none; }

.header { background-color: #fff; box-shadow: 0 1px 4px rgba(0,21,41,.08); }
.header .header-content { display: flex; justify-content: space-between; align-items: center; padding: 0 20px; height: 100%; }
.header .username { font-size: 16px; }
.header .role-badge { font-size: 12px; color: #67c23a; margin-right: 10px; }

.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card { width: 400px; }
.login-card h2 { margin: 0 0 10px; color: #409EFF; }
.login-card p { margin: 0; color: #909399; font-size: 14px; }
</style>
