import api from './api';

export const leadService = {
  async getDatasetStatus() {
    const { data } = await api.get('/leads/dataset-status');
    return data;
  },
  async uploadDatasetCsv(file) {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post('/leads/upload-csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
  async listLeads(params = {}) {
    const { data } = await api.get('/leads', { params });
    return data;
  },
  async getLeadDetails(id) {
    const { data } = await api.get(`/leads/${id}`);
    return data;
  },
  async createLead(payload) {
    const { data } = await api.post('/leads', payload);
    return data;
  },
  async submitWebEnquiry(payload) {
    const { data } = await api.post('/leads/web-enquiry', payload);
    return data;
  },
  async updateLead(id, payload) {
    const { data } = await api.put(`/leads/${id}`, payload);
    return data;
  },
  async deleteLead(id) {
    await api.delete(`/leads/${id}`);
  },
  async addActivity(id, payload) {
    const { data } = await api.post(`/leads/${id}/activity`, payload);
    return data;
  },
  async predictLead(payload) {
    const { data } = await api.post('/predictions/predict', payload);
    return data;
  },
};
