import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export const getProcurements = () => api.get("/procurements");
export const getProcurement = (id) => api.get(`/procurements/${id}`);
export const uploadSpecification = (formData) => api.post("/procurements", formData);
export const classifyOkved = (id) => api.post(`/procurements/${id}/classify`);
export const findSuppliers = (id) => api.post(`/procurements/${id}/find-suppliers`);
export const getProcurementSuppliers = (id) => api.get(`/procurements/${id}/suppliers`);
export const updateStatus = (id, status) => api.put(`/procurements/${id}/status?status=${status}`);

export const submitSupplierResponse = (supplierId, data) => api.post(`/suppliers/${supplierId}/response`, data);
export const getSupplierResponse = (supplierId) => api.get(`/suppliers/${supplierId}/response`);

export const analyzeReport = (procId) => api.post(`/reports/analyze/${procId}`);
export const getReport = (procId) => api.get(`/reports/${procId}`);
export const downloadReport = (procId) => api.get(`/reports/${procId}/download`, { responseType: "blob" });
