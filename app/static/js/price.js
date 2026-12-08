// Price input helpers & bill evidence preview with size/type validation
document.addEventListener("DOMContentLoaded", () => {
  const evidenceInput = document.getElementById("evidence_image");
  const previewWrap = document.getElementById("evidencePreviewWrap");
  const previewImg = document.getElementById("evidencePreviewImg");
  const ALLOWED = new Set(["image/png", "image/jpeg", "image/webp", "image/gif"]);
  const MAX_BYTES = 8 * 1024 * 1024;

  if (evidenceInput && previewWrap && previewImg) {
    evidenceInput.addEventListener("change", () => {
      const file = evidenceInput.files && evidenceInput.files[0];
      if (!file || (file.type && !ALLOWED.has(file.type)) || file.size > MAX_BYTES) {
        previewWrap.classList.add("d-none");
        return;
      }
      const reader = new FileReader();
      reader.onload = (ev) => {
        previewImg.src = String(ev.target.result || "");
        previewWrap.classList.remove("d-none");
      };
      reader.readAsDataURL(file);
    });
  }
});
