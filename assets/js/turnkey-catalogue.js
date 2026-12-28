/* Accessible static catalogue drawer, shared site navigation and native details. */
(() => {
  'use strict';
  const drawer = document.getElementById('wf-catalogue-drawer');
  const opener = document.getElementById('wf-catalogue-menu');
  const closer = document.getElementById('wf-catalogue-close');
  if (!drawer || !opener || !closer) return;
  let previousOverflow = '';
  function toggle(open) {
    if (open === (opener.getAttribute('aria-expanded') === 'true')) return;
    drawer.classList.toggle('is-open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    opener.setAttribute('aria-expanded', String(open));
    drawer.inert = !open;
    if (open) {
      previousOverflow = document.body.style.overflow;
      document.body.style.overflow = 'hidden';
      closer.focus();
    } else {
      document.body.style.overflow = previousOverflow;
      opener.focus();
    }
  }
  opener.addEventListener('click', () => toggle(true));
  closer.addEventListener('click', () => toggle(false));
  drawer.addEventListener('click', (event) => {
    if (event.target.closest('a')) toggle(false);
  });
  document.addEventListener('keydown', (event) => {
    if (opener.getAttribute('aria-expanded') !== 'true') return;
    if (event.key === 'Escape') { event.preventDefault(); toggle(false); }
    if (event.key !== 'Tab') return;
    const focusable = Array.from(drawer.querySelectorAll('a[href],button:not([disabled])'));
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });
})();
