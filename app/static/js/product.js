// Product & variant form helpers (auto-generate clean variant label)
document.addEventListener("DOMContentLoaded", () => {
  const qtyInput = document.getElementById("quantity_value");
  const unitSelect = document.getElementById("unit");
  const packSelect = document.getElementById("packaging_type");
  const variantInput = document.getElementById("variant_name");

  if (qtyInput && unitSelect && packSelect && variantInput) {
    let userEdited = variantInput.value.trim().length > 0;
    variantInput.addEventListener("input", () => {
      userEdited = variantInput.value.trim().length > 0;
    });

    const syncLabel = () => {
      if (userEdited) return;
      const qty = qtyInput.value ? qtyInput.value.trim() : "1";
      const unit = unitSelect.value || "kg";
      const pack = packSelect.value || "Pack";
      variantInput.value = `${qty} ${unit} ${pack}`;
    };

    qtyInput.addEventListener("input", syncLabel);
    unitSelect.addEventListener("change", syncLabel);
    packSelect.addEventListener("change", syncLabel);
  }
});
