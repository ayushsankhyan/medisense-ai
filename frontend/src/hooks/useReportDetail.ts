import { useQuery } from '@tanstack/react-query';
import { fetchReportDetail } from '../api/reports';

export function useReportDetail(reportId: number) {
  return useQuery({
    queryKey: ['report', reportId],
    queryFn: () => fetchReportDetail(reportId),
  });
}
