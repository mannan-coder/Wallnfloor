/* Room Ideas: mount controls only into the rendered page, not its x-dc template. */
(() => {
  "use strict";
  const settings = {
    room: location.hash.slice(1) || "room-collection",
    budget: "all",
    style: "all",
    sort: "default"
  };
  const rendered = selector => [...document.querySelectorAll(selector)].find(
    node => !node.closest("x-dc,template,noscript")
  );

  function mountCollection() {
    const bar = rendered(".wf-room-filterbar");
    if (!bar) return;
    const main = bar.closest("main");
    if (!main) return;
    const filters = [...main.querySelectorAll("[data-room-filter]")];
    const cards = [...main.querySelectorAll(".wf-hub-card[id^='room-category-']")];
    const budget = bar.querySelector("#wf-room-budget");
    const style = bar.querySelector("#wf-room-style");
    const sort = bar.querySelector("#wf-room-sort");
    const reset = bar.querySelector("#wf-room-reset");
    const empty = main.querySelector("#wf-room-empty");
    const count = main.querySelector("#wf-room-count");
    if (!filters.length || !cards.length || !budget || !style || !sort || !reset || !empty || !count) return;

    const apply = () => {
      const currentCards = [...main.querySelectorAll(".wf-hub-card[id^='room-category-']")];
      const currentFilters = [...main.querySelectorAll("[data-room-filter]")];
      if (!currentCards.length) return;
      if (!currentFilters.some(a => a.dataset.roomFilter === settings.room)) settings.room = "room-collection";
      let n = 0;
      currentCards.forEach(card => {
        const roomMatches = true;
        const budgetMatches = settings.budget === "all" || Number(card.dataset.budgetMin) < Number(settings.budget);
        const styleMatches = settings.style === "all" || card.dataset.style === settings.style;
        const hidden = !(roomMatches && budgetMatches && styleMatches);
        if (card.hidden !== hidden) card.hidden = hidden;
        const section = card.closest(".wf-room-section");
        if (section && section.hidden !== hidden) section.hidden = hidden;
        if (!hidden) n++;
      });
      const ordered = [...currentCards].sort((a,b) => {
        const byOriginal = Number(a.dataset.order) - Number(b.dataset.order);
        if (settings.sort === "low") return Number(a.dataset.budgetMin) - Number(b.dataset.budgetMin) || byOriginal;
        if (settings.sort === "high") return Number(b.dataset.budgetMin) - Number(a.dataset.budgetMin) || byOriginal;
        return byOriginal;
      });
      // Do not mutate the React-rendered list again if already in the desired order.
      if (ordered.some((card,i) => card !== currentCards[i])) {
        const nodes = ordered.map(card => card.closest(".wf-room-section") || card);
        const parent = nodes[0].parentElement;
        nodes.forEach(node => parent.append(node));
      }
      currentFilters.forEach(a => {
        const on = a.dataset.roomFilter === settings.room;
        a.classList.toggle("active",on);
        if (on) a.setAttribute("aria-current","true");
        else a.removeAttribute("aria-current");
      });
      const label = n + (n === 1 ? " room idea" : " room ideas");
      if (count.textContent !== label) count.textContent = label;
      if (empty.hidden !== (n !== 0)) empty.hidden = n !== 0;
    };

    if (budget.value !== settings.budget) budget.value = settings.budget;
    if (style.value !== settings.style) style.value = settings.style;
    if (sort.value !== settings.sort) sort.value = settings.sort;
    [budget,style,sort,reset].forEach(el => { if (el.disabled) el.disabled = false; });
    if (bar.hidden) bar.hidden = false;
    document.documentElement.dataset.roomIdeasReady = "true";
    apply();
  }

  function mountBudget() {
    const host = rendered("[data-local-budget]");
    if (!host || host.querySelector(".wf-local-budget")) return;
    const rows = [...host.closest("main").querySelectorAll(".wf-idea-prices tbody tr")];
    if (!rows.length) return;
    const form = document.createElement("form");
    form.className = "wf-local-budget";
    const field = (label,value,type,optional=false,parent=form) => {
      const l = document.createElement("label");
      const input = document.createElement("input");
      l.textContent = label;
      input.type = type; input.value = value; input.required = !optional;
      if (type === "number") {
        input.min = "0"; input.step = "any"; input.max = "1000000000";
        input.inputMode = "decimal";
      }
      l.append(input); parent.append(l);
      return input;
    };
    const currency = field("Currency code (no conversion)","PKR","text");
    currency.pattern = "[A-Za-z]{3}"; currency.maxLength = 3;
    const lines = rows.map(row => {
      const name = row.cells[0].textContent.trim();
      const qty = row.cells[1].textContent.trim();
      const quantity = Number.parseFloat(qty.replaceAll(",",""));
      const unit = qty.replace(/^[\d,.]+\s*/,"");
      const group = document.createElement("div");
      group.className = "wf-budget-product";
      const heading = document.createElement("strong");
      heading.textContent = name;
      group.append(heading);
      form.append(group);
      return [field("Quantity (" + unit + ")",String(quantity || 1),"number",false,group),
        field("Unit price","","number",false,group)];
    });
    const extraGroup = document.createElement("div");
    extraGroup.className = "wf-budget-extras";
    form.append(extraGroup);
    const extras = ["Installation","Delivery","Other costs / taxes"].map(name => field(name + " (optional)","0","number",true,extraGroup));
    const button = document.createElement("button");
    button.type = "submit"; button.textContent = "Calculate estimate"; form.append(button);
    const output = document.createElement("output");
    output.setAttribute("aria-live","polite"); form.append(output);
    const number = n => n.toLocaleString("en",{maximumFractionDigits:2,minimumFractionDigits:2});
    form.addEventListener("submit", e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const material = lines.reduce((sum,[q,p]) => sum + Number(q.value)*Number(p.value),0);
      const additional = extras.reduce((sum,input) => sum + Number(input.value || 0),0);
      const code = currency.value.toUpperCase();
      output.replaceChildren();
      for (const [label,value] of [["Materials",material],["Additional costs",additional],["Planning total",material+additional]]) {
        const row = document.createElement("span");
        row.textContent = label + ": " + code + " " + number(value);
        output.append(row);
      }
    });
    form.addEventListener("input",() => output.replaceChildren());
    host.append(form);
  
  }

  function mount() {
    mountCollection();
    mountBudget();
  }

  function start() {
    document.addEventListener("click", e => {
      const bar = rendered(".wf-room-filterbar");
      const main = bar?.closest("main");
      if (!main || !main.contains(e.target)) return;
      const link = e.target.closest("[data-room-filter]");
      const reset = e.target.closest("#wf-room-reset");
      if (!link && !reset) return;
      e.preventDefault();
      if (reset) {
        settings.budget = "all"; settings.style = "all"; settings.sort = "default"; settings.room = "room-collection";
      } else {
        settings.room = link.dataset.roomFilter;
        settings.budget = "all"; settings.style = "all";
      }
      mountCollection();
      history.replaceState(null, "", "#" + settings.room);
      if (link) {
        const target = settings.room === "room-collection" ? main.querySelector("#room-collection") : [...main.querySelectorAll(".wf-hub-card")].find(card => card.id === settings.room)?.closest(".wf-room-section");
        target?.scrollIntoView({block:"start",behavior:"smooth"});
      }
    });
    document.addEventListener("change", e => {
      const bar = rendered(".wf-room-filterbar");
      if (!bar || !bar.contains(e.target)) return;
      const key = {"wf-room-budget":"budget","wf-room-style":"style","wf-room-sort":"sort"}[e.target.id];
      if (!key) return;
      settings[key] = e.target.value;
      mountCollection();
    });
    mount();
    let queued = false;
    const observer = new MutationObserver(() => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => {
        queued = false;
        mount();
      });
    });
    observer.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "disabled"] });
    window.addEventListener("hashchange", () => {
      settings.room = location.hash.slice(1) || "room-collection";
      mountCollection();
    });
    window.addEventListener("pageshow", mount);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start, {once:true});
  else start();
})();
