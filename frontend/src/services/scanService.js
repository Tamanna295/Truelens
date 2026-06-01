import api from "./api";

const scanService = {
  async analyzeImage(file) {
    const body = new FormData();
    body.append("file", file);
    const response = await api.post("/images/analyze", body);
    return response.data;
  },

  async analyzeNews(text) {
    const response = await api.post("/news/analyze", { text });
    return response.data;
  },

  async downloadReport(scanId) {
    const response = await api.get(`/reports/${scanId}`, {
      responseType: "blob",
    });
    return response.data;
  },

  async getAnalyticsSummary() {
    const response = await api.get("/analytics/summary");
    return response.data;
  },

  async getHistory(limit = 25) {
    const response = await api.get("/history", { params: { limit } });
    return response.data;
  },
};

export default scanService;
