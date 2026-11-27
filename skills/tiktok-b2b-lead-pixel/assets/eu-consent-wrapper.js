(() => {
  "use strict";
  const nonce = document.currentScript?.nonce;
  let granted = false;
  let installed = false;

  window.tiktokB2BCanTrack = () => granted && installed;
  window.tiktokB2BSetMarketingConsent = (choice) => {
    granted = choice === true;
    if (!granted) {
      if (installed) window.ttq?.revokeConsent?.();
      return;
    }
    if (installed) {
      window.ttq?.grantConsent?.();
      return;
    }
    const base = document.querySelector('script#tiktok-b2b-consent-pixel[type="text/plain"]');
    if (!base) return;
    const script = document.createElement("script");
    if (nonce) script.nonce = nonce;
    script.textContent = base.textContent;
    document.head.appendChild(script);
    installed = typeof window.ttq?.track === "function";
  };
})();
