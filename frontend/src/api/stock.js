import api from './index'

export function getStockList() {
  return api.get('/stock/list')
}

export function getStockInfo(stockCode) {
  const params = stockCode ? { stock_code: stockCode } : {}
  return api.get('/stock/info', { params })
}

export function getPriceHistory(stockCode) {
  const params = stockCode ? { stock_code: stockCode } : {}
  return api.get('/stock/history', { params })
}

export function getOrderBook(stockCode) {
  const params = stockCode ? { stock_code: stockCode } : {}
  return api.get('/stock/order-book', { params })
}

export function buyStock(shares, stockCode) {
  return api.post('/stock/buy', { shares, stock_code: stockCode })
}

export function sellStock(shares, stockCode) {
  return api.post('/stock/sell', { shares, stock_code: stockCode })
}

export function getHoldings(stockCode) {
  const params = stockCode ? { stock_code: stockCode } : {}
  return api.get('/stock/holdings', { params })
}

export function getAllHoldings() {
  return api.get('/stock/all-holdings')
}

export function getTrades(limit = 20) {
  return api.get(`/stock/trades?limit=${limit}`)
}

export function getLeaderboard(limit = 5) {
  return api.get(`/stock/leaderboard?limit=${limit}`)
}

export function getUserHoldingsByUsername(username) {
  return api.get(`/stock/user-holdings/${username}`)
}

export function generateFollowTradePlan(targetUsername) {
  return api.post('/stock/follow-trade-plan', { target_username: targetUsername })
}

export function executeFollowTrade(targetUsername) {
  return api.post('/stock/execute-follow-trade', { target_username: targetUsername })
}
