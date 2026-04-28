<template>
  <div class="topic-detail-container">
    <header class="header">
      <div class="header-left">
        <button class="btn btn-secondary btn-sm" @click="goBack">← 返回</button>
        <h1>🐟 话题详情</h1>
      </div>
      <div class="header-right">
        <div class="user-info">
          <span class="username">👤 {{ user.username }}</span>
          <span class="title-badge" :style="{ backgroundColor: myTitle.title_color }">
            {{ myTitle.title }}
          </span>
        </div>
        <button class="btn btn-secondary btn-sm" @click="goToExchange">返回交易</button>
        <button class="btn btn-secondary btn-sm" @click="goToCommunity">社区首页</button>
      </div>
    </header>

    <main class="main-content">
      <div v-if="loading" class="loading">
        加载中...
      </div>

      <div v-else-if="topic" class="topic-detail">
        <div class="card topic-card">
          <div class="topic-header">
            <div class="topic-author">
              <span class="author-avatar">👤</span>
              <div class="author-info">
                <span class="author-name">{{ topic.username }}</span>
                <div class="author-meta">
                  <span
                    v-if="topic.user_title"
                    class="author-title"
                    :style="{ backgroundColor: topic.user_title_color }"
                  >
                    {{ topic.user_title }}
                  </span>
                  <span
                    v-if="topic.show_return_rate"
                    class="author-return"
                    :class="getReturnRateClass(topic.user_return_rate)"
                  >
                    收益率: {{ formatReturnRate(topic.user_return_rate) }}
                  </span>
                </div>
              </div>
            </div>
            <span class="topic-time">{{ formatTime(topic.created_at) }}</span>
          </div>

          <h2 class="topic-title">{{ topic.title }}</h2>
          <div class="topic-content">
            <p>{{ topic.content }}</p>
          </div>

          <div v-if="topic.stock_trend" class="topic-trend">
            <div class="trend-header">
              <span class="trend-stock">{{ topic.stock_trend.stock_name }}</span>
              <span class="trend-period">
                {{ formatTime(topic.start_time) }} - {{ formatTime(topic.end_time) }}
              </span>
            </div>
            <div ref="trendChartRef" class="trend-chart"></div>
            <div class="trend-summary">
              <div class="summary-item">
                <span class="summary-label">起始价</span>
                <span class="summary-value">¥{{ topic.stock_trend.start_price?.toFixed(2) }}</span>
              </div>
              <div class="summary-item">
                <span class="summary-label">结束价</span>
                <span class="summary-value">¥{{ topic.stock_trend.end_price?.toFixed(2) }}</span>
              </div>
              <div class="summary-item">
                <span class="summary-label">涨跌幅</span>
                <span
                  class="summary-value trend-change"
                  :class="topic.stock_trend.change_percent >= 0 ? 'text-success' : 'text-danger'"
                >
                  {{ formatChange(topic.stock_trend.change_percent) }}
                </span>
              </div>
            </div>
          </div>

          <div v-if="topic.stock_name" class="topic-stock-info">
            <span class="stock-badge">📈 {{ topic.stock_name }} ({{ topic.stock_code }})</span>
          </div>
        </div>

        <div class="card comment-section">
          <div class="comment-header">
            <h3>💬 回复 ({{ comments.length }})</h3>
          </div>

          <div class="comment-form">
            <textarea
              v-model="newComment.content"
              class="form-textarea"
              placeholder="写下你的看法..."
              rows="3"
            ></textarea>
            <div class="comment-form-footer">
              <label class="checkbox-label">
                <input type="checkbox" v-model="newComment.show_return_rate" />
                显示我的收益率
              </label>
              <button
                class="btn btn-primary"
                @click="handleSubmitComment"
                :disabled="submitting || !newComment.content.trim()"
              >
                {{ submitting ? '发表中...' : '发表回复' }}
              </button>
            </div>
          </div>

          <div class="comments-list">
            <div
              v-for="comment in comments"
              :key="comment.id"
              class="comment-item"
            >
              <div class="comment-header">
                <div class="comment-author">
                  <span class="author-avatar">👤</span>
                  <div class="author-info">
                    <span class="author-name">{{ comment.username }}</span>
                    <div class="author-meta">
                      <span
                        v-if="comment.user_title"
                        class="author-title"
                        :style="{ backgroundColor: comment.user_title_color }"
                      >
                        {{ comment.user_title }}
                      </span>
                      <span
                        v-if="comment.show_return_rate"
                        class="author-return"
                        :class="getReturnRateClass(comment.user_return_rate)"
                      >
                        收益率: {{ formatReturnRate(comment.user_return_rate) }}
                      </span>
                    </div>
                  </div>
                </div>
                <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
              </div>
              <div class="comment-content">
                {{ comment.content }}
              </div>
            </div>

            <div v-if="comments.length === 0" class="no-comments">
              暂无回复，快来抢沙发吧！
            </div>
          </div>
        </div>
      </div>

      <div v-else class="not-found">
        话题不存在
      </div>
    </main>

    <div v-if="toast.message" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getCurrentUser } from '../api/auth'
import {
  getTopic, getComments, createComment, getMyTitle
} from '../api/community'
import { removeToken } from '../utils/auth'

const route = useRoute()
const router = useRouter()

const user = ref({ username: '', balance: 0 })
const topic = ref(null)
const comments = ref([])
const loading = ref(true)
const trendChartRef = ref(null)
let chartInstance = null

const myTitle = ref({
  return_rate: 0,
  title: '新手交易者',
  title_color: '#409eff'
})

const newComment = ref({
  content: '',
  show_return_rate: false
})

const submitting = ref(false)

const toast = ref({ message: '', type: '' })

const showToast = (message, type = 'success') => {
  toast.value = { message, type }
  setTimeout(() => {
    toast.value = { message: '', type: '' }
  }, 3000)
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatReturnRate = (rate) => {
  if (rate === null || rate === undefined) return ''
  const percent = (rate * 100).toFixed(2)
  return rate >= 0 ? `+${percent}%` : `${percent}%`
}

const formatChange = (change) => {
  if (change === null || change === undefined) return '0.00%'
  return change >= 0 ? `+${change.toFixed(2)}%` : `${change.toFixed(2)}%`
}

const getReturnRateClass = (rate) => {
  if (rate === null || rate === undefined) return ''
  return rate >= 0 ? 'text-success' : 'text-danger'
}

const initTrendChart = () => {
  if (!topic.value || !topic.value.stock_trend) return
  if (!trendChartRef.value) return
  
  const history = topic.value.stock_trend.price_history
  if (!history || history.length === 0) return
  
  if (chartInstance) {
    chartInstance.dispose()
  }
  
  chartInstance = echarts.init(trendChartRef.value)
  
  const times = history.map(h => {
    const date = new Date(h.recorded_at)
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  })
  const prices = history.map(h => h.price)
  
  const isPositive = topic.value.stock_trend.change_percent >= 0
  const lineColor = isPositive ? '#67c23a' : '#f56c6c'
  const areaColor = isPositive ? 'rgba(103, 194, 58, 0.2)' : 'rgba(245, 108, 108, 0.2)'
  
  const option = {
    grid: {
      left: '5%',
      right: '3%',
      bottom: '20%',
      top: '10%'
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        return `${params[0].axisValue}<br/>价格: ¥${params[0].value}`
      }
    },
    xAxis: {
      type: 'category',
      data: times,
      axisLabel: {
        rotate: 45,
        fontSize: 11,
        margin: 8
      }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLabel: {
        formatter: '¥{value}',
        fontSize: 11
      }
    },
    series: [
      {
        data: prices,
        type: 'line',
        smooth: true,
        areaStyle: {
          color: areaColor
        },
        lineStyle: {
          color: lineColor,
          width: 2
        },
        itemStyle: {
          color: lineColor
        }
      }
    ]
  }
  
  chartInstance.setOption(option)
}

watch(
  () => topic.value?.stock_trend,
  async (newVal) => {
    if (newVal) {
      await nextTick()
      setTimeout(() => {
        initTrendChart()
      }, 100)
    }
  }
)

const loadTopic = async () => {
  const topicId = route.params.id
  if (!topicId) return
  
  loading.value = true
  try {
    topic.value = await getTopic(topicId)
    comments.value = await getComments(topicId, 50, 0)
  } catch (error) {
    console.error('加载话题失败:', error)
    showToast('加载话题失败', 'error')
  } finally {
    loading.value = false
  }
}

const loadMyTitle = async () => {
  try {
    const response = await getMyTitle()
    myTitle.value = response
  } catch (error) {
    console.error('获取头衔失败:', error)
  }
}

const loadUserData = async () => {
  try {
    const response = await getCurrentUser()
    user.value = response
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
}

const handleSubmitComment = async () => {
  if (!newComment.value.content.trim()) {
    showToast('请输入回复内容', 'error')
    return
  }
  
  const topicId = route.params.id
  if (!topicId) return
  
  submitting.value = true
  try {
    await createComment(topicId, {
      content: newComment.value.content,
      show_return_rate: newComment.value.show_return_rate
    })
    
    showToast('回复发表成功！', 'success')
    newComment.value = {
      content: '',
      show_return_rate: false
    }
    
    comments.value = await getComments(topicId, 50, 0)
  } catch (error) {
    const errMsg = error.response?.data?.detail || '发表失败'
    showToast(errMsg, 'error')
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  router.back()
}

const goToCommunity = () => {
  router.push('/community')
}

const goToExchange = () => {
  router.push('/')
}

const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

onMounted(async () => {
  await Promise.all([
    loadUserData(),
    loadMyTitle()
  ])
  await loadTopic()
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.topic-detail-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 16px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left h1 {
  color: white;
  font-size: 20px;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  color: white;
  font-size: 14px;
}

.title-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-weight: 600;
  color: white;
  font-size: 12px;
}

.btn-sm {
  padding: 8px 16px;
  font-size: 14px;
}

.main-content {
  max-width: 900px;
  margin: 20px auto;
  padding: 0 20px;
}

.loading,
.not-found {
  text-align: center;
  padding: 60px;
  color: #909399;
  font-size: 16px;
}

.card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.topic-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.topic-author {
  display: flex;
  align-items: center;
  gap: 12px;
}

.author-avatar {
  font-size: 28px;
}

.author-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.author-name {
  font-weight: 600;
  color: #303133;
  font-size: 15px;
}

.author-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.author-title {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  color: white;
  display: inline-block;
}

.author-return {
  font-size: 12px;
  font-weight: 500;
}

.topic-time {
  color: #909399;
  font-size: 13px;
}

.topic-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 16px 0;
  line-height: 1.5;
}

.topic-content {
  color: #606266;
  font-size: 15px;
  line-height: 1.8;
  margin-bottom: 20px;
}

.topic-content p {
  margin: 0;
  white-space: pre-wrap;
}

.topic-trend {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 16px;
}

.trend-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.trend-stock {
  font-weight: 600;
  color: #303133;
  font-size: 15px;
}

.trend-period {
  color: #909399;
  font-size: 13px;
}

.trend-chart {
  height: 200px;
  margin-bottom: 20px;
}

.trend-summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.summary-item {
  text-align: center;
  padding: 12px;
  background-color: white;
  border-radius: 8px;
}

.summary-label {
  display: block;
  color: #909399;
  font-size: 12px;
  margin-bottom: 4px;
}

.summary-value {
  display: block;
  font-weight: 600;
  color: #303133;
  font-size: 16px;
}

.trend-change {
  font-size: 18px;
}

.topic-stock-info {
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.stock-badge {
  display: inline-block;
  padding: 6px 16px;
  background-color: #ecf5ff;
  color: #409eff;
  border-radius: 16px;
  font-weight: 500;
  font-size: 14px;
}

.comment-section {
  padding: 0;
  overflow: hidden;
}

.comment-header {
  padding: 20px 24px;
  border-bottom: 1px solid #ebeef5;
}

.comment-header h3 {
  margin: 0;
  color: #303133;
  font-size: 16px;
}

.comment-form {
  padding: 20px 24px;
  border-bottom: 1px solid #ebeef5;
  background-color: #fafafa;
}

.form-textarea {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  font-size: 14px;
  resize: vertical;
  font-family: inherit;
  box-sizing: border-box;
  transition: border-color 0.2s;
}

.form-textarea:focus {
  outline: none;
  border-color: #409eff;
}

.comment-form-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
  color: #606266;
}

.checkbox-label input[type="checkbox"] {
  width: 16px;
  height: 16px;
}

.comments-list {
  padding: 0 24px;
}

.comment-item {
  padding: 20px 0;
  border-bottom: 1px solid #ebeef5;
}

.comment-item:last-child {
  border-bottom: none;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
  padding: 0;
  border: none;
}

.comment-author {
  display: flex;
  align-items: center;
  gap: 10px;
}

.comment-author .author-avatar {
  font-size: 24px;
}

.comment-time {
  color: #909399;
  font-size: 12px;
}

.comment-content {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  padding-left: 34px;
  white-space: pre-wrap;
}

.no-comments {
  text-align: center;
  padding: 40px;
  color: #909399;
  font-size: 14px;
}

.toast {
  position: fixed;
  top: 80px;
  right: 20px;
  padding: 12px 20px;
  border-radius: 6px;
  color: white;
  font-size: 14px;
  z-index: 1000;
  animation: slideIn 0.3s ease;
}

.toast.success {
  background-color: #67c23a;
}

.toast.error {
  background-color: #f56c6c;
}

@keyframes slideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.text-success {
  color: #67c23a;
}

.text-danger {
  color: #f56c6c;
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    gap: 12px;
  }
  
  .header-left {
    width: 100%;
    justify-content: flex-start;
  }
  
  .header-right {
    width: 100%;
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .trend-summary {
    grid-template-columns: 1fr;
    gap: 8px;
  }
  
  .comment-form-footer {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
}
</style>
