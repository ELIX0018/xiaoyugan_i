<template>
  <div class="register-container">
    <div class="register-card">
      <div class="header">
        <h1>🐟 创建账户</h1>
        <p>注册小鱼干股票交易系统，开始您的投资之旅</p>
      </div>
      
      <form @submit.prevent="handleRegister" class="form">
        <div class="form-group">
          <label>用户名</label>
          <input
            type="text"
            v-model="username"
            class="input-field"
            placeholder="请输入用户名"
            required
          />
        </div>
        
        <div class="form-group">
          <label>密码</label>
          <input
            type="password"
            v-model="password"
            class="input-field"
            placeholder="请输入密码"
            required
          />
        </div>
        
        <div class="form-group">
          <label>确认密码</label>
          <input
            type="password"
            v-model="confirmPassword"
            class="input-field"
            placeholder="请再次输入密码"
            required
          />
        </div>
        
        <div class="info-box">
          <p>💡 新用户注册即送 <strong>1000元</strong> 启动资金！</p>
        </div>
        
        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>
        
        <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
          {{ loading ? '注册中...' : '立即注册' }}
        </button>
      </form>
      
      <div class="footer">
        <span>已有账户？</span>
        <router-link to="/login" class="link">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { register, login } from '../api/auth'
import { setToken } from '../utils/auth'

const router = useRouter()
const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const errorMessage = ref('')
const loading = ref(false)

const handleRegister = async () => {
  if (!username.value.trim()) {
    errorMessage.value = '请输入用户名'
    return
  }
  
  if (!password.value) {
    errorMessage.value = '请输入密码'
    return
  }
  
  if (password.value !== confirmPassword.value) {
    errorMessage.value = '两次输入的密码不一致'
    return
  }
  
  if (password.value.length < 4) {
    errorMessage.value = '密码长度至少4位'
    return
  }
  
  loading.value = true
  errorMessage.value = ''
  
  try {
    await register(username.value.trim(), password.value)
    
    const loginResponse = await login(username.value.trim(), password.value)
    setToken(loginResponse.access_token)
    router.push('/')
  } catch (error) {
    if (error.response && error.response.data) {
      errorMessage.value = error.response.data.detail || '注册失败'
    } else {
      errorMessage.value = '网络错误，请稍后重试'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.header {
  text-align: center;
  margin-bottom: 32px;
}

.header h1 {
  font-size: 24px;
  color: #303133;
  margin-bottom: 8px;
}

.header p {
  color: #909399;
  font-size: 14px;
}

.form {
  margin-bottom: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #606266;
}

.info-box {
  background-color: #ecf5ff;
  border: 1px solid #b3d8ff;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 16px;
}

.info-box p {
  color: #409eff;
  font-size: 14px;
  margin: 0;
}

.error-message {
  background-color: #fef0f0;
  color: #f56c6c;
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 16px;
  font-size: 14px;
}

.btn-block {
  width: 100%;
}

.footer {
  text-align: center;
  font-size: 14px;
  color: #909399;
}

.link {
  color: #409eff;
  text-decoration: none;
  margin-left: 4px;
}

.link:hover {
  text-decoration: underline;
}
</style>
