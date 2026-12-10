import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { fetchOcrResult, triggerOcr } from '../api/ocr';

export function useOcrResult(reportId: number, enabled: boolean) {
  return useQuery({
    queryKey: ['ocr', reportId],
    queryFn: () => fetchOcrResult(reportId),
    enabled,
    refetchInterval: (query) => ['PENDING', 'PROCESSING'].includes(query.state.data?.status ?? '') ? 2500 : false,
  });
}

export function useTriggerOcr(reportId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => triggerOcr(reportId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ocr', reportId] });
      queryClient.invalidateQueries({ queryKey: ['report', reportId] });
      queryClient.invalidateQueries({ queryKey: ['reports'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });
}
