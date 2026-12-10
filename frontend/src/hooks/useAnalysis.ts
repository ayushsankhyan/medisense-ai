import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { fetchAnalysis, triggerAnalysis } from '../api/analysis';

export function useAnalysis(reportId: number, enabled: boolean) {
  return useQuery({
    queryKey: ['analysis', reportId],
    queryFn: () => fetchAnalysis(reportId),
    enabled,
    refetchInterval: (query) => ['PENDING', 'PROCESSING'].includes(query.state.data?.status ?? '') ? 2500 : false,
  });
}

export function useTriggerAnalysis(reportId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => triggerAnalysis(reportId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['analysis', reportId] });
      queryClient.invalidateQueries({ queryKey: ['report', reportId] });
      queryClient.invalidateQueries({ queryKey: ['reports'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });
}
