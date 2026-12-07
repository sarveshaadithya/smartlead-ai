import { useCallback, useEffect, useState } from 'react';
import { leadService } from '../services/leadService';

export function useLeads(initialParams = {}) {
  const [params, setParams] = useState({ page: 1, page_size: 15, sort_by: 'lead_score', sort_dir: 'desc', ...initialParams });
  const [data, setData] = useState({ items: [], total: 0, page: 1, page_size: 15, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchLeads = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const cleaned = Object.fromEntries(
        Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined)
      );
      const res = await leadService.listLeads(cleaned);
      setData(res);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load leads.');
    } finally {
      setLoading(false);
    }
  }, [params]);

  useEffect(() => {
    fetchLeads();
  }, [fetchLeads]);

  return { data, params, setParams, loading, error, reload: fetchLeads };
}
