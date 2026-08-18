/**
 * RetainIQ AI - Central API Client Service
 * Integrated with Python Flask REST Backend and MySQL Database.
 */

const RetainIQApi = {
  baseUrl: "/api",

  // Generic Request Helper with Session Authentication (credentials: "include")
  async request(endpoint, options = {}) {
    const url = `${this.baseUrl}${endpoint}`;
    const defaultHeaders = {
      "Accept": "application/json"
    };

    // If body is not FormData, add JSON Content-Type
    if (!(options.body instanceof FormData)) {
      defaultHeaders["Content-Type"] = "application/json";
      if (options.body && typeof options.body === "object") {
        options.body = JSON.stringify(options.body);
      }
    }

    const config = {
      credentials: "include",
      headers: {
        ...defaultHeaders,
        ...(options.headers || {})
      },
      ...options
    };

    try {
      const response = await fetch(url, config);
      const data = await response.json();

      if (!response.ok) {
        if (response.status === 401 && !endpoint.includes("/auth/login") && !endpoint.includes("/auth/me")) {
          // Redirect to login if unauthorized
          const isNested = window.location.pathname.includes("/admin/") ||
                           window.location.pathname.includes("/manager/") ||
                           window.location.pathname.includes("/analyst/") ||
                           window.location.pathname.includes("/agent/") ||
                           window.location.pathname.includes("/auditor/") ||
                           window.location.pathname.includes("/shared/");
          window.location.href = isNested ? "../login.html" : "login.html";
        }
        return {
          success: false,
          status: response.status,
          message: data.message || "Request failed",
          errors: data.errors || {}
        };
      }

      return data;
    } catch (err) {
      console.error(`API Error [${endpoint}]:`, err);
      return {
        success: false,
        message: err.message || "Network error. Please ensure the backend is running."
      };
    }
  },

  // Auth Endpoints
  async login(email, password) {
    const res = await this.request("/auth/login", {
      method: "POST",
      body: { email, password }
    });
    if (res.success && res.user) {
      localStorage.setItem("retainiq_auth_user", JSON.stringify(res.user));
    }
    return res;
  },

  async logout() {
    const res = await this.request("/auth/logout", { method: "POST" });
    localStorage.removeItem("retainiq_auth_user");
    return res;
  },

  async getCurrentUser() {
    const res = await this.request("/auth/me", { method: "GET" });
    if (res.success && res.user) {
      localStorage.setItem("retainiq_auth_user", JSON.stringify(res.user));
      return res.user;
    }
    const cached = localStorage.getItem("retainiq_auth_user");
    return cached ? JSON.parse(cached) : null;
  },

  // Customer Endpoints
  async getCustomers(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await this.request(`/customers${query ? "?" + query : ""}`, { method: "GET" });
    return res.data || [];
  },

  async getCustomerById(id) {
    const res = await this.request(`/customers/${id}`, { method: "GET" });
    return res.data || null;
  },

  async createCustomer(customerData) {
    return await this.request("/customers", {
      method: "POST",
      body: customerData
    });
  },

  async updateCustomer(id, customerData) {
    return await this.request(`/customers/${id}`, {
      method: "PUT",
      body: customerData
    });
  },

  // Prediction Endpoints
  async predictCustomer(customerIdOrData) {
    if (typeof customerIdOrData === "string" || typeof customerIdOrData === "number") {
      const res = await this.request(`/predictions/customer/${customerIdOrData}`, {
        method: "POST"
      });
      return res.data || res;
    } else {
      const res = await this.request("/predictions", {
        method: "POST",
        body: customerIdOrData
      });
      return res.data || res;
    }
  },

  async getRiskQueue(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await this.request(`/risk-queue${query ? "?" + query : ""}`, { method: "GET" });
    return res.data || [];
  },

  // Cases Endpoints
  async getCases(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await this.request(`/cases${query ? "?" + query : ""}`, { method: "GET" });
    return res.data || [];
  },

  async getCaseById(caseId) {
    const res = await this.request(`/cases/${caseId}`, { method: "GET" });
    return res.data || null;
  },

  async createCase(caseData) {
    return await this.request("/cases", {
      method: "POST",
      body: caseData
    });
  },

  async assignCase(caseId, agentId, reason = "Manual Assignment") {
    return await this.request(`/cases/${caseId}/assign`, {
      method: "POST",
      body: { agent_id: agentId, reason }
    });
  },

  async autoAssignCase(caseId) {
    return await this.request(`/cases/${caseId}/auto-assign`, {
      method: "POST"
    });
  },

  async getMyCases(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await this.request(`/agent/my-cases${query ? "?" + query : ""}`, { method: "GET" });
    return res.data || [];
  },

  async addInteraction(caseId, data) {
    return await this.request(`/cases/${caseId}/interactions`, {
      method: "POST",
      body: data
    });
  },

  async addFollowup(caseId, data) {
    return await this.request(`/cases/${caseId}/followups`, {
      method: "POST",
      body: data
    });
  },

  async closeCase(caseId, resolution, resolutionNotes = "") {
    return await this.request(`/cases/${caseId}/close`, {
      method: "PATCH",
      body: { resolution, resolution_notes: resolutionNotes }
    });
  },

  // Follow-ups Endpoints
  async getFollowups(type = "today") {
    const res = await this.request(`/followups/${type}`, { method: "GET" });
    return res.data || [];
  },

  async completeFollowup(followupId, notes = "") {
    return await this.request(`/followups/${followupId}/complete`, {
      method: "PATCH",
      body: { notes }
    });
  },

  // Users Endpoints
  async getUsers(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await this.request(`/users${query ? "?" + query : ""}`, { method: "GET" });
    return res.data || [];
  },

  async createUser(userData) {
    return await this.request("/users", {
      method: "POST",
      body: userData
    });
  },

  async updateUserStatus(userId, status) {
    return await this.request(`/users/${userId}/status`, {
      method: "PATCH",
      body: { status }
    });
  },

  async updateUserRole(userId, role, priorityTier = null) {
    return await this.request(`/users/${userId}/role`, {
      method: "PATCH",
      body: { role, priority_tier: priorityTier }
    });
  },

  // ML & Dataset Endpoints
  async uploadDataset(file) {
    const formData = new FormData();
    formData.append("file", file);
    return await this.request("/datasets/upload", {
      method: "POST",
      body: formData
    });
  },

  async getDatasets() {
    const res = await this.request("/datasets", { method: "GET" });
    return res.data || [];
  },

  async validateDataset(datasetId) {
    return await this.request(`/datasets/${datasetId}/validate`, {
      method: "POST"
    });
  },

  async predictDataset(datasetId) {
    return await this.request(`/datasets/${datasetId}/predict`, {
      method: "POST"
    });
  },

  async trainModel(datasetId = null) {
    return await this.request("/ml/train", {
      method: "POST",
      body: { dataset_id: datasetId }
    });
  },

  async getModels() {
    const res = await this.request("/ml/models", { method: "GET" });
    return res.data || [];
  },

  async activateModel(modelId) {
    return await this.request(`/ml/models/${modelId}/activate`, {
      method: "PATCH"
    });
  },

  async getModelFeatures() {
    const res = await this.request("/ml/features", { method: "GET" });
    return res.data || [];
  },

  // Dashboards & Analytics
  async getDashboard(role = "admin") {
    const roleSlug = role.toLowerCase().replace("super_", "").replace("retention_", "").replace("data_", "");
    const res = await this.request(`/dashboard/${roleSlug}`, { method: "GET" });
    return res.data || {};
  },

  async getAnalytics(type = "all") {
    const res = await this.request(`/analytics/${type}`, { method: "GET" });
    return res.data || {};
  },

  // Notifications
  async getNotifications() {
    const res = await this.request("/notifications", { method: "GET" });
    return res.data || [];
  },

  async markNotificationRead(notifId) {
    return await this.request(`/notifications/${notifId}/read`, {
      method: "PATCH"
    });
  },

  async markAllNotificationsRead() {
    return await this.request("/notifications/read-all", {
      method: "PATCH"
    });
  },

  // Audit Logs & Settings
  async getAuditLogs(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await this.request(`/audit-logs${query ? "?" + query : ""}`, { method: "GET" });
    return res.data || [];
  },

  async getSettings() {
    const res = await this.request("/settings", { method: "GET" });
    return res.data || {};
  },

  async updateSettings(settingsData) {
    return await this.request("/settings", {
      method: "PUT",
      body: settingsData
    });
  }
};

window.RetainIQApi = RetainIQApi;
