<template>
  <div class="exchange-container">
    <header class="header">
      <div class="header-left">
        <h1>🐟 小鱼干股票交易所</h1>
      </div>
      <div class="header-right">
        <div class="user-info">
          <span class="username">👤 {{ user.username }}</span>
          <span class="balance">💵 余额: ¥{{ user.balance.toFixed(2) }}</span>
          <span class="holdings">📊 持股: {{ holdings.shares }}股</span>
        </div>
        <button class="btn btn-primary btn-sm" @click="logout">退出登录</button>
      </div>
    </header>

    <main class="main-content">
      <div class="left-section">
        <div class="card stock-info-card">
          <div class="stock-header">
            <div>
              <h2>{{ stockInfo.name }}</h2>
              <span class="stock-code">{{ stockInfo.code }}</span>
            </div>
            <div class="price-display">
              <span class="current-price" :class="priceChangeClass">
                ¥{{ stockInfo.current_price.toFixed(2) }}
              </span>
              <span class="price-change" :class="priceChangeClass">
                {{ priceChangeText }}
              </span>
            </div>
          </div>
          <div class="stock-stats">
            <div class="stat-item">
              <span class="stat-label">总流通股</span>
              <span class="stat-value">{{ stockInfo.total_shares.toLocaleString() }}股</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">可交易股</span>
              <span class="stat-value">{{ stockInfo.available_shares.toLocaleString() }}股</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">持仓市值</span>
              <span class="stat-value">¥{{ holdings.market_value.toFixed(2) }}</span>
            </div>
          </div>
        </div>

        <div class="card chart-card">
          <h3>📈 价格走势 (30秒/点)</h3>
          <div ref="chartRef" class="chart-container"></div>
        </div>

        <div class="card trade-card">
          <h3>💱 交易操作</h3>
          <div class="trade-panel">
            <div class="trade-section buy-section">
              <h4>买入</h4>
              <div class="trade-info">
                <span>当前价格: <strong class="text-success">¥{{ stockInfo.current_price.toFixed(2) }}</strong></span>
              </div>
              <div class="trade-form">
                <input
                  type="number"
                  v-model.number="buyShares"
                  class="input-field"
                  placeholder="输入买入股数"
                  min="1"
                />
                <div class="trade-summary">
                  预计花费: <strong>¥{{ buyTotal.toFixed(2) }}</strong>
                </div>
                <button
                  class="btn btn-success btn-block"
                  :disabled="!canBuy || trading"
                  @click="handleBuy"
                >
                  {{ trading ? '交易中...' : '买入' }}
                </button>
              </div>
            </div>

            <div class="trade-section sell-section">
              <h4>卖出</h4>
              <div class="trade-info">
                <span>当前价格: <strong class="text-danger">¥{{ stockInfo.current_price.toFixed(2) }}</strong></span>
              </div>
              <div class="trade-form">
                <input
                  type="number"
                  v-model.number="sellShares"
                  class="input-field"
                  placeholder="输入卖出股数"
                  min="1"
                  :max="holdings.shares"
                />
                <div class="trade-summary">
                  预计收入: <strong>¥{{ sellTotal.toFixed(2) }}</strong>
                </div>
                <button
                  class="btn btn-danger btn-block"
                  :disabled="!canSell || trading"
                  @click="handleSell"
                >
                  {{ trading ? '交易中...' : '卖出' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="right-section">
        <div class="card order-book-card">
          <h3>📋 买卖盘</h3>
          
          <div class="asks-section">
            <div class="section-title">卖出</div>
            <div class="order-list">
              <div
                v-for="(ask, index) in orderBook.asks"
                :key="`ask-${index}`"
                class="order-item ask-item"
              >
                <span class="order-label">卖{{ 3 - index }}</span>
                <span class="order-price text-danger">¥{{ ask.price.toFixed(2) }}</span>
                <span class="order-shares">{{ ask.shares }}股</span>
              </div>
            </div>
          </div>

          <div class="price-divider">
            <span class="current-price-text text-danger" :class="priceChangeClass">
              ¥{{ stockInfo.current_price.toFixed(2) }}
            </span>
          </div>

          <div class="bids-section">
            <div class="order-list">
              <div
                v-for="(bid, index) in orderBook.bids"
                :key="`bid-${index}`"
                class="order-item bid-item"
              >
                <span class="order-label">买{{ index + 1 }}</span>
                <span class="order-price text-success">¥{{ bid.price.toFixed(2) }}</span>
                <span class="order-shares">{{ bid.shares }}股</span>
              </div>
            </div>
            <div class="section-title">买入</div>
          </div>
        </div>

        <div class="card trades-card">
          <h3>📝 交易记录</h3>
          <div class="trades-list">
            <div
              v-for="trade in trades"
              :key="trade.id"
              class="trade-item"
            >
              <div class="trade-header">
                <span class="trade-username">👤 {{ trade.username }}</span>
                <span class="trade-type" :class="trade.trade_type">
                  {{ trade.trade_type === 'buy' ? '买入' : '卖出' }}
                </span>
                <span class="trade-time">{{ formatTime(trade.executed_at) }}</span>
              </div>
              <div class="trade-details">
                <span>{{ trade.shares }}股 × ¥{{ trade.price.toFixed(2) }}</span>
                <span class="trade-amount">= ¥{{ trade.total_amount.toFixed(2) }}</span>
              </div>
            </div>
            <div v-if="trades.length === 0" class="no-trades">
              暂无交易记录
            </div>
          </div>
        </div>
      </div>
    </main>

    <section class="bottom-section">
      <div class="card leaderboard-card">
        <h3>🏆 排行榜</h3>
        <div class="leaderboard-list">
          <div
            v-for="(entry, index) in leaderboard"
            :key="entry.rank"
            class="leaderboard-item"
            :class="`rank-${entry.rank}`"
          >
            <div class="leaderboard-rank">
              <span v-if="entry.rank <= 3" class="rank-medal">
                {{ entry.rank === 1 ? '🥇' : entry.rank === 2 ? '🥈' : '🥉' }}
              </span>
              <span v-else class="rank-number">{{ entry.rank }}</span>
            </div>
            <div class="leaderboard-info">
              <div class="leaderboard-username">{{ entry.username }}</div>
              <div class="leaderboard-detail">
                <div class="detail-item">
                  <span class="detail-label">余额:</span>
                  <span class="detail-value">¥{{ entry.balance.toFixed(2) }}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">持仓:</span>
                  <span class="detail-value">¥{{ entry.holdings_value.toFixed(2) }}</span>
                </div>
              </div>
            </div>
            <div class="leaderboard-net">
              <span class="net-label">净资产</span>
              <span class="net-value">¥{{ entry.net_asset.toFixed(2) }}</span>
            </div>
          </div>
          <div v-if="leaderboard.length === 0" class="no-leaderboard">
            暂无排行数据
          </div>
        </div>
      </div>
    </section>

    <div v-if="toast.message" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getCurrentUser } from '../api/auth'
import {
  getStockInfo, getPriceHistory, getOrderBook,
  buyStock, sellStock, getHoldings, getTrades, getLeaderboard
} from '../api/stock'
import { removeToken } from '../utils/auth'

const router = useRouter()

const chartRef = ref(null)
let chartInstance = null
let refreshInterval = null
let chartRefreshInterval = null
let leaderboardRefreshInterval = null

const user = ref({ username: '', balance: 0 })
const stockInfo = ref({
  name: '',
  code: '',
  current_price: 0,
  total_shares: 0,
  available_shares: 0
})
const holdings = ref({ shares: 0, market_value: 0 })
const orderBook = ref({ bids: [], asks: [] })
const priceHistory = ref([])
const previousPrice = ref(null)
const trades = ref([])
const leaderboard = ref([])

const buyShares = ref(1)
const sellShares = ref(1)
const trading = ref(false)

const toast = ref({ message: '', type: '' })

const buyTotal = computed(() => {
  return buyShares.value * stockInfo.value.current_price
})

const sellTotal = computed(() => {
  return sellShares.value * stockInfo.value.current_price
})

const canBuy = computed(() => {
  return buyShares.value > 0 && buyTotal.value <= user.value.balance
})

const canSell = computed(() => {
  return sellShares.value > 0 && sellShares.value <= holdings.value.shares
})

const priceChangeClass = computed(() => {
  if (previousPrice.value === null) return ''
  if (stockInfo.value.current_price > previousPrice.value) return 'text-success'
  if (stockInfo.value.current_price < previousPrice.value) return 'text-danger'
  return ''
})

const priceChangeText = computed(() => {
  if (previousPrice.value === null || previousPrice.value === stockInfo.value.current_price) {
    return '0.00%'
  }
  const change = ((stockInfo.value.current_price - previousPrice.value) / previousPrice.value) * 100
  const sign = change > 0 ? '+' : ''
  return `${sign}${change.toFixed(2)}%`
})

const showToast = (message, type = 'success') => {
  toast.value = { message, type }
  setTimeout(() => {
    toast.value = { message: '', type: '' }
  }, 3000)
}

const formatTime = (timeStr) => {
  const date = new Date(timeStr)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    updateChart()
  }
}

const MAX_CHART_POINTS = 20

const updateChart = () => {
  if (!chartInstance) return

  const displayData = priceHistory.value.slice(-MAX_CHART_POINTS)
  
  const times = displayData.map(h => {
    const date = new Date(h.recorded_at)
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  })
  
  const prices = displayData.map(h => h.price)

  const option = {
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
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
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLabel: {
        formatter: '¥{value}'
      }
    },
    series: [
      {
        data: prices,
        type: 'line',
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ])
        },
        lineStyle: {
          color: '#409eff',
          width: 2
        },
        itemStyle: {
          color: '#409eff'
        }
      }
    ]
  }

  chartInstance.setOption(option)
}

const fetchAllData = async () => {
  try {
    const [userData, stockData, holdingsData, orderBookData, historyData, tradesData, leaderboardData] = await Promise.all([
      getCurrentUser(),
      getStockInfo(),
      getHoldings(),
      getOrderBook(),
      getPriceHistory(),
      getTrades(10),
      getLeaderboard()
    ])

    previousPrice.value = stockInfo.value.current_price
    
    user.value = userData
    stockInfo.value = stockData
    holdings.value = holdingsData
    orderBook.value = orderBookData
    priceHistory.value = historyData
    trades.value = tradesData
    leaderboard.value = leaderboardData

    await nextTick()
    updateChart()
  } catch (error) {
    console.error('获取数据失败:', error)
  }
}

const fetchRealtimeData = async () => {
  try {
    const [stockData, orderBookData] = await Promise.all([
      getStockInfo(),
      getOrderBook()
    ])

    previousPrice.value = stockInfo.value.current_price
    stockInfo.value = stockData
    orderBook.value = orderBookData
  } catch (error) {
    console.error('获取实时数据失败:', error)
  }
}

const fetchChartData = async () => {
  try {
    const historyData = await getPriceHistory()
    priceHistory.value = historyData
    updateChart()
  } catch (error) {
    console.error('获取图表数据失败:', error)
  }
}

const fetchLeaderboardData = async () => {
  try {
    const leaderboardData = await getLeaderboard()
    leaderboard.value = leaderboardData
  } catch (error) {
    console.error('获取排行榜数据失败:', error)
  }
}

const handleBuy = async () => {
  if (!canBuy.value) return
  
  trading.value = true
  try {
    await buyStock(buyShares.value)
    showToast(`成功买入 ${buyShares.value} 股！`, 'success')
    buyShares.value = 1
    await fetchAllData()
  } catch (error) {
    const errMsg = error.response?.data?.detail || '买入失败'
    showToast(errMsg, 'error')
  } finally {
    trading.value = false
  }
}

const handleSell = async () => {
  if (!canSell.value) return
  
  trading.value = true
  try {
    await sellStock(sellShares.value)
    showToast(`成功卖出 ${sellShares.value} 股！`, 'success')
    sellShares.value = 1
    await fetchAllData()
  } catch (error) {
    const errMsg = error.response?.data?.detail || '卖出失败'
    showToast(errMsg, 'error')
  } finally {
    trading.value = false
  }
}

const logout = () => {
  removeToken()
  router.push('/login')
}

const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

onMounted(async () => {
  await fetchAllData()
  await nextTick()
  initChart()

  refreshInterval = setInterval(async () => {
    await fetchRealtimeData()
  }, 2000)

  chartRefreshInterval = setInterval(async () => {
    await fetchChartData()
  }, 10000)

  leaderboardRefreshInterval = setInterval(async () => {
    await fetchLeaderboardData()
  }, 10000)

  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
  if (chartRefreshInterval) {
    clearInterval(chartRefreshInterval)
  }
  if (leaderboardRefreshInterval) {
    clearInterval(leaderboardRefreshInterval)
  }
  if (chartInstance) {
    chartInstance.dispose()
  }
  window.removeEventListener('resize', handleResize)
})

watch(holdings, (newHoldings) => {
  if (sellShares.value > newHoldings.shares) {
    sellShares.value = Math.max(1, newHoldings.shares)
  }
})
</script>

<style scoped>
.exchange-container {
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
  gap: 20px;
  color: white;
  font-size: 14px;
}

.user-info .username {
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
  grid-template-columns: 2fr 320px;
  gap: 20px;
}

.bottom-section {
  max-width: 1400px;
  margin: 0 auto 20px;
  padding: 0 20px;
}

.card {
  margin-bottom: 20px;
}

.card h3 {
  margin-bottom: 16px;
  color: #303133;
  font-size: 16px;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 12px;
}

.stock-info-card .stock-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.stock-info-card h2 {
  color: #303133;
  font-size: 20px;
  margin: 0 0 4px 0;
}

.stock-code {
  color: #909399;
  font-size: 14px;
}

.price-display {
  text-align: right;
}

.current-price {
  font-size: 28px;
  font-weight: bold;
  display: block;
}

.current-price.text-success {
  color: #67c23a;
}

.current-price.text-danger {
  color: #f56c6c;
}

.price-change {
  font-size: 14px;
  margin-left: 8px;
}

.price-change.text-success {
  color: #67c23a;
}

.price-change.text-danger {
  color: #f56c6c;
}

.stock-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.stat-item {
  text-align: center;
}

.stat-label {
  display: block;
  color: #909399;
  font-size: 13px;
  margin-bottom: 4px;
}

.stat-value {
  display: block;
  color: #303133;
  font-size: 16px;
  font-weight: 500;
}

.chart-card .chart-container {
  height: 300px;
}

.trade-card .trade-panel {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.trade-section h4 {
  margin-bottom: 12px;
  font-size: 15px;
}

.buy-section h4 {
  color: #67c23a;
}

.sell-section h4 {
  color: #f56c6c;
}

.trade-info {
  margin-bottom: 12px;
  font-size: 14px;
  color: #606266;
}

.trade-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.trade-summary {
  font-size: 14px;
  color: #606266;
}

.trade-summary strong {
  color: #303133;
}

.right-section {
  display: flex;
  flex-direction: column;
}

.order-book-card .section-title {
  text-align: center;
  padding: 8px;
  font-size: 13px;
  color: #909399;
}

.order-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.order-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  border-radius: 4px;
  font-size: 13px;
}

.ask-item {
  background-color: #fef0f0;
}

.bid-item {
  background-color: #f0f9eb;
}

.order-label {
  color: #909399;
  width: 32px;
}

.order-price {
  font-weight: 500;
  flex: 1;
  text-align: center;
}

.order-shares {
  color: #606266;
  text-align: right;
}

.price-divider {
  text-align: center;
  padding: 16px;
  margin: 8px 0;
  background: linear-gradient(to right, #667eea20, #764ba220);
  border-radius: 8px;
}

.current-price-text {
  font-size: 22px;
  font-weight: bold;
}

.trades-card {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.trades-list {
  flex: 1;
  max-height: 300px;
  overflow-y: auto;
}

.trade-item {
  padding: 12px;
  border-bottom: 1px solid #ebeef5;
}

.trade-item:last-child {
  border-bottom: none;
}

.trade-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
  flex-wrap: wrap;
  gap: 4px;
}

.trade-username {
  font-size: 12px;
  color: #606266;
  margin-right: auto;
}

.trade-type {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.trade-type.buy {
  background-color: #f0f9eb;
  color: #67c23a;
}

.trade-type.sell {
  background-color: #fef0f0;
  color: #f56c6c;
}

.trade-time {
  color: #909399;
  font-size: 12px;
}

.trade-details {
  font-size: 13px;
  color: #606266;
}

.trade-amount {
  color: #303133;
  font-weight: 500;
}

.no-trades {
  text-align: center;
  padding: 40px;
  color: #909399;
  font-size: 14px;
}

.bottom-section .leaderboard-card {
  margin-bottom: 0;
}

.leaderboard-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
  max-height: none;
  overflow-y: visible;
}

.leaderboard-item {
  display: flex;
  align-items: center;
  padding: 16px;
  border-radius: 8px;
  border-bottom: none;
  gap: 12px;
  background-color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
}

.leaderboard-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.leaderboard-item.rank-1 {
  background: linear-gradient(135deg, #fff7e6 0%, #ffe7ba 100%);
  border: 1px solid #e6a23c;
}

.leaderboard-item.rank-2 {
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  border: 1px solid #909399;
}

.leaderboard-item.rank-3 {
  background: linear-gradient(135deg, #fdf6ec 0%, #f3e1c9 100%);
  border: 1px solid #d4a76a;
}

.leaderboard-rank {
  width: 40px;
  text-align: center;
  flex-shrink: 0;
}

.rank-medal {
  font-size: 24px;
}

.rank-number {
  font-size: 18px;
  font-weight: bold;
  color: #909399;
}

.leaderboard-info {
  flex: 1;
  min-width: 0;
}

.leaderboard-username {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 6px;
}

.leaderboard-detail {
  font-size: 12px;
  color: #909399;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-label {
  color: #909399;
}

.detail-value {
  color: #606266;
  font-weight: 500;
}

.leaderboard-net {
  text-align: right;
  min-width: 90px;
  flex-shrink: 0;
}

.net-label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.net-value {
  display: block;
  font-size: 16px;
  font-weight: bold;
  color: #409eff;
}

.no-leaderboard {
  grid-column: 1 / -1;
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

@media (max-width: 1200px) {
  .main-content {
    grid-template-columns: 1fr;
  }
  
  .right-section {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }
  
  .leaderboard-list {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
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
  
  .trade-card .trade-panel {
    grid-template-columns: 1fr;
  }
  
  .stock-stats {
    grid-template-columns: 1fr;
  }
  
  .right-section {
    grid-template-columns: 1fr;
  }
  
  .leaderboard-list {
    grid-template-columns: 1fr;
  }
}
</style>
