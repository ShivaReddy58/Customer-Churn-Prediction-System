/**
 * RetainIQ AI - Authentication & Role Routing Module
 * Connected to Flask Session REST Endpoints.
 */

const RetainIQAuth = {
  // Demo Users Map
  demoAccounts: {
    admin: { email: "admin@retainiq.demo", role: "SUPER_ADMIN", path: "admin/dashboard.html" },
    manager: { email: "manager@retainiq.demo", role: "RETENTION_MANAGER", path: "manager/dashboard.html" },
    analyst: { email: "analyst@retainiq.demo", role: "DATA_ANALYST", path: "analyst/dashboard.html" },
    agent: { email: "agent@retainiq.demo", role: "RETENTION_AGENT", path: "agent/dashboard.html" },
    auditor: { email: "auditor@retainiq.demo", role: "AUDITOR", path: "auditor/dashboard.html" }
  },

  // Calculate relative root path (whether currently in root, admin/, manager/, etc.)
  getBasePath() {
    const path = window.location.pathname;
    if (path.includes("/admin/") || path.includes("/manager/") || path.includes("/analyst/") || 
        path.includes("/agent/") || path.includes("/auditor/") || path.includes("/shared/")) {
      return "../";
    }
    return "./";
  },

  // Login with credentials via real API
  async handleLogin(email, password) {
    try {
      const res = await RetainIQApi.login(email, password);
      if (res.success && res.user) {
        this.routeToRoleDashboard(res.user.role);
      } else {
        if (window.showToast) {
          window.showToast("error", "Authentication Failed", res.message || "Invalid email or password.");
        } else {
          alert(res.message || "Invalid email or password.");
        }
      }
    } catch (err) {
      if (window.showToast) {
        window.showToast("error", "Server Error", err.message || "Login request failed");
      } else {
        alert(err.message || "Login request failed");
      }
    }
  },

  // Quick 1-Click Demo Login
  demoLogin(roleKey) {
    const account = this.demoAccounts[roleKey];
    if (account) {
      this.handleLogin(account.email, "Demo@123");
    }
  },

  // Route user according to role
  routeToRoleDashboard(role) {
    const base = this.getBasePath();
    switch (role) {
      case "SUPER_ADMIN":
        window.location.href = `${base}admin/dashboard.html`;
        break;
      case "RETENTION_MANAGER":
        window.location.href = `${base}manager/dashboard.html`;
        break;
      case "DATA_ANALYST":
        window.location.href = `${base}analyst/dashboard.html`;
        break;
      case "RETENTION_AGENT":
        window.location.href = `${base}agent/dashboard.html`;
        break;
      case "AUDITOR":
        window.location.href = `${base}auditor/dashboard.html`;
        break;
      default:
        window.location.href = `${base}login.html`;
        break;
    }
  },

  // Handle Logout
  async handleLogout() {
    await RetainIQApi.logout();
    const base = this.getBasePath();
    window.location.href = `${base}login.html`;
  },

  // Verify Session Guard
  async requireAuth() {
    const user = await RetainIQApi.getCurrentUser();
    if (!user) {
      const base = this.getBasePath();
      window.location.href = `${base}login.html`;
      return null;
    }
    
    // Update header UI if present
    const nameEl = document.getElementById("header-user-name");
    const roleEl = document.getElementById("header-user-role");
    const avatarEl = document.getElementById("header-user-avatar");
    
    if (nameEl && user.full_name) nameEl.textContent = user.full_name;
    if (roleEl && user.role) roleEl.textContent = user.role.replace(/_/g, " ");
    if (avatarEl && user.full_name) {
      const initials = user.full_name.split(" ").map(n => n[0]).join("").toUpperCase();
      avatarEl.textContent = initials || "U";
    }
    
    return user;
  }
};

window.RetainIQAuth = RetainIQAuth;

// Auto-check auth on protected dashboard pages
document.addEventListener("DOMContentLoaded", () => {
  const isLoginPage = window.location.pathname.endsWith("login.html") || 
                      window.location.pathname.endsWith("index.html") || 
                      window.location.pathname === "/";
  if (!isLoginPage) {
    RetainIQAuth.requireAuth();
  }
});
