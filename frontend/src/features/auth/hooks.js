// Authentication feature custom hooks
import { useMutation, useQuery } from '@tanstack/react-query';
import { login, signup, forgotPassword, getMe } from './api';

export const useLogin = () => {
  return useMutation({
    mutationFn: login,
  });
};

export const useSignup = () => {
  return useMutation({
    mutationFn: signup,
  });
};

export const useForgotPassword = () => {
  return useMutation({
    mutationFn: forgotPassword,
  });
};

export const useCurrentUser = (options = {}) => {
  return useQuery({
    queryKey: ['currentUser'],
    queryFn: getMe,
    ...options,
  });
};
