// Price input helpers & bill evidence preview
document.addEventListener("DOMContentLoaded", () => {
  const evidenceInput = document.getElementById("evidence_image");
  const previewWrap = document.getElementById("evidencePreviewWrap");
  const previewImg = document.getElementById("evidencePreviewImg");

  if (evidenceInput && previewWrap && previewImg) {
    evidenceInput.addEventListener("change", () => {
      const file = evidenceInput.files && evidenceInput.files[0];
      if (!file) {
        previewWrap.classList.add("d-none");
        return;
      }
      const reader = new FileReader();
      reader.onload = (ev) => {
        previewImg.src = ev.target.result;
        previewWrap.classList.remove("d-none");
      };
      reader.readAsDataURL(file);
    });
  }
});
