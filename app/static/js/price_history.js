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
    window.addEventListener("resize", render);
  } catch (err) {
    console.error("Failed to render price history chart:", err);
  }
});
