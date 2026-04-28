import api from './index'

export function getTopics(stockCode = null, limit = 20, offset = 0) {
  const params = { limit, offset }
  if (stockCode) {
    params.stock_code = stockCode
  }
  return api.get('/community/topics', { params })
}

export function getTopic(topicId) {
  return api.get(`/community/topics/${topicId}`)
}

export function createTopic(data) {
  return api.post('/community/topics', data)
}

export function getComments(topicId, limit = 50, offset = 0) {
  const params = { limit, offset }
  return api.get(`/community/topics/${topicId}/comments`, { params })
}

export function createComment(topicId, data) {
  return api.post(`/community/topics/${topicId}/comments`, data)
}

export function getMyTitle() {
  return api.get('/community/my-title')
}

export function getUserTitle(userId) {
  return api.get(`/community/user-title/${userId}`)
}
