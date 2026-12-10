import { apiClient } from './client';
import type { ChatMessage, ChatResponse } from '../types/api';

export async function fetchChat(reportId: number): Promise<ChatMessage[]> {
  const response = await apiClient.get<ChatMessage[]>(`/api/reports/${reportId}/chat`);
  return response.data;
}

export async function askAboutReport(reportId: number, question: string): Promise<ChatResponse> {
  const response = await apiClient.post<ChatResponse>(`/api/reports/${reportId}/chat`, { question });
  return response.data;
}
