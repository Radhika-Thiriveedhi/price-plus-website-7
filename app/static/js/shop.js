// Shop inventory interactive filter using shared PricePulseUI utility
document.addEventListener("DOMContentLoaded", () => {
  const shopSearch = document.getElementById("shopInventorySearch");
  if (shopSearch && window.PricePulseUI) {
    window.PricePulseUI.bindTextFilter(shopSearch, ".pp-shop-inventory-row");
  }
});
