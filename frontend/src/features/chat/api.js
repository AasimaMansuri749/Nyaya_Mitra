// Chat feature API functions
import axiosInstance from '../../services/axios';

export const getConversations = async () => {
  const response = await axiosInstance.get('/chat/conversations');
  return response.data;
};

export const getConversationMessages = async (conversationId) => {
  const response = await axiosInstance.get(`/chat/conversations/${conversationId}/messages`);
  return response.data;
};

export const sendMessage = async ({ conversationId, message }) => {
  const response = await axiosInstance.post(`/chat/conversations/${conversationId}/messages`, { message });
  return response.data;
};

export const createConversation = async (title) => {
  const response = await axiosInstance.post('/chat/conversations', { title });
  return response.data;
};
