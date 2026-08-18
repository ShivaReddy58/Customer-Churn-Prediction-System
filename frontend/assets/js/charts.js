/**
 * RetainIQ AI - Chart.js Visualizations & Theme Configuration
 */

const RetainIQCharts = {
  colors: {
    primary: "#4f46e5",
    primaryLight: "rgba(79, 70, 229, 0.15)",
    secondary: "#6366f1",
    accent: "#0ea5e9",
    critical: "#dc2626",
    high: "#ea580c",
    medium: "#f59e0b",
    low: "#16a34a",
    border: "#e2e8f0",
    textPrimary: "#0f172a",
    textSecondary: "#64748b"
  },

  defaultFont: {
    family: "'Inter', sans-serif",
    size: 12
  },

  // 1. Risk Distribution Doughnut Chart
  createRiskDoughnut(canvasId, data = [24, 45, 68, 120]) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx, {
      type: "doughnut",
      data: {
        labels: ["Critical Risk", "High Risk", "Medium Risk", "Low Risk"],
        datasets: [{
          data,
          backgroundColor: [this.colors.critical, this.colors.high, this.colors.medium, this.colors.low],
          borderWidth: 2,
          borderColor: "#ffffff"
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "70%",
        plugins: {
          legend: {
            position: "bottom",
            labels: { font: this.defaultFont, boxWidth: 12, padding: 16 }
          },
          tooltip: {
            callbacks: {
              label: (context) => ` ${context.label}: ${context.raw} customers`
            }
          }
        }
      }
    });
  },

  // 2. Retention Performance Multi-Line Chart
  createRetentionLineChart(canvasId) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx, {
      type: "line",
      data: {
        labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"],
        datasets: [
          {
            label: "Customers Retained",
            data: [142, 155, 178, 164, 192, 210, 225, 238],
            borderColor: this.colors.low,
            backgroundColor: "rgba(22, 163, 74, 0.08)",
            fill: true,
            tension: 0.35,
            borderWidth: 2.5,
            pointRadius: 4
          },
          {
            label: "Customers Churned",
            data: [48, 52, 45, 40, 38, 35, 30, 26],
            borderColor: this.colors.critical,
            backgroundColor: "rgba(220, 38, 38, 0.05)",
            fill: true,
            tension: 0.35,
            borderWidth: 2.5,
            pointRadius: 4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            grid: { color: "#f1f5f9" },
            ticks: { font: this.defaultFont, color: this.colors.textSecondary }
          },
          x: {
            grid: { display: false },
            ticks: { font: this.defaultFont, color: this.colors.textSecondary }
          }
        },
        plugins: {
          legend: { position: "top", labels: { font: this.defaultFont, boxWidth: 12 } }
        }
      }
    });
  },

  // 3. Case Status Bar Chart
  createCaseStatusBarChart(canvasId) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx, {
      type: "bar",
      data: {
        labels: ["New", "Assigned", "Contacted", "Follow-up", "Offered", "Retained", "Churned"],
        datasets: [{
          label: "Active Cases",
          data: [18, 24, 32, 21, 15, 64, 11],
          backgroundColor: [
            "#94a3b8",
            "#0284c7",
            "#6366f1",
            "#f59e0b",
            "#8b5cf6",
            "#16a34a",
            "#dc2626"
          ],
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: "#f1f5f9" },
            ticks: { font: this.defaultFont }
          },
          x: {
            grid: { display: false },
            ticks: { font: this.defaultFont }
          }
        },
        plugins: {
          legend: { display: false }
        }
      }
    });
  },

  // 4. Feature Importance Horizontal Bar Chart
  createFeatureImportanceChart(canvasId) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx, {
      type: "bar",
      data: {
        labels: [
          "Contract Type (Month-to-Month)",
          "Customer Tenure (Months)",
          "Monthly Charges ($)",
          "Total Charges ($)",
          "Tech Support (No)",
          "Online Security (No)",
          "Payment (Electronic Check)",
          "Internet Service (Fiber Optic)"
        ],
        datasets: [{
          label: "Relative Feature Weight (%)",
          data: [28.4, 21.8, 16.5, 11.2, 8.7, 5.9, 4.3, 3.2],
          backgroundColor: this.colors.primary,
          borderRadius: 6
        }]
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: {
            beginAtZero: true,
            max: 35,
            grid: { color: "#f1f5f9" },
            ticks: { font: this.defaultFont, callback: (v) => `${v}%` }
          },
          y: {
            grid: { display: false },
            ticks: { font: this.defaultFont }
          }
        },
        plugins: {
          legend: { display: false }
        }
      }
    });
  },

  // 5. Model Evaluation Comparison Bar Chart
  createModelComparisonChart(canvasId) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx, {
      type: "bar",
      data: {
        labels: ["Logistic Regression", "Random Forest", "Gradient Boosting", "Voting Ensemble"],
        datasets: [
          {
            label: "Accuracy (%)",
            data: [81.3, 89.2, 90.5, 92.8],
            backgroundColor: "#818cf8",
            borderRadius: 4
          },
          {
            label: "ROC-AUC (%)",
            data: [84.2, 91.5, 92.8, 94.6],
            backgroundColor: "#4f46e5",
            borderRadius: 4
          },
          {
            label: "Recall (%)",
            data: [72.1, 88.4, 87.6, 89.7],
            backgroundColor: "#10b981",
            borderRadius: 4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            min: 60,
            max: 100,
            grid: { color: "#f1f5f9" },
            ticks: { font: this.defaultFont }
          },
          x: {
            grid: { display: false },
            ticks: { font: this.defaultFont }
          }
        },
        plugins: {
          legend: { position: "top", labels: { font: this.defaultFont, boxWidth: 12 } }
        }
      }
    });
  }
};

window.RetainIQCharts = RetainIQCharts;
