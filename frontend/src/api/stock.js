import api from './index'

export function getStockInfo() {
  return api.get('/stock/info')
}

export function getPriceHistory() {
  return api.get('/stock/history')
}

export function getOrderBook() {
  return api.get('/stock/order-book')
}

export function buyStock(shares) {
  return api.post('/stock/buy', { shares })
}

export function sellStock(shares) {
  return api.post('/stock/sell', { shares })
}

export function getHoldings() {
  return api.get('/stock/holdings')
}

export function getTrades(limit = 20) {
  return api.get(`/stock/trades?limit=${limit}`)
}

export function getLeaderboard(limit = 5) {
  return api.get(`/stock/leaderboard?limit=${limit}`)
}
