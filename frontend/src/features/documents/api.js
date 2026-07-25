// Documents feature API functions
import axiosInstance from '../../services/axios';

export const getDocuments = async () => {
  const response = await axiosInstance.get('/documents');
  return response.data;
};

export const uploadDocument = async (formData) => {
  const response = await axiosInstance.post('/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const deleteDocument = async (documentId) => {
  const response = await axiosInstance.delete(`/documents/${documentId}`);
  return response.data;
};
