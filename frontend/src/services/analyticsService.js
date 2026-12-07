import api from './api';

export const analyticsService = {
  async getOverview() {
    const { data } = await api.get('/analytics/overview');
    return data;
  },
  async getModelEvaluation() {
    const { data } = await api.get('/analytics/model-evaluation');
    return data;
  },
  async listModels() {
    const { data } = await api.get('/models');
    return data;
  },
  async retrainModels() {
    const { data } = await api.post('/models/retrain');
    return data;
  },
  async listReports() {
    const { data } = await api.get('/reports');
    return data;
  },
  async downloadScoredLeadsCsv(category = '') {
    const response = await api.get('/reports/export/scored-leads', {
      params: category ? { category } : {},
      responseType: 'blob',
    });
    return response.data;
  },
  async downloadAnalyticsReport() {
    const response = await api.get('/reports/export/analytics-summary', {
      responseType: 'blob',
    });
    return response.data;
  },
  async downloadModelMetrics() {
    const response = await api.get('/reports/export/model-metrics', {
      responseType: 'blob',
    });
    return response.data;
  },
};
