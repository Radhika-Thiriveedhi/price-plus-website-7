// Shop inventory interactive filter & quick highlights
document.addEventListener("DOMContentLoaded", () => {
  const shopSearch = document.getElementById("shopInventorySearch");
  if (shopSearch) {
    const rows = document.querySelectorAll(".pp-shop-inventory-row");
    shopSearch.addEventListener("input", () => {
      const q = shopSearch.value.trim().toLowerCase();
      rows.forEach((r) => {
        r.style.display = r.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
  }
});
