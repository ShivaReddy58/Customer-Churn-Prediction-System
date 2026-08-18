/**
 * RetainIQ AI - Form Validation & Password Strength Engine
 */

const RetainIQValidation = {
  // Validate Email
  isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(String(email).toLowerCase());
  },

  // Calculate Password Strength (0 to 100)
  calculatePasswordStrength(password) {
    if (!password) return { score: 0, text: "Too weak", color: "#e2e8f0", percent: 0 };

    let score = 0;
    if (password.length >= 8) score += 25;
    if (password.length >= 12) score += 15;
    if (/[A-Z]/.test(password)) score += 20;
    if (/[a-z]/.test(password)) score += 15;
    if (/[0-9]/.test(password)) score += 15;
    if (/[^A-Za-z0-9]/.test(password)) score += 10;

    let text = "Weak";
    let color = "var(--danger)";
    if (score >= 80) {
      text = "Strong";
      color = "var(--success)";
    } else if (score >= 50) {
      text = "Medium";
      color = "var(--warning)";
    }

    return {
      score,
      text,
      color,
      percent: Math.min(100, score)
    };
  },

  // Show error message on element
  showError(inputElement, message) {
    const group = inputElement.closest(".form-group") || inputElement.parentElement;
    let errorEl = group.querySelector(".form-error");
    if (!errorEl) {
      errorEl = document.createElement("div");
      errorEl.className = "form-error";
      group.appendChild(errorEl);
    }
    errorEl.innerText = message;
    errorEl.classList.add("visible");
    inputElement.style.borderColor = "var(--danger)";
  },

  // Clear error message on element
  clearError(inputElement) {
    const group = inputElement.closest(".form-group") || inputElement.parentElement;
    const errorEl = group.querySelector(".form-error");
    if (errorEl) {
      errorEl.classList.remove("visible");
    }
    inputElement.style.borderColor = "";
  },

  // Validate entire form against required fields
  validateForm(formElement) {
    let isValid = true;
    const requiredInputs = formElement.querySelectorAll("[required]");

    requiredInputs.forEach((input) => {
      this.clearError(input);

      if (!input.value || input.value.trim() === "") {
        this.showError(input, "This field is required.");
        isValid = false;
      } else if (input.type === "email" && !this.isValidEmail(input.value)) {
        this.showError(input, "Please enter a valid email address.");
        isValid = false;
      } else if (input.type === "number") {
        const val = parseFloat(input.value);
        const min = input.getAttribute("min");
        const max = input.getAttribute("max");
        if (min !== null && val < parseFloat(min)) {
          this.showError(input, `Value must be at least ${min}.`);
          isValid = false;
        }
        if (max !== null && val > parseFloat(max)) {
          this.showError(input, `Value cannot exceed ${max}.`);
          isValid = false;
        }
      }
    });

    return isValid;
  }
};

window.RetainIQValidation = RetainIQValidation;
