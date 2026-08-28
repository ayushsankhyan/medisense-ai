import { useQuery } from '@tanstack/react-query';
import { fetchReports } from '../api/reports';

export function useReports(page: number, pageSize: number) {
  return useQuery({
    queryKey: ['reports', page, pageSize],
    queryFn: () => fetchReports(page, pageSize),
    placeholderData: (previousData) => previousData,
  });
}
