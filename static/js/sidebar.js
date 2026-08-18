/**
 * RetainIQ AI - Dynamic Sidebar Navigation Engine
 * Automatically renders contextual navigation links based on user role.
 */

const RetainIQSidebar = {
  // Navigation structure per role
  navConfig: {
    SUPER_ADMIN: [
      { section: "Core Administration" },
      { label: "Dashboard", icon: "fa-gauge", path: "admin/dashboard.html" },
      { label: "User Management", icon: "fa-users-gear", path: "admin/users.html" },
      { label: "Role Permissions", icon: "fa-shield-halved", path: "admin/roles.html" },
      { label: "Departments", icon: "fa-building-user", path: "admin/departments.html" },
      { section: "Enterprise Intelligence" },
      { label: "Customer 360", icon: "fa-address-card", path: "admin/customers.html" },
      { label: "Deployed Models", icon: "fa-brain", path: "admin/models.html" },
      { label: "System Reports", icon: "fa-file-invoice", path: "admin/reports.html" },
      { section: "System & Governance" },
      { label: "Audit Trail", icon: "fa-list-check", path: "admin/audit-logs.html" },
      { label: "System Settings", icon: "fa-sliders", path: "admin/settings.html" }
    ],
    RETENTION_MANAGER: [
      { section: "Command Deck" },
      { label: "Executive Dashboard", icon: "fa-chart-pie", path: "manager/dashboard.html" },
      { label: "Critical Risk Queue", icon: "fa-triangle-exclamation", path: "manager/risk-queue.html" },
      { label: "Case Assignments", icon: "fa-user-check", path: "manager/assignments.html" },
      { section: "Operations" },
      { label: "Retention Cases", icon: "fa-briefcase", path: "manager/cases.html" },
      { label: "Customer Directory", icon: "fa-users", path: "manager/customers.html" },
      { label: "Follow-up Pipeline", icon: "fa-calendar-check", path: "manager/followups.html" },
      { label: "Retention Offers", icon: "fa-gift", path: "manager/offers.html" },
      { section: "Intelligence & Team" },
      { label: "Agent Performance", icon: "fa-id-badge", path: "manager/agents.html" },
      { label: "Retention Analytics", icon: "fa-chart-line", path: "manager/analytics.html" },
      { label: "Operational Reports", icon: "fa-file-waveform", path: "manager/reports.html" }
    ],
    DATA_ANALYST: [
      { section: "Data Science Deck" },
      { label: "Analyst Dashboard", icon: "fa-chart-simple", path: "analyst/dashboard.html" },
      { label: "Datasets & Validation", icon: "fa-database", path: "analyst/datasets.html" },
      { label: "Model Training Wizard", icon: "fa-wand-magic-sparkles", path: "analyst/train-model.html" },
      { section: "Model Governance" },
      { label: "Performance & Confusion", icon: "fa-table-cells", path: "analyst/evaluation.html" },
      { label: "Feature Importance", icon: "fa-network-wired", path: "analyst/feature-analysis.html" },
      { label: "Model Registry", icon: "fa-clock-rotate-left", path: "analyst/model-history.html" },
      { section: "Scoring" },
      { label: "Bulk Churn Predictor", icon: "fa-bolt-lightning", path: "analyst/bulk-prediction.html" },
      { label: "Risk Segmentation", icon: "fa-layer-group", path: "analyst/segmentation.html" }
    ],
    RETENTION_AGENT: [
      { section: "My Workspace" },
      { label: "Agent Dashboard", icon: "fa-table-columns", path: "agent/dashboard.html" },
      { label: "My Assigned Cases", icon: "fa-briefcase", path: "agent/cases.html" },
      { label: "Customer 360", icon: "fa-address-book", path: "agent/customers.html" },
      { section: "Daily Tasks" },
      { label: "Today's Follow-ups", icon: "fa-calendar-day", path: "agent/followups.html" },
      { label: "Completed Retentions", icon: "fa-circle-check", path: "agent/completed.html" },
      { label: "Notifications & Alerts", icon: "fa-bell", path: "agent/notifications.html" }
    ],
    AUDITOR: [
      { section: "Governance Portal" },
      { label: "Auditor Dashboard", icon: "fa-shield-halved", path: "auditor/dashboard.html" },
      { label: "System Audit Trail", icon: "fa-list-check", path: "auditor/audit-logs.html" },
      { label: "Historical Predictions", icon: "fa-clock-rotate-left", path: "auditor/predictions.html" },
      { label: "Compliance Reports", icon: "fa-file-shield", path: "auditor/reports.html" }
    ]
  },

  init() {
    this.renderNav();
    this.highlightActiveLink();
    this.populateSidebarUser();
    this.restoreSidebarState();
  },

  getBasePath() {
    const path = window.location.pathname;
    if (path.includes("/admin/") || path.includes("/manager/") || path.includes("/analyst/") || 
        path.includes("/agent/") || path.includes("/auditor/") || path.includes("/shared/")) {
      return "../";
    }
    return "./";
  },

  renderNav() {
    const user = RetainIQApi.getCurrentUser() || { role: "SUPER_ADMIN" };
    const navContainer = document.getElementById("sidebar-nav-container");
    if (!navContainer) return;

    const roleKey = user.role || "SUPER_ADMIN";
    const links = this.navConfig[roleKey] || this.navConfig.SUPER_ADMIN;
    const base = this.getBasePath();

    let html = "";
    links.forEach((item) => {
      if (item.section) {
        html += `<div class="sidebar-section-title">${item.section}</div>`;
      } else {
        html += `
          <a href="${base}${item.path}" class="sidebar-nav-item" data-path="${item.path}">
            <div class="sidebar-nav-icon"><i class="fas ${item.icon}"></i></div>
            <span class="sidebar-nav-label">${item.label}</span>
          </a>
        `;
      }
    });

    navContainer.innerHTML = html;
  },

  highlightActiveLink() {
    const currentPath = window.location.pathname;
    const items = document.querySelectorAll(".sidebar-nav-item");
    items.forEach((link) => {
      const target = link.getAttribute("data-path");
      if (target && currentPath.includes(target.split("/")[1])) {
        link.classList.add("active");
      }
    });
  },

  populateSidebarUser() {
    const user = RetainIQApi.getCurrentUser();
    if (!user) return;

    const fullName = user.full_name || user.name || "System User";
    const initials = user.avatar || fullName.split(" ").map(n => n[0]).join("").toUpperCase() || "U";
    const roleText = this.formatRoleName(user.role);

    const nameEl = document.getElementById("sidebar-user-name");
    const roleEl = document.getElementById("sidebar-user-role");
    const avatarEl = document.getElementById("sidebar-user-avatar");

    if (nameEl) nameEl.innerText = fullName;
    if (roleEl) roleEl.innerText = roleText;
    if (avatarEl) avatarEl.innerText = initials;

    // Also update header user profile if present
    const headerName = document.getElementById("header-user-name");
    const headerRole = document.getElementById("header-user-role");
    const headerAvatar = document.getElementById("header-user-avatar");

    if (headerName) headerName.innerText = fullName;
    if (headerRole) headerRole.innerText = roleText;
    if (headerAvatar) headerAvatar.innerText = initials;
  },

  formatRoleName(role) {
    if (!role) return "User";
    return role.replace(/_/g, " ").toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase());
  },

  restoreSidebarState() {
    const isCollapsed = localStorage.getItem("retainiq_sidebar_collapsed") === "1";
    if (isCollapsed && window.innerWidth > 1024) {
      document.body.classList.add("sidebar-collapsed");
    }
  }
};

window.RetainIQSidebar = RetainIQSidebar;

document.addEventListener("DOMContentLoaded", () => {
  RetainIQSidebar.init();
});
