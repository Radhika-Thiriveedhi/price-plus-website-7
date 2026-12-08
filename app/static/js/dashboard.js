// Dashboard table filter & quick price sanity checks
document.addEventListener("DOMContentLoaded", () => {
  const filterInput = document.querySelector("[data-table-filter]");
  if (filterInput) {
    const targetSelector = filterInput.getAttribute("data-table-filter");
    const rows = document.querySelectorAll(`${targetSelector} tbody tr`);
    filterInput.addEventListener("input", () => {
      const term = filterInput.value.trim().toLowerCase();
      rows.forEach((row) => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(term) ? "" : "none";
      });
    });
  }

  document.querySelectorAll(".pp-quick-price-form").forEach((form) => {
    form.addEventListener("submit", (e) => {
      const input = form.querySelector("input[name='price']");
      if (!input || parseFloat(input.value) <= 0) {
        e.preventDefault();
        window.alert("Please enter a valid positive price.");
      }
    });
  });
});
