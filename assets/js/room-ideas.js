/* Room Ideas: budget filters, sorting and local supplier estimates. */
(() => {
  "use strict";
  const filters = [...document.querySelectorAll("[data-room-filter]")];
  const cards = [...document.querySelectorAll(".wf-hub-card[id^='room-category-']")];
  if (filters.length && cards.length) {
    const bar = document.querySelector(".wf-room-filterbar");
    const budget = document.getElementById("wf-room-budget");
    const style = document.getElementById("wf-room-style");
    const sort = document.getElementById("wf-room-sort");
    const empty = document.getElementById("wf-room-empty");
    const count = document.getElementById("wf-room-count");
    let active = "room-collection";
    const filter = () => {
      let n = 0;
      cards.forEach(card => {
        const roomMatches = active === "room-collection" || card.id === active;
        const budgetMatches = budget.value === "all" || Number(card.dataset.budgetMin) < Number(budget.value);
        const styleMatches = style.value === "all" || card.dataset.style === style.value;
        card.hidden = !(roomMatches && budgetMatches && styleMatches);
        if (!card.hidden) n++;
      });
      const ordered = [...cards].sort((a,b) => sort.value === "low"
        ? Number(a.dataset.budgetMin) - Number(b.dataset.budgetMin)
        : sort.value === "high" ? Number(b.dataset.budgetMin) - Number(a.dataset.budgetMin)
        : Number(a.dataset.order) - Number(b.dataset.order));
      const parent = cards[0].parentElement;
      ordered.forEach(card => parent.append(card));
      filters.forEach(a => {
        const on = a.dataset.roomFilter === active;
        a.classList.toggle("active",on);
        if (on) a.setAttribute("aria-current","true");
        else a.removeAttribute("aria-current");
      });
      count.textContent = n + (n === 1 ? " room idea" : " room ideas");
      empty.hidden = n !== 0;
    };
    const setRoom = id => {
      active = filters.some(a => a.dataset.roomFilter === id) ? id : "room-collection";
      filter();
    };
    filters.forEach(a => a.addEventListener("click", e => {
      e.preventDefault();
      setRoom(a.dataset.roomFilter);
      history.replaceState(null, "", "#" + active);
    }));
    [budget,style,sort].forEach(el => el.addEventListener("change",filter));
    document.getElementById("wf-room-reset").addEventListener("click",() => {
      budget.value = "all"; style.value = "all"; sort.value = "default";
      setRoom("room-collection");
      history.replaceState(null,"","#room-collection");
    });
    bar.hidden = false;
    document.documentElement.dataset.roomIdeasReady = "true";
    setRoom(location.hash.slice(1));
    window.addEventListener("hashchange", () => setRoom(location.hash.slice(1)));
  }

  const host = document.querySelector("[data-local-budget]");
  if (!host) return;
  const rows = [...document.querySelectorAll(".wf-idea-prices tbody tr")];
  if (!rows.length) return;
  const form = document.createElement("form");
  form.className = "wf-local-budget";
  const field = (label,value,type,optional=false) => {
    const l = document.createElement("label");
    const input = document.createElement("input");
    l.textContent = label;
    input.type = type; input.value = value; input.required = !optional;
    if (type === "number") {
      input.min = "0"; input.step = "any"; input.max = "1000000000";
      input.inputMode = "decimal";
    }
    l.append(input); form.append(l);
    return input;
  };
  const currency = field("Currency code (no conversion)","PKR","text");
  currency.pattern = "[A-Za-z]{3}"; currency.maxLength = 3;
  const lines = rows.map(row => {
    const name = row.cells[0].textContent.trim();
    const qty = row.cells[1].textContent.trim();
    const quantity = Number.parseFloat(qty.replaceAll(",",""));
    const unit = qty.replace(/^[\d,.]+\s*/,"");
    return [field(name + " quantity (" + unit + ")",String(quantity || 1),"number"),
      field(name + " unit price","","number")];
  });
  const extras = ["Installation","Delivery","Other costs / taxes"].map(name => field(name + " (optional)","0","number",true));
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
})();
