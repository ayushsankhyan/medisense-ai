import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { askAboutReport, fetchChat } from '../api/chat';

export function useChat(reportId: number, enabled: boolean) {
  return useQuery({
    queryKey: ['chat', reportId],
    queryFn: () => fetchChat(reportId),
    enabled,
  });
}

export function useAskAboutReport(reportId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (question: string) => askAboutReport(reportId, question),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['chat', reportId] }),
  });
}
