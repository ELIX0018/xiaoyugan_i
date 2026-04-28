<template>
  <div class="community-container">
    <header class="header">
      <div class="header-left">
        <h1>🐟 小鱼干社区</h1>
      </div>
      <div class="header-right">
        <div class="user-info">
          <span class="username">👤 {{ user.username }}</span>
          <span class="title-badge" :style="{ backgroundColor: myTitle.title_color }">
            {{ myTitle.title }}
          </span>
          <span class="return-rate" :class="returnRateClass">
            收益率: {{ formatReturnRate(myTitle.return_rate) }}
          </span>
        </div>
        <button class="btn btn-secondary btn-sm" @click="goToExchange">返回交易</button>
        <button class="btn btn-primary btn-sm" @click="showCreateModal = true">
          📝 发表话题
        </button>
      </div>
    </header>

    <main class="main-content">
      <div class="content-left">
        <div class="card filter-card">
          <div class="filter-section">
            <label>筛选股票:</label>
            <select v-model="filterStockCode" @change="loadTopics" class="filter-select">
              <option value="">全部股票</option>
              <option v-for="stock in stockList" :key="stock.code" :value="stock.code">
                {{ stock.name }} ({{ stock.code }})
              </option>
            </select>
          </div>
        </div>

        <div class="topics-list">
          <div
            v-for="topic in topics"
            :key="topic.id"
            class="topic-card card"
            @click="viewTopic(topic)"
          >
            <div class="topic-header">
              <div class="topic-author">
                <span class="author-avatar">👤</span>
                <div class="author-info">
                  <span class="author-name">{{ topic.username }}</span>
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
              <span class="topic-time">{{ formatTime(topic.created_at) }}</span>
            </div>

            <div class="topic-content">
              <h3 class="topic-title">{{ topic.title }}</h3>
              <p class="topic-text">{{ truncateContent(topic.content) }}</p>
            </div>

            <div v-if="topic.stock_trend" class="topic-trend">
              <div class="trend-header">
                <span class="trend-stock">{{ topic.stock_trend.stock_name }}</span>
                <span class="trend-period">
                  {{ formatTime(topic.start_time) }} - {{ formatTime(topic.end_time) }}
                </span>
              </div>
              <div class="trend-chart" :ref="el => setTrendChartRef(topic.id, el)">
              </div>
              <div class="trend-summary">
                <span>起始价: ¥{{ topic.stock_trend.start_price?.toFixed(2) }}</span>
                <span>结束价: ¥{{ topic.stock_trend.end_price?.toFixed(2) }}</span>
                <span
                  class="trend-change"
                  :class="topic.stock_trend.change_percent >= 0 ? 'text-success' : 'text-danger'"
                >
                  涨跌: {{ formatChange(topic.stock_trend.change_percent) }}
                </span>
              </div>
            </div>

            <div class="topic-footer">
              <span class="topic-stock" v-if="topic.stock_name">
                📈 {{ topic.stock_name }} ({{ topic.stock_code }})
              </span>
              <span class="topic-comments">💬 {{ topic.comment_count }} 条回复</span>
            </div>
          </div>

          <div v-if="topics.length === 0 && !loading" class="no-topics">
            暂无话题，快来发表第一个话题吧！
          </div>

          <div v-if="loading" class="loading">
            加载中...
          </div>
        </div>
      </div>

      <div class="content-right">
        <div class="card my-status-card">
          <h3>📊 我的状态</h3>
          <div class="status-content">
            <div class="status-item">
              <span class="status-label">当前头衔</span>
              <span class="status-value title-badge" :style="{ backgroundColor: myTitle.title_color }">
                {{ myTitle.title }}
              </span>
            </div>
            <div class="status-item">
              <span class="status-label">收益率</span>
              <span class="status-value" :class="returnRateClass">
                {{ formatReturnRate(myTitle.return_rate) }}
              </span>
            </div>
          </div>
          <div class="title-rules">
            <h4>头衔规则</h4>
            <div class="rules-list">
              <div class="rule-item" v-for="(rule, index) in titleRules" :key="index">
                <span class="rule-badge" :style="{ backgroundColor: rule.color }">
                  {{ rule.title }}
                </span>
                <span class="rule-range">{{ rule.range }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeCreateModal">
      <div class="modal-content modal-large">
        <div class="modal-header">
          <h3>📝 发表新话题</h3>
          <button class="modal-close" @click="closeCreateModal">×</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="handleCreateTopic" class="create-form">
            <div class="form-group">
              <label>话题标题 *</label>
              <input
                v-model="newTopic.title"
                type="text"
                class="form-input"
                placeholder="请输入话题标题"
                required
              />
            </div>

            <div class="form-group">
              <label>话题内容 *</label>
              <textarea
                v-model="newTopic.content"
                class="form-textarea"
                placeholder="请输入话题内容"
                rows="6"
                required
              ></textarea>
            </div>

            <div class="form-section">
              <h4>📈 关联股票（可选）</h4>
              <div class="form-group">
                <label>选择股票</label>
                <select v-model="newTopic.stock_code" class="form-select">
                  <option value="">不关联股票</option>
                  <option v-for="stock in stockList" :key="stock.code" :value="stock.code">
                    {{ stock.name }} ({{ stock.code }})
                  </option>
                </select>
              </div>

              <div v-if="newTopic.stock_code" class="form-group">
                <label>选择时间范围</label>
                <div class="time-range">
                  <div class="time-input">
                    <label>开始时间</label>
                    <input
                      type="datetime-local"
                      v-model="newTopic.start_time_str"
                      class="form-input"
                    />
                  </div>
                  <div class="time-input">
                    <label>结束时间</label>
                    <input
                      type="datetime-local"
                      v-model="newTopic.end_time_str"
                      class="form-input"
                    />
                  </div>
                </div>
                <div class="time-quick">
                  <span class="quick-label">快捷选择:</span>
                  <button type="button" class="btn-quick" @click="setQuickTime(1)">最近1分钟</button>
                  <button type="button" class="btn-quick" @click="setQuickTime(5)">最近5分钟</button>
                  <button type="button" class="btn-quick" @click="setQuickTime(30)">最近30分钟</button>
                </div>
              </div>
            </div>

            <div class="form-group checkbox-group">
              <label>
                <input type="checkbox" v-model="newTopic.show_return_rate" />
                显示我的收益率
              </label>
            </div>
          </form>
        </div>
        <div class="modal-footer">
          <button
            class="btn btn-primary"
            @click="handleCreateTopic"
            :disabled="submitting"
          >
            {{ submitting ? '发布中...' : '发布话题' }}
          </button>
          <button class="btn btn-secondary" @click="closeCreateModal">取消</button>
        </div>
      </div>
    </div>

    <div v-if="toast.message" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getCurrentUser } from '../api/auth'
import { getStockList } from '../api/stock'
import {
  getTopics, createTopic, getMyTitle
} from '../api/community'
import { removeToken } from '../utils/auth'

const router = useRouter()

const user = ref({ username: '', balance: 0 })
const stockList = ref([])
const topics = ref([])
const loading = ref(false)
const filterStockCode = ref('')

const myTitle = ref({
  return_rate: 0,
  title: '新手交易者',
  title_color: '#409eff'
})

const showCreateModal = ref(false)
const submitting = ref(false)
const newTopic = ref({
  title: '',
  content: '',
  stock_code: '',
  start_time_str: '',
  end_time_str: '',
  show_return_rate: false
})

const toast = ref({ message: '', type: '' })

const trendChartRefs = ref({})
const trendCharts = ref({})

const titleRules = ref([
  { title: '韭菜', color: '#909399', range: '< -50%' },
  { title: '亏损投资者', color: '#f56c6c', range: '-50% ~ -20%' },
  { title: '谨慎投资者', color: '#e6a23c', range: '-20% ~ 0%' },
  { title: '新手交易者', color: '#409eff', range: '0% ~ 20%' },
  { title: '初级投资者', color: '#67c23a', range: '20% ~ 50%' },
  { title: '资深交易者', color: '#e6a23c', range: '50% ~ 100%' },
  { title: '投资高手', color: '#f56c6c', range: '100% ~ 200%' },
  { title: '股神', color: '#67c23a', range: '≥ 200%' }
])

const returnRateClass = computed(() => {
  if (myTitle.value.return_rate >= 0) return 'text-success'
  return 'text-danger'
})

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

const truncateContent = (content) => {
  if (!content) return ''
  if (content.length > 200) {
    return content.substring(0, 200) + '...'
  }
  return content
}

const setTrendChartRef = (topicId, el) => {
  trendChartRefs.value[topicId] = el
}

const initTrendChart = (topic) => {
  if (!topic.stock_trend || !topic.stock_trend.price_history) return
  
  const el = trendChartRefs.value[topic.id]
  if (!el) return
  
  if (trendCharts.value[topic.id]) {
    trendCharts.value[topic.id].dispose()
  }
  
  const chart = echarts.init(el)
  trendCharts.value[topic.id] = chart
  
  const history = topic.stock_trend.price_history
  const times = history.map(h => {
    const date = new Date(h.recorded_at)
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  })
  const prices = history.map(h => h.price)
  
  const isPositive = topic.stock_trend.change_percent >= 0
  const lineColor = isPositive ? '#67c23a' : '#f56c6c'
  const areaColor = isPositive ? 'rgba(103, 194, 58, 0.2)' : 'rgba(245, 108, 108, 0.2)'
  
  const option = {
    grid: {
      left: '8%',
      right: '4%',
      bottom: '22%',
      top: '8%'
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
        fontSize: 10,
        margin: 8
      }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLabel: {
        formatter: '¥{value}',
        fontSize: 10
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
  
  chart.setOption(option)
}

const loadTopics = async () => {
  loading.value = true
  try {
    const response = await getTopics(filterStockCode.value || null, 20, 0)
    topics.value = response
    
    await nextTick()
    topics.value.forEach(topic => {
      if (topic.stock_trend) {
        initTrendChart(topic)
      }
    })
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

const loadStockList = async () => {
  try {
    const response = await getStockList()
    stockList.value = response
  } catch (error) {
    console.error('获取股票列表失败:', error)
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

const viewTopic = (topic) => {
  router.push(`/community/topic/${topic.id}`)
}

const goToExchange = () => {
  router.push('/')
}

const closeCreateModal = () => {
  showCreateModal.value = false
  newTopic.value = {
    title: '',
    content: '',
    stock_code: '',
    start_time_str: '',
    end_time_str: '',
    show_return_rate: false
  }
}

const setQuickTime = (minutes) => {
  const now = new Date()
  const start = new Date(now.getTime() - minutes * 60000)
  
  const formatDateTime = (date) => {
    const pad = (n) => n.toString().padStart(2, '0')
    return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
  }
  
  newTopic.value.start_time_str = formatDateTime(start)
  newTopic.value.end_time_str = formatDateTime(now)
}

const handleCreateTopic = async () => {
  if (!newTopic.value.title.trim() || !newTopic.value.content.trim()) {
    showToast('请填写标题和内容', 'error')
    return
  }
  
  submitting.value = true
  try {
    const data = {
      title: newTopic.value.title,
      content: newTopic.value.content,
      stock_code: newTopic.value.stock_code || null,
      show_return_rate: newTopic.value.show_return_rate
    }
    
    if (newTopic.value.stock_code && newTopic.value.start_time_str && newTopic.value.end_time_str) {
      data.start_time = new Date(newTopic.value.start_time_str)
      data.end_time = new Date(newTopic.value.end_time_str)
    }
    
    await createTopic(data)
    showToast('话题发布成功！', 'success')
    closeCreateModal()
    await loadTopics()
  } catch (error) {
    const errMsg = error.response?.data?.detail || '发布失败'
    showToast(errMsg, 'error')
  } finally {
    submitting.value = false
  }
}

const logout = () => {
  removeToken()
  router.push('/login')
}

onMounted(async () => {
  await Promise.all([
    loadUserData(),
    loadStockList(),
    loadMyTitle()
  ])
  await loadTopics()
})
</script>

<style scoped>
.community-container {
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

.return-rate {
  font-weight: 500;
}

.btn-sm {
  padding: 8px 16px;
  font-size: 14px;
}

.main-content {
  max-width: 1400px;
  margin: 20px auto;
  padding: 0 20px;
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 20px;
}

.card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.filter-card {
  margin-bottom: 16px;
}

.filter-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.filter-section label {
  font-weight: 500;
  color: #606266;
}

.filter-select {
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  min-width: 180px;
}

.topics-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.topic-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.topic-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.topic-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.topic-author {
  display: flex;
  align-items: center;
  gap: 10px;
}

.author-avatar {
  font-size: 24px;
}

.author-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.author-name {
  font-weight: 600;
  color: #303133;
}

.author-title {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  color: white;
  display: inline-block;
  margin-right: 8px;
}

.author-return {
  font-size: 12px;
  font-weight: 500;
}

.topic-time {
  color: #909399;
  font-size: 12px;
}

.topic-content {
  margin-bottom: 16px;
}

.topic-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.topic-text {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  margin: 0;
}

.topic-trend {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
}

.trend-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.trend-stock {
  font-weight: 600;
  color: #303133;
}

.trend-period {
  color: #909399;
  font-size: 12px;
}

.trend-chart {
  height: 150px;
  margin-bottom: 20px;
}

.trend-summary {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: #606266;
}

.trend-change {
  font-weight: 600;
}

.topic-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  font-size: 13px;
  color: #909399;
}

.topic-stock {
  color: #409eff;
  font-weight: 500;
}

.topic-comments {
  color: #606266;
}

.no-topics,
.loading {
  text-align: center;
  padding: 40px;
  color: #909399;
  font-size: 14px;
}

.my-status-card h3 {
  margin-bottom: 16px;
  color: #303133;
  font-size: 16px;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 12px;
}

.status-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-label {
  color: #909399;
  font-size: 14px;
}

.status-value {
  font-weight: 600;
  color: #303133;
}

.title-rules h4 {
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
}

.rules-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rule-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.rule-badge {
  padding: 2px 8px;
  border-radius: 10px;
  color: white;
  font-size: 11px;
}

.rule-range {
  color: #909399;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background-color: white;
  border-radius: 12px;
  max-width: 600px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-large {
  max-width: 700px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #ebeef5;
}

.modal-header h3 {
  margin: 0;
  color: #303133;
  font-size: 18px;
}

.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  color: #909399;
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.modal-close:hover {
  color: #606266;
}

.modal-body {
  padding: 20px 24px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #ebeef5;
}

.create-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 500;
  color: #606266;
  font-size: 14px;
}

.form-input,
.form-select,
.form-textarea {
  padding: 10px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.2s;
}

.form-input:focus,
.form-select:focus,
.form-textarea:focus {
  outline: none;
  border-color: #409eff;
}

.form-textarea {
  resize: vertical;
  font-family: inherit;
}

.form-section {
  padding: 16px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.form-section h4 {
  margin: 0 0 16px 0;
  color: #303133;
  font-size: 14px;
}

.time-range {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.time-input {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.time-input label {
  font-size: 12px;
  color: #909399;
}

.time-quick {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  flex-wrap: wrap;
}

.quick-label {
  font-size: 12px;
  color: #909399;
}

.btn-quick {
  padding: 4px 12px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-quick:hover {
  border-color: #409eff;
  color: #409eff;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-group input[type="checkbox"] {
  width: 16px;
  height: 16px;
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

@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 1fr;
  }
  
  .content-right {
    display: none;
  }
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    gap: 12px;
  }
  
  .user-info {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .header-right {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .time-range {
    grid-template-columns: 1fr;
  }
}
</style>
