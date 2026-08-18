/**
 * RetainIQ AI - Toast Notification & Alert Service
 */

const RetainIQNotifications = {
  container: null,

  init() {
    if (!this.container) {
      this.container = document.createElement("div");
      this.container.className = "toast-container";
      document.body.appendChild(this.container);
    }
  },

  show(type = "info", title = "Notification", message = "") {
    this.init();

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;

    let iconClass = "fa-info-circle";
    if (type === "success") iconClass = "fa-check-circle";
    if (type === "error" || type === "critical") iconClass = "fa-exclamation-circle";
    if (type === "warning") iconClass = "fa-exclamation-triangle";

    toast.innerHTML = `
      <div class="toast-icon">
        <i class="fas ${iconClass}"></i>
      </div>
      <div class="toast-content">
        <div class="toast-title">${title}</div>
        <div class="toast-message">${message}</div>
      </div>
      <button class="toast-close" aria-label="Close Notification">
        <i class="fas fa-times"></i>
      </button>
    `;

    const closeBtn = toast.querySelector(".toast-close");
    closeBtn.addEventListener("click", () => {
      this.dismiss(toast);
    });

    this.container.appendChild(toast);

    // Trigger transition
    setTimeout(() => {
      toast.classList.add("show");
    }, 10);

    // Auto dismiss after 4 seconds
    setTimeout(() => {
      this.dismiss(toast);
    }, 4500);
  },

  dismiss(toast) {
    toast.classList.remove("show");
    setTimeout(() => {
      if (toast.parentElement) {
        toast.parentElement.removeChild(toast);
      }
    }, 300);
  },

  success(title, message) { this.show("success", title, message); },
  error(title, message) { this.show("error", title, message); },
  warning(title, message) { this.show("warning", title, message); },
  info(title, message) { this.show("info", title, message); }
};

// Global shorthand
window.showToast = (type, title, msg) => RetainIQNotifications.show(type, title, msg);
