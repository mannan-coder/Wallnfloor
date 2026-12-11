/**
 * Google Tag Manager (GTM) Dynamic Live Config
 * ============================================
 * Live Hosting instructions:
 * Edit the GTM_ID value below in Hostinger File Manager to change GTM ID across the ENTIRE site live!
 */

(function() {
    // CHANGE YOUR GTM ID HERE ON LIVE HOSTING:
    var GTM_ID = "GTM-MC8M8FPG";

    if (!GTM_ID || GTM_ID === "GTM-XXXXXXX") return;

    window.GTM_ID = GTM_ID;

    // 1. Head Script Injection
    (function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
    new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
    j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
    'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
    })(window,document,'script','dataLayer', GTM_ID);

    // 2. Noscript iframe Injection
    function injectNoscript() {
        if (!document.body || document.getElementById('gtm-noscript')) return;
        var ns = document.createElement('noscript');
        ns.id = 'gtm-noscript';
        var iframe = document.createElement('iframe');
        iframe.src = 'https://www.googletagmanager.com/ns.html?id=' + GTM_ID;
        iframe.height = '0';
        iframe.width = '0';
        iframe.style.display = 'none';
        iframe.style.visibility = 'hidden';
        ns.appendChild(iframe);
        document.body.insertBefore(ns, document.body.firstChild);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', injectNoscript);
    } else {
        injectNoscript();
    }

    // --- Add Category name to WhatsApp Links ---
    document.addEventListener('click', function(e) {
        var link = e.target.closest('a[href*="wa.me"]');
        if (!link) return;
        
        var h1 = document.querySelector('h1');
        var categoryName = "";
        
        if (h1 && h1.innerText) {
            categoryName = h1.innerText.replace(/\n/g, ' ').trim();
        } else {
            categoryName = document.title.split('|')[0].split(' in ')[0].trim();
        }

        if (categoryName && categoryName.toLowerCase() !== "home" && categoryName !== "Wall & Floor Home Interior") {
            var href = link.getAttribute('href');
            if (href && href.includes('text=') && !link.dataset.waUpdated) {
                try {
                    var url = new URL(href);
                    var textParam = url.searchParams.get('text');
                    if (textParam && !textParam.includes('for ' + categoryName)) {
                        var newText = textParam;
                        if (newText.endsWith('.')) {
                            newText = newText.slice(0, -1);
                        }
                        newText += ' for ' + categoryName + '.';
                        url.searchParams.set('text', newText);
                        link.setAttribute('href', url.toString());
                        link.dataset.waUpdated = 'true';
                    }
                } catch(err) {}
            }
        }
    }, true);

    // --- Lightweight GDPR / Cookie & AdSense Consent Notice ---
    function initCookieConsent() {
        try {
            if (localStorage.getItem('wf_cookie_consent')) return;
        } catch(e) { return; }
        if (!document.body || document.getElementById('wf-cookie-banner')) return;

        var banner = document.createElement('div');
        banner.id = 'wf-cookie-banner';
        banner.setAttribute('role', 'dialog');
        banner.setAttribute('aria-label', 'Cookie and privacy notice');
        banner.style.cssText = 'position:fixed; bottom:1rem; left:50%; transform:translateX(-50%); width:min(680px, calc(100% - 2rem)); z-index:99990; background:rgba(16,13,11,0.96); border:1px solid rgba(212,163,74,0.45); border-radius:10px; padding:1rem 1.25rem; box-shadow:0 16px 40px rgba(0,0,0,0.65); backdrop-filter:blur(12px); -webkit-backdrop-filter:blur(12px); display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.9rem; font-family:inherit; color:#E8E2D5; font-size:0.82rem; line-height:1.5;';

        var text = document.createElement('div');
        text.style.cssText = 'flex:1 1 300px; min-width:220px;';
        text.innerHTML = 'We use cookies for site functionality, analytics, and Google AdSense advertising. By continuing, you agree to our <a href="privacy-policy.html" style="color:#D4A34A; text-decoration:underline;">Privacy Policy</a>.';

        var actions = document.createElement('div');
        actions.style.cssText = 'display:flex; align-items:center; gap:0.6rem; flex-shrink:0;';

        var btnEssential = document.createElement('button');
        btnEssential.type = 'button';
        btnEssential.textContent = 'Essential Only';
        btnEssential.style.cssText = 'background:transparent; color:#D4A34A; border:1px solid rgba(212,163,74,0.5); padding:0.45rem 0.85rem; border-radius:4px; font-size:0.75rem; font-weight:600; cursor:pointer;';

        var btnAccept = document.createElement('button');
        btnAccept.type = 'button';
        btnAccept.textContent = 'Accept All';
        btnAccept.style.cssText = 'background:#C4141B; color:#FFFFFF; border:1px solid #C4141B; padding:0.45rem 0.95rem; border-radius:4px; font-size:0.75rem; font-weight:700; cursor:pointer;';

        function saveChoice(val) {
            try { localStorage.setItem('wf_cookie_consent', val); } catch(e) {}
            window.dataLayer = window.dataLayer || [];
            window.dataLayer.push({ event: 'wf_cookie_consent_updated', consent_choice: val });
            if (banner.parentNode) banner.parentNode.removeChild(banner);
        }

        btnEssential.addEventListener('click', function() { saveChoice('essential'); });
        btnAccept.addEventListener('click', function() { saveChoice('all'); });

        actions.appendChild(btnEssential);
        actions.appendChild(btnAccept);
        banner.appendChild(text);
        banner.appendChild(actions);
        document.body.appendChild(banner);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCookieConsent);
    } else {
        initCookieConsent();
    }
})();
