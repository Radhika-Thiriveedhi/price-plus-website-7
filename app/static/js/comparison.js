// Price comparison variant switcher & quick copy summary
document.addEventListener("DOMContentLoaded", () => {
  const variantSelect = document.getElementById("compareVariantSelect");
  if (variantSelect) {
    variantSelect.addEventListener("change", () => {
      if (variantSelect.value) {
        window.location.href = `/compare/${variantSelect.value}`;
      }
    });
  }

  const copyBtn = document.getElementById("copyComparisonBtn");
  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      const summary = copyBtn.getAttribute("data-summary") || window.location.href;
      try {
        await navigator.clipboard.writeText(summary);
        const orig = copyBtn.textContent;
        copyBtn.textContent = "Copied!";
        setTimeout(() => {
          copyBtn.textContent = orig;
        }, 1800);
      } catch (_err) {
        // Fallback prompt for browsers without Clipboard API
        window.prompt("Copy price summary:", summary);
      }
    });
  }
});
