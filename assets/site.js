// Shared helpers: language toggle and number formatting.
(function () {
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem("lang"); } catch (e) {}
  var lang = saved || ((navigator.language || "zh").toLowerCase().indexOf("zh") === 0 ? "zh" : "en");
  root.setAttribute("data-lang", lang);

  document.addEventListener("DOMContentLoaded", function () {
    // Translucent header: show its edge only once content scrolls under it.
    var header = document.querySelector("header.site"), ticking = false;
    function edge() { ticking = false; if (header) header.classList.toggle("scrolled", window.scrollY > 4); }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(edge); } }, { passive: true });
    edge();
    // Lets :active press feedback fire on touch-down in iOS Safari.
    document.addEventListener("touchstart", function () {}, { passive: true });
    var btn = document.querySelector(".lang-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        lang = lang === "zh" ? "en" : "zh";
        root.setAttribute("data-lang", lang);
        try { localStorage.setItem("lang", lang); } catch (e) {}
        document.dispatchEvent(new CustomEvent("langchange"));
      });
    }
  });
})();

window.TW = {
  lang: function () { return document.documentElement.getAttribute("data-lang") || "zh"; },
  // pick text by current language
  t: function (zh, en) { return TW.lang() === "en" ? en : zh; },
  money: function (n) {
    if (!isFinite(n)) return "–";
    return "NT$ " + Math.round(n).toLocaleString("en-US");
  },
  num: function (n, digits) {
    if (!isFinite(n)) return "–";
    return Number(n).toLocaleString("en-US", { maximumFractionDigits: digits == null ? 2 : digits });
  },
  val: function (id) {
    var v = parseFloat(String(document.getElementById(id).value).replace(/,/g, ""));
    return isNaN(v) ? NaN : v;
  },
  // run fn now and on any input change / language change
  bind: function (fn) {
    document.addEventListener("input", fn);
    document.addEventListener("change", fn);
    document.addEventListener("langchange", fn);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }
};
