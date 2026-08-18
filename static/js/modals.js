/**
 * RetainIQ AI - Modal & Confirmation Dialog Controller
 */

const RetainIQModals = {
  activeModal: null,

  init() {
    document.addEventListener("click", (e) => {
      // Trigger modal open
      const trigger = e.target.closest("[data-modal-target]");
      if (trigger) {
        e.preventDefault();
        const targetId = trigger.getAttribute("data-modal-target");
        this.open(targetId);
      }

      // Trigger modal close button
      const closeBtn = e.target.closest("[data-modal-close]");
      if (closeBtn) {
        e.preventDefault();
        const modal = closeBtn.closest(".modal-backdrop");
        if (modal) {
          this.close(modal.id);
        }
      }

      // Close on backdrop click
      if (e.target.classList.contains("modal-backdrop")) {
        this.close(e.target.id);
      }
    });

    // Close on Escape
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && this.activeModal) {
        this.close(this.activeModal.id);
      }
    });
  },

  open(modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;

    modal.classList.add("active");
    this.activeModal = modal;
    document.body.style.overflow = "hidden";

    // Focus first input if present
    const firstInput = modal.querySelector("input, select, textarea");
    if (firstInput) {
      setTimeout(() => firstInput.focus(), 100);
    }
  },

  close(modalId) {
    const modal = modalId ? document.getElementById(modalId) : this.activeModal;
    if (!modal) return;

    modal.classList.remove("active");
    this.activeModal = null;
    document.body.style.overflow = "";
  },

  confirm(options = {}) {
    const {
      title = "Confirm Action",
      message = "Are you sure you want to proceed?",
      confirmText = "Confirm",
      cancelText = "Cancel",
      confirmClass = "btn-danger",
      onConfirm = () => {}
    } = options;

    let confirmModal = document.getElementById("retainiq-confirm-modal");
    if (!confirmModal) {
      confirmModal = document.createElement("div");
      confirmModal.id = "retainiq-confirm-modal";
      confirmModal.className = "modal-backdrop";
      confirmModal.innerHTML = `
        <div class="modal-dialog modal-sm">
          <div class="modal-header">
            <h3 class="modal-title" id="confirm-modal-title"></h3>
            <button class="modal-close" data-modal-close><i class="fas fa-times"></i></button>
          </div>
          <div class="modal-body">
            <p id="confirm-modal-msg" style="font-size:0.9rem; color:var(--text-secondary);"></p>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary btn-sm" data-modal-close id="confirm-cancel-btn"></button>
            <button class="btn btn-sm" id="confirm-action-btn"></button>
          </div>
        </div>
      `;
      document.body.appendChild(confirmModal);
    }

    document.getElementById("confirm-modal-title").innerText = title;
    document.getElementById("confirm-modal-msg").innerText = message;
    document.getElementById("confirm-cancel-btn").innerText = cancelText;

    const actionBtn = document.getElementById("confirm-action-btn");
    actionBtn.innerText = confirmText;
    actionBtn.className = `btn btn-sm ${confirmClass}`;

    const newActionBtn = actionBtn.cloneNode(true);
    actionBtn.parentNode.replaceChild(newActionBtn, actionBtn);

    newActionBtn.addEventListener("click", () => {
      this.close("retainiq-confirm-modal");
      onConfirm();
    });

    this.open("retainiq-confirm-modal");
  }
};

document.addEventListener("DOMContentLoaded", () => {
  RetainIQModals.init();
});

window.openModal = (id) => RetainIQModals.open(id);
window.closeModal = (id) => RetainIQModals.close(id);
window.confirmAction = (opts) => RetainIQModals.confirm(opts);
