import { apiClient } from './client';
import type { LoginResponse, RegisterResponse } from '../types/api';

export async function register(fullName: string, email: string, password: string): Promise<RegisterResponse> {
  const response = await apiClient.post<RegisterResponse>('/api/auth/register', {
    full_name: fullName, email, password,
  });
  return response.data;
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const body = new URLSearchParams();
  body.set('username', email);
  body.set('password', password);

  const response = await apiClient.post<LoginResponse>('/api/auth/login', body, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  });

  return response.data;
}
