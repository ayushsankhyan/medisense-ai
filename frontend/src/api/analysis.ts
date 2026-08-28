import { apiClient } from './client';
import type { AIAnalysisResponse } from '../types/api';

export async function fetchAnalysis(reportId: number): Promise<AIAnalysisResponse> {
  const response = await apiClient.get<AIAnalysisResponse>(`/api/reports/${reportId}/analysis`);
  return response.data;
}

export async function triggerAnalysis(reportId: number): Promise<AIAnalysisResponse> {
  const response = await apiClient.post<AIAnalysisResponse>(`/api/reports/${reportId}/analysis`);
  return response.data;
}
