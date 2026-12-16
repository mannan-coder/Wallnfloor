/* Shared collection-page anchor navigation; works with the dynamically rendered site shell. */
(function () {
  "use strict";
  const selector = '.wf-collection-nav a[href^="#"], .wf-collection-hero-cta[href^="#"]';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  function targetFor(hash) {
    if (!hash || hash === '#') return null;
    let id;
    try { id = decodeURIComponent(hash.slice(1)); } catch (_) { return null; }
    return Array.from(document.querySelectorAll('[id]')).find(function (node) {
      return node.id === id && node.getClientRects().length > 0 && !node.closest('template,noscript');
    }) || null;
  }
  function offset() {
    const header = Array.from(document.querySelectorAll('header')).find(function (node) {
      return node.getClientRects().length && getComputedStyle(node).position === 'fixed';
    });
    return (header ? Math.max(0, header.getBoundingClientRect().bottom) : 72) + 20;
  }
  function mark(hash) {
    document.querySelectorAll('.wf-collection-nav a[href^="#"]').forEach(function (link) {
      if (link.getAttribute('href') === hash) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  function navigate(hash, updateHistory, focusTarget) {
    const target = targetFor(hash);
    if (!target) return false;
    if (updateHistory && location.hash !== hash) history.pushState(null, '', hash);
    if (focusTarget) {
      if (!target.hasAttribute('tabindex')) {
        target.setAttribute('tabindex', '-1');
        target.addEventListener('blur', function () { target.removeAttribute('tabindex'); }, {once:true});
      }
      target.focus({preventScroll:true});
    }
    mark(hash);
    const top = Math.max(0, window.scrollY + target.getBoundingClientRect().top - offset());
    window.scrollTo({top:top, behavior:reduced.matches ? 'instant' : 'smooth'});
    return true;
  }
  document.addEventListener('click', function (event) {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const link = event.target instanceof Element && event.target.closest(selector);
    if (!link) return;
    const hash = link.getAttribute('href');
    if (!targetFor(hash)) return;
    event.preventDefault();
    event.stopPropagation();
    navigate(hash, true, true);
  }, true);
  window.addEventListener('popstate', function () {
    if (location.hash) navigate(location.hash, false, false);
    else mark('');
  });
  function initialHash() {
    if (!location.hash) return;
    if (navigate(location.hash, false, false)) return;
    const observer = new MutationObserver(function () {
      if (navigate(location.hash, false, false)) observer.disconnect();
    });
    observer.observe(document.body, {childList:true, subtree:true});
    window.setTimeout(function () { observer.disconnect(); }, 5000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initialHash, {once:true});
  else initialHash();
})();
