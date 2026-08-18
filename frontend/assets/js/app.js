/**
 * RetainIQ AI - Global Application Controller
 */

const RetainIQApp = {
  init() {
    this.initGlobalSearch();
    this.initNotificationDropdown();
    this.initProfileDropdown();
    this.initKeyboardShortcuts();
    this.updateNotificationBadge();
  },

  // 1. Global Search Modal (Ctrl+K)
  initGlobalSearch() {
    const searchInputs = document.querySelectorAll(".header-search-input");
    searchInputs.forEach((input) => {
      input.addEventListener("focus", () => {
        this.openSearchModal();
      });
    });

    let searchModal = document.getElementById("global-search-modal");
    if (!searchModal) {
      searchModal = document.createElement("div");
      searchModal.id = "global-search-modal";
      searchModal.className = "modal-backdrop";
      searchModal.innerHTML = `
        <div class="modal-dialog" style="max-width: 580px;">
          <div class="modal-header" style="padding: 1rem 1.25rem;">
            <div style="display:flex; align-items:center; gap:0.75rem; width:100%;">
              <i class="fas fa-search" style="color:var(--text-muted);"></i>
              <input type="text" id="modal-global-search-input" placeholder="Search customers, cases, users, models..." style="width:100%; border:none; outline:none; font-size:1rem; background:transparent;">
            </div>
            <button class="modal-close" data-modal-close><i class="fas fa-times"></i></button>
          </div>
          <div class="modal-body" id="modal-search-results" style="max-height:360px; padding:0.75rem;">
            <div style="font-size:0.78rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; margin:0.5rem 0.5rem 0.25rem 0.5rem;">Suggested Quick Jumps</div>
            <div class="search-quick-links" style="display:flex; flex-direction:column; gap:0.25rem;">
              <a href="../manager/risk-queue.html" class="dropdown-item" style="border-radius:var(--radius-md);"><i class="fas fa-exclamation-triangle" style="color:var(--critical);"></i> Critical Risk Queue</a>
              <a href="../shared/prediction.html" class="dropdown-item" style="border-radius:var(--radius-md);"><i class="fas fa-bolt" style="color:var(--primary);"></i> Run Churn Prediction</a>
              <a href="../manager/assignments.html" class="dropdown-item" style="border-radius:var(--radius-md);"><i class="fas fa-user-check" style="color:var(--info);"></i> Case Assignments</a>
            </div>
          </div>
        </div>
      `;
      document.body.appendChild(searchModal);

      const modalInput = document.getElementById("modal-global-search-input");
      if (modalInput) {
        modalInput.addEventListener("input", (e) => {
          this.executeGlobalSearch(e.target.value);
        });
      }
    }
  },

  openSearchModal() {
    RetainIQModals.open("global-search-modal");
    const input = document.getElementById("modal-global-search-input");
    if (input) {
      input.value = "";
      input.focus();
    }
  },

  async executeGlobalSearch(query) {
    const resultsContainer = document.getElementById("modal-search-results");
    if (!resultsContainer) return;

    const q = query.toLowerCase().trim();
    if (!q) {
      resultsContainer.innerHTML = `
        <div style="font-size:0.78rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; margin:0.5rem 0.5rem 0.25rem 0.5rem;">Suggested Quick Jumps</div>
        <div class="search-quick-links" style="display:flex; flex-direction:column; gap:0.25rem;">
          <a href="../manager/risk-queue.html" class="dropdown-item" style="border-radius:var(--radius-md);"><i class="fas fa-exclamation-triangle" style="color:var(--critical);"></i> Critical Risk Queue</a>
          <a href="../shared/prediction.html" class="dropdown-item" style="border-radius:var(--radius-md);"><i class="fas fa-bolt" style="color:var(--primary);"></i> Run Churn Prediction</a>
          <a href="../manager/assignments.html" class="dropdown-item" style="border-radius:var(--radius-md);"><i class="fas fa-user-check" style="color:var(--info);"></i> Case Assignments</a>
        </div>
      `;
      return;
    }

    const customers = await RetainIQApi.getCustomers();
    const cases = await RetainIQApi.getCases();
    const users = await RetainIQApi.getUsers();

    const matchedCusts = customers.filter(c => c.name.toLowerCase().includes(q) || c.id.toLowerCase().includes(q)).slice(0, 3);
    const matchedCases = cases.filter(cs => cs.customerName.toLowerCase().includes(q) || cs.id.toLowerCase().includes(q)).slice(0, 3);
    const matchedUsers = users.filter(u => u.name.toLowerCase().includes(q) || u.email.toLowerCase().includes(q)).slice(0, 3);

    let html = "";
    if (matchedCusts.length > 0) {
      html += `<div style="font-size:0.75rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; margin:0.5rem 0.5rem 0.25rem 0.5rem;">Customers</div>`;
      matchedCusts.forEach(c => {
        html += `
          <a href="../shared/customer-profile.html?id=${c.id}" class="dropdown-item" style="border-radius:var(--radius-md); justify-content:space-between;">
            <div><strong>${c.name}</strong> <span style="color:var(--text-muted); font-size:0.8rem;">(${c.id})</span></div>
            <span class="badge badge-${c.riskLevel.toLowerCase()}">${c.riskLevel} (${c.churnProbability}%)</span>
          </a>
        `;
      });
    }

    if (matchedCases.length > 0) {
      html += `<div style="font-size:0.75rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; margin:0.75rem 0.5rem 0.25rem 0.5rem;">Retention Cases</div>`;
      matchedCases.forEach(cs => {
        html += `
          <a href="../manager/cases.html" class="dropdown-item" style="border-radius:var(--radius-md); justify-content:space-between;">
            <div><strong>${cs.id}</strong> — ${cs.customerName}</div>
            <span class="badge badge-neutral">${cs.status}</span>
          </a>
        `;
      });
    }

    if (matchedUsers.length > 0) {
      html += `<div style="font-size:0.75rem; font-weight:700; color:var(--text-muted); text-transform:uppercase; margin:0.75rem 0.5rem 0.25rem 0.5rem;">Staff & Users</div>`;
      matchedUsers.forEach(u => {
        html += `
          <a href="../admin/users.html" class="dropdown-item" style="border-radius:var(--radius-md); justify-content:space-between;">
            <div><strong>${u.name}</strong> <span style="color:var(--text-muted); font-size:0.8rem;">(${u.role})</span></div>
            <span class="badge badge-info">${u.department}</span>
          </a>
        `;
      });
    }

    if (!html) {
      html = `<div style="padding:1.5rem; text-align:center; color:var(--text-muted); font-size:0.88rem;">No results found for "${query}"</div>`;
    }

    resultsContainer.innerHTML = html;
  },

  // 2. Notification Dropdown & Bell
  initNotificationDropdown() {
    const bellBtn = document.getElementById("header-notification-btn");
    const notifMenu = document.getElementById("notification-dropdown-menu");

    if (bellBtn && notifMenu) {
      bellBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        notifMenu.classList.toggle("active");
        const profileMenu = document.getElementById("profile-dropdown-menu");
        if (profileMenu) profileMenu.classList.remove("active");
      });

      document.addEventListener("click", (e) => {
        if (!notifMenu.contains(e.target) && !bellBtn.contains(e.target)) {
          notifMenu.classList.remove("active");
        }
      });
    }
  },

  // 3. User Profile Dropdown
  initProfileDropdown() {
    const profileTrigger = document.getElementById("header-profile-trigger");
    const profileMenu = document.getElementById("profile-dropdown-menu");

    if (profileTrigger && profileMenu) {
      profileTrigger.addEventListener("click", (e) => {
        e.stopPropagation();
        profileMenu.classList.toggle("active");
        const notifMenu = document.getElementById("notification-dropdown-menu");
        if (notifMenu) notifMenu.classList.remove("active");
      });

      document.addEventListener("click", (e) => {
        if (!profileMenu.contains(e.target) && !profileTrigger.contains(e.target)) {
          profileMenu.classList.remove("active");
        }
      });
    }
  },

  // 4. Keyboard Shortcuts (Ctrl+K)
  initKeyboardShortcuts() {
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        this.openSearchModal();
      }
    });
  },

  // 5. Update Notification Badge
  updateNotificationBadge() {
    const notifs = JSON.parse(localStorage.getItem("retainiq_notifications")) || RetainIQData.notifications;
    const unread = notifs.filter(n => !n.read).length;
    const badge = document.getElementById("notification-unread-dot");
    if (badge) {
      badge.style.display = unread > 0 ? "block" : "none";
    }
  }
};

document.addEventListener("DOMContentLoaded", () => {
  RetainIQApp.init();
});
