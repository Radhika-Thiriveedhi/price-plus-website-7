// PricePulse main interactions
document.addEventListener("DOMContentLoaded", () => {
  // Smooth auto-hide non-error flash alerts after 6 seconds
  document.querySelectorAll(".alert.pp-auto-dismiss").forEach((alertEl) => {
    setTimeout(() => {
      alertEl.style.transition = "opacity 0.35s ease";
      alertEl.style.opacity = "0";
      setTimeout(() => alertEl.remove(), 360);
    }, 6000);
  });

  // Confirmation dialog helper for moderation / removal forms
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const msg = form.getAttribute("data-confirm");
      if (msg && !window.confirm(msg)) {
        event.preventDefault();
      }
    });
  });

  // One-click demo credential autofill buttons on login page
  document.querySelectorAll("[data-demo-ident]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const identInput = document.querySelector("#identifier");
      const passInput = document.querySelector("#password");
      if (identInput && passInput) {
        identInput.value = btn.getAttribute("data-demo-ident");
        passInput.value = btn.getAttribute("data-demo-pass");
        identInput.focus();
      }
    });
  });
});


window.PricePulseUI = {
  bindTextFilter(inputEl, rowSelector) {
    if (!inputEl) return;
    const rows = document.querySelectorAll(rowSelector);
    inputEl.addEventListener("input", () => {
      const term = inputEl.value.trim().toLowerCase();
      rows.forEach((row) => {
        const text = (row.textContent || "").toLowerCase();
        row.style.display = text.includes(term) ? "" : "none";
      });
    });
  },
};
