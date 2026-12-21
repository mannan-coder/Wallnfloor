/* Compare complete, itemised quotes on this device. No persistence or submission. */
(function () {
  'use strict';
  function compare(values) {
    if (values.length !== 12) return null;
    const totals = [0, 0];
    for (const [i, value] of values.entries()) {
      const raw = String(value).trim();
      if (!/^\d{1,10}(?:\.\d{1,2})?$/.test(raw)) return null;
      totals[i % 2] += Math.round(Number(raw) * 100);
    }
    return {a: totals[0]/100, b: totals[1]/100, difference: Math.abs(totals[0]-totals[1])/100};
  }
  if (typeof module === 'object' && module.exports) module.exports = compare;
  if (typeof document === 'undefined') return;
  const money = new Intl.NumberFormat('en-PK',{maximumFractionDigits:2});
  function update(root) {
    const fields = [...root.querySelectorAll('input')];
    const result = compare(fields.map(f => f.value));
    const output = root.querySelector('output');
    if (!output) return;
    if (!result) {
      output.textContent = 'Enter all 12 amounts as non-negative numbers with up to 10 digits and two decimals. Use zero for confirmed inclusions only.';
      return;
    }
    const {a,b,difference} = result;
    output.textContent = 'A · PKR '+money.format(a)+'   /   B · PKR '+money.format(b)+'. '+(difference ?
      (a < b ? 'A' : 'B')+' costs PKR '+money.format(difference)+' less on these figures.' : 'Both totals are equal.');
  }
  document.addEventListener('input', function (e) {
    const root = e.target.closest('#wf-quote-check');
    if (root) update(root);
  });
  document.addEventListener('click', function (e) {
    const button = e.target.closest('#wf-quote-check button');
    if (!button) return;
    const root = button.closest('#wf-quote-check');
    const fields = [...root.querySelectorAll('input')];
    fields.forEach(f => {f.value = button.id === 'wf-example' ? f.dataset.example : '';});
    update(root);
    if (button.id === 'wf-clear') fields[0].focus();
  });
})();
