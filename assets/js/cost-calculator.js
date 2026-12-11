/* Wall & Floor — Shared Interior Cost Calculator Engine */
(function () {
  "use strict";

  const WA_NUMBER = "923002444460";

  function fmtPKR(n) {
    return "PKR " + Math.round(n).toLocaleString("en-PK");
  }

  function waLink(text) {
    return "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(text);
  }

  function num(id) {
    const el = document.getElementById(id);
    if (!el) return 0;
    const v = parseFloat(el.value);
    return isNaN(v) || v < 0 ? 0 : v;
  }

  function sel(id) {
    const el = document.getElementById(id);
    return el ? el.value : "";
  }

  function setText(id, text) {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
  }

  function show(id, on) {
    const el = document.getElementById(id);
    if (el) el.hidden = !on;
  }

  // Material price ranges (PKR), gathered from the site's own category pages
  const RATES = {
    wallpaper: {
      unit: "roll", coverage: 50, // sq.ft per roll (53cm x 10m)
      tiers: {
        economy: { min: 1800, max: 3800, label: "Heavy-Duty Vinyl" },
        standard: { min: 2500, max: 5500, label: "Non-Woven Breathable" },
        premium: { min: 4500, max: 12000, label: "Premium Metallic Foil" },
      },
      installPct: 0.15,
    },
    flooring: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 80, max: 250, label: "PVC / Vinyl Sheet" },
        standard: { min: 180, max: 420, label: "SPC Rigid Core" },
        premium: { min: 280, max: 750, label: "Laminate / Herringbone SPC" },
      },
      installPct: 0.15,
    },
    "wall-panel": {
      unit: "sq.ft",
      tiers: {
        economy: { min: 180, max: 450, label: "PVC / WPC Panel" },
        standard: { min: 250, max: 600, label: "Fluted / 3D Wall Panel" },
        premium: { min: 350, max: 900, label: "PU / Charcoal / Marble Sheet" },
      },
      installPct: 0.2,
    },
    blinds: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 120, max: 300, label: "Roller Blinds (manual)" },
        standard: { min: 180, max: 480, label: "Zebra / Vertical Blinds" },
        premium: { min: 320, max: 900, label: "Motorized / Wooden Blinds" },
      },
      installPct: 0.1,
    },
    curtains: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 120, max: 300, label: "Standard Fabric Curtains" },
        standard: { min: 200, max: 550, label: "Blackout / Lined Curtains" },
        premium: { min: 350, max: 850, label: "Motorized Smart Curtains" },
      },
      installPct: 0.15,
    },
    ceiling: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 90, max: 200, label: "PVC Ceiling Panel" },
        standard: { min: 120, max: 350, label: "Gypsum False Ceiling" },
        premium: { min: 220, max: 650, label: "3D Design + LED Cove Lighting" },
      },
      installPct: 0.25,
    },
    moulding: {
      unit: "ft",
      tiers: {
        economy: { min: 40, max: 120, label: "Standard PU Trim" },
        standard: { min: 60, max: 180, label: "Decorative Wall Frames" },
        premium: { min: 80, max: 230, label: "Gold Accent / Classic Profile" },
      },
      installPct: 0.2,
    },
  };

  function computeQuantity(category, inputs) {
    const L = inputs.length || 0;
    const W = inputs.width || 0;
    const H = inputs.height || 8;
    const wastage = (inputs.wastage || 10) / 100;

    switch (category) {
      case "wallpaper": {
        const wallArea = 2 * (L + W) * H;
        const netWallArea = Math.max(wallArea - (inputs.openings || 0), 0);
        const withWastage = netWallArea * (1 + wastage);
        const rolls = Math.ceil(withWastage / RATES.wallpaper.coverage);
        return { qty: rolls, qtyLabel: rolls + " rolls", area: netWallArea };
      }
      case "flooring": {
        const floorArea = L * W;
        const withWastage = floorArea * (1 + wastage);
        return { qty: withWastage, qtyLabel: Math.ceil(withWastage) + " sq.ft", area: floorArea };
      }
      case "wall-panel": {
        const wallArea = L * H; // single selected wall
        const withWastage = wallArea * (1 + wastage);
        return { qty: withWastage, qtyLabel: Math.ceil(withWastage) + " sq.ft", area: wallArea };
      }
      case "blinds": {
        const qty = inputs.qty || 1;
        const area = L * W * qty; // L=width(ft), W=height(ft) here
        return { qty: area, qtyLabel: Math.ceil(area) + " sq.ft (" + qty + " window" + (qty > 1 ? "s" : "") + ")", area };
      }
      case "curtains": {
        const fullness = inputs.fullness || 2;
        const fabricWidth = L * fullness; // track width * fullness
        const area = fabricWidth * W; // x drop height
        return { qty: area, qtyLabel: Math.ceil(area) + " sq.ft fabric", area };
      }
      case "ceiling": {
        const area = L * W;
        return { qty: area, qtyLabel: Math.ceil(area) + " sq.ft", area };
      }
      case "moulding": {
        const perimeter = 2 * (L + W) * (1 + wastage);
        return { qty: perimeter, qtyLabel: Math.ceil(perimeter) + " ft", area: perimeter };
      }
      default:
        return { qty: 0, qtyLabel: "0", area: 0 };
    }
  }

  window.WFCalc = {
    RATES: RATES,
    fmtPKR: fmtPKR,
    waLink: waLink,
    num: num,
    sel: sel,
    setText: setText,
    show: show,

    run: function (category, inputs, resultIds) {
      const { qty, qtyLabel, area } = computeQuantity(category, inputs);
      const rates = RATES[category];
      if (!rates || qty <= 0) {
        show(resultIds.box, false);
        return null;
      }

      const tierKey = inputs.tier || "standard";
      const tier = rates.tiers[tierKey];
      const matMin = qty * tier.min;
      const matMax = qty * tier.max;
      const installMin = matMin * rates.installPct;
      const installMax = matMax * rates.installPct;
      const totalMin = matMin + installMin;
      const totalMax = matMax + installMax;

      setText(resultIds.qty, qtyLabel);
      setText(resultIds.tierLabel, tier.label);
      setText(resultIds.material, fmtPKR(matMin) + " – " + fmtPKR(matMax));
      setText(resultIds.install, fmtPKR(installMin) + " – " + fmtPKR(installMax));
      setText(resultIds.total, fmtPKR(totalMin) + " – " + fmtPKR(totalMax));
      show(resultIds.box, true);

      return { qty, qtyLabel, tier, matMin, matMax, installMin, installMax, totalMin, totalMax };
    },
  };
})();
