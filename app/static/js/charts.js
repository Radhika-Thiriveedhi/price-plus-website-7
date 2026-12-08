// PricePulse custom HTML5 Canvas charts (Zero external dependency, Zero blue palette)
window.PricePulseCharts = (function () {
  const PALETTE = [
    "#1F5E3B", // Forest Green
    "#C85A32", // Terracotta
    "#B97D1E", // Ochre
    "#4A7C59", // Sage
    "#6B5E4C", // Warm Umber
    "#8D3B24", // Burnt Sienna
  ];

  function drawLineTrend(canvasId, tooltipId, seriesList, currencySymbol = "₹") {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const tooltip = tooltipId ? document.getElementById(tooltipId) : null;

    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const width = Math.max(rect.width || 640, 320);
    const height = 290;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, width, height);

    const allPoints = [];
    seriesList.forEach((s) => s.points.forEach((p) => allPoints.push(p)));
    if (!allPoints.length) {
      ctx.fillStyle = "#7B786E";
      ctx.font = "14px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("No historical price points recorded for this filter yet.", width / 2, height / 2);
      return;
    }

    const uniqueDates = Array.from(new Set(allPoints.map((p) => p.date))).sort();
    const minPrice = Math.min(...allPoints.map((p) => p.price));
    const maxPrice = Math.max(...allPoints.map((p) => p.price));
    const padRange = Math.max((maxPrice - minPrice) * 0.18, 2);
    const yMin = Math.max(0, Math.floor(minPrice - padRange));
    const yMax = Math.ceil(maxPrice + padRange);

    const margin = { top: 24, right: 24, bottom: 44, left: 58 };
    const plotW = width - margin.left - margin.right;
    const plotH = height - margin.top - margin.bottom;

    const xPos = (dateStr) => {
      if (uniqueDates.length === 1) return margin.left + plotW / 2;
      const idx = uniqueDates.indexOf(dateStr);
      return margin.left + (idx / (uniqueDates.length - 1)) * plotW;
    };

    const yPos = (price) => {
      if (yMax === yMin) return margin.top + plotH / 2;
      return margin.top + plotH - ((price - yMin) / (yMax - yMin)) * plotH;
    };

    // Grid lines
    ctx.strokeStyle = "#ECE6DA";
    ctx.lineWidth = 1;
    ctx.fillStyle = "#7B786E";
    ctx.font = "11px sans-serif";
    ctx.textAlign = "right";
    const steps = 4;
    for (let i = 0; i <= steps; i++) {
      const val = yMin + ((yMax - yMin) * i) / steps;
      const y = yPos(val);
      ctx.beginPath();
      ctx.moveTo(margin.left, y);
      ctx.lineTo(width - margin.right, y);
      ctx.stroke();
      ctx.fillText(`${currencySymbol}${val.toFixed(0)}`, margin.left - 8, y + 4);
    }

    // X-axis date labels
    ctx.textAlign = "center";
    const labelStep = Math.max(1, Math.ceil(uniqueDates.length / 6));
    uniqueDates.forEach((d, idx) => {
      if (idx % labelStep === 0 || idx === uniqueDates.length - 1) {
        const pt = allPoints.find((p) => p.date === d);
        ctx.fillText(pt ? pt.label : d, xPos(d), height - 16);
      }
    });

    // Plot each shop line
    const plottedDots = [];
    seriesList.forEach((series, sIdx) => {
      const color = PALETTE[sIdx % PALETTE.length];
      const pts = series.points.slice().sort((a, b) => a.date.localeCompare(b.date));
      if (!pts.length) return;

      ctx.strokeStyle = color;
      ctx.lineWidth = 2.6;
      ctx.lineJoin = "round";
      ctx.beginPath();
      pts.forEach((p, idx) => {
        const x = xPos(p.date);
        const y = yPos(p.price);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();

      pts.forEach((p) => {
        const x = xPos(p.date);
        const y = yPos(p.price);
        ctx.fillStyle = "#FFFFFF";
        ctx.beginPath();
        ctx.arc(x, y, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = color;
        ctx.lineWidth = 2.2;
        ctx.stroke();
        plottedDots.push({ x, y, color, shop: series.shop_name, point: p });
      });
    });

    // Interactive hover tooltip
    if (tooltip) {
      canvas.onmousemove = (ev) => {
        const cRect = canvas.getBoundingClientRect();
        const mx = ev.clientX - cRect.left;
        const my = ev.clientY - cRect.top;
        let closest = null;
        let minDist = 18;
        plottedDots.forEach((dot) => {
          const dist = Math.hypot(dot.x - mx, dot.y - my);
          if (dist < minDist) {
            minDist = dist;
            closest = dot;
          }
        });
        if (closest) {
          tooltip.style.display = "block";
          tooltip.style.left = `${Math.min(closest.x + 12, width - 170)}px`;
          tooltip.style.top = `${Math.max(closest.y - 44, 6)}px`;
          tooltip.replaceChildren();
          const shopEl = document.createElement("strong");
          shopEl.textContent = String(closest.shop || "Shop");
          tooltip.appendChild(shopEl);
          tooltip.appendChild(document.createElement("br"));
          tooltip.appendChild(
            document.createTextNode(
              `${closest.point.label}: ${currencySymbol}${Number(closest.point.price).toFixed(2)}`
            )
          );
        } else {
          tooltip.style.display = "none";
        }
      };
      canvas.onmouseleave = () => {
        tooltip.style.display = "none";
      };
    }
  }

  return { drawLineTrend, PALETTE };
})();
