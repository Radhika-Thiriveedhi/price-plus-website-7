// Price history interactive loader
document.addEventListener("DOMContentLoaded", () => {
  const dataEl = document.getElementById("priceHistoryChartData");
  if (!dataEl || !window.PricePulseCharts) return;

  try {
    const payload = JSON.parse(dataEl.textContent || "{}");
    const render = () => {
      window.PricePulseCharts.drawLineTrend(
        "priceHistoryCanvas",
        "priceHistoryTooltip",
        payload.series || [],
        payload.currencySymbol || "₹"
      );
    };
    render();
    let resizeTimer = null;
    window.addEventListener("resize", () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(render, 120);
    });
  } catch (err) {
    console.error("Failed to render price history chart:", err);
  }
});
