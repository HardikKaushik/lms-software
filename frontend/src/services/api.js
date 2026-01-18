/**
 * API Service - Centralized API calls
 */
import apiClient from '../config/api';

// Auth APIs
export const authAPI = {
  login: (username, password) =>
    apiClient.post('/auth/token/', { username, password }),
  refreshToken: (refresh) =>
    apiClient.post('/auth/token/refresh/', { refresh }),
};

// User APIs
export const userAPI = {
  getMe: () => apiClient.get('/users/me/'),
  getUsers: (params) => apiClient.get('/users/', { params }),
  getUser: (id) => apiClient.get(`/users/${id}/`),
  updateUser: (id, data) => apiClient.patch(`/users/${id}/`, data),
};

// Lead APIs
export const leadAPI = {
  getLeads: (params) => apiClient.get('/leads/', { params }),
  getLead: (id) => apiClient.get(`/leads/${id}/`),
  createLead: (data) => apiClient.post('/leads/', data),
  updateLead: (id, data) => apiClient.patch(`/leads/${id}/`, data),
  deleteLead: (id) => apiClient.post(`/leads/${id}/soft_delete/`),
  updateStatus: (id, status) => apiClient.post(`/leads/${id}/update_status/`, { status }),
  getActivities: (id) => apiClient.get(`/leads/${id}/activities/`),
  getNotes: (id) => apiClient.get('/leads/notes/', { params: { lead_id: id } }),
  createNote: (id, data) => apiClient.post('/leads/notes/', { lead: id, ...data }),
  getStatusCounts: () => apiClient.get('/leads/status_counts/'),
};

// Conversation APIs
export const conversationAPI = {
  getConversations: (params) => apiClient.get('/conversations/', { params }),
  getConversation: (id) => apiClient.get(`/conversations/${id}/`),
  assignConversation: (id, agentId) =>
    apiClient.post(`/conversations/${id}/assign/`, { agent_id: agentId }),
  linkLead: (id, leadId) =>
    apiClient.post(`/conversations/${id}/link_lead/`, { lead_id: leadId }),
  markRead: (id) => apiClient.post(`/conversations/${id}/mark_read/`),
  archive: (id) => apiClient.post(`/conversations/${id}/archive/`),
};

// Message APIs
export const messageAPI = {
  getMessages: (conversationId) =>
    apiClient.get('/conversations/messages/', { params: { conversation_id: conversationId } }),
  sendMessage: (conversationId, message) =>
    apiClient.post('/conversations/messages/', {
      conversation: conversationId,
      text: message,
      is_from_customer: false,
    }),
};

// Social Integration APIs
export const socialAPI = {
  getIntegrations: () => apiClient.get('/social/integrations/'),
  getIntegration: (id) => apiClient.get(`/social/integrations/${id}/`),
  createIntegration: (data) => apiClient.post('/social/integrations/', data),
  testConnection: (id) => apiClient.post(`/social/integrations/${id}/test_connection/`),
  sendMessage: (id, recipientId, message) =>
    apiClient.post(`/social/integrations/${id}/send_message/`, {
      recipient_id: recipientId,
      message,
    }),
};

// Analytics APIs
export const analyticsAPI = {
  getDashboardStats: () => apiClient.get('/analytics/dashboard/'),
  getAgentPerformance: () => apiClient.get('/analytics/agent-performance/'),
};

// Notification APIs
export const notificationAPI = {
  getNotifications: () => apiClient.get('/notifications/'),
  markRead: (id) => apiClient.post(`/notifications/${id}/mark_read/`),
  markAllRead: () => apiClient.post('/notifications/mark_all_read/'),
};

