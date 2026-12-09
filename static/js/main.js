/* Jagannath Traders — site script: menu, language translator, gallery lightbox, enquiry form, copy buttons */
(function () {
  var WHATSAPP = "919434111367"; /* fallback; the form carries its own number in data-wa */

  /* mobile menu */
  var menuBtn = document.querySelector(".menu-btn");
  var nav = document.querySelector(".nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* year */
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* ---------- Language translator (Google Translate under a custom searchable picker) ---------- */
  var LANGS = [
    ["en", "English", "English"], ["hi", "Hindi", "हिन्दी"], ["or", "Odia", "ଓଡ଼ିଆ"], ["bn", "Bengali", "বাংলা"],
    ["gu", "Gujarati", "ગુજરાતી"], ["mr", "Marathi", "मराठी"], ["ta", "Tamil", "தமிழ்"], ["te", "Telugu", "తెలుగు"],
    ["kn", "Kannada", "ಕನ್ನಡ"], ["ml", "Malayalam", "മലയാളം"], ["pa", "Punjabi", "ਪੰਜਾਬੀ"], ["ur", "Urdu", "اردو"],
    ["ar", "Arabic", "العربية"], ["zh-CN", "Chinese (Simplified)", "简体中文"], ["zh-TW", "Chinese (Traditional)", "繁體中文"],
    ["ja", "Japanese", "日本語"], ["ko", "Korean", "한국어"], ["vi", "Vietnamese", "Tiếng Việt"], ["th", "Thai", "ไทย"],
    ["id", "Indonesian", "Bahasa Indonesia"], ["ms", "Malay", "Bahasa Melayu"], ["tr", "Turkish", "Türkçe"],
    ["fa", "Persian", "فارسی"], ["he", "Hebrew", "עברית"], ["ru", "Russian", "Русский"], ["uk", "Ukrainian", "Українська"],
    ["de", "German", "Deutsch"], ["fr", "French", "Français"], ["es", "Spanish", "Español"], ["pt", "Portuguese", "Português"],
    ["it", "Italian", "Italiano"], ["nl", "Dutch", "Nederlands"], ["pl", "Polish", "Polski"], ["el", "Greek", "Ελληνικά"],
    ["ro", "Romanian", "Română"], ["sv", "Swedish", "Svenska"], ["ne", "Nepali", "नेपाली"], ["si", "Sinhala", "සිංහල"],
    ["sw", "Swahili", "Kiswahili"], ["am", "Amharic", "አማርኛ"]
  ];

  var gtReady = false, gtFailed = false, pending = null;
  function loadGoogleTranslate() {
    if (window.__gtLoading) return;
    window.__gtLoading = true;
    var holder = document.createElement("div");
    holder.id = "gt_el";
    document.body.appendChild(holder);
    window.googleTranslateElementInit = function () {
      try {
        new google.translate.TranslateElement({ pageLanguage: "en", autoDisplay: false }, "gt_el");
        gtReady = true;
        if (pending) setTimeout(function () { applyLang(pending); }, 400);
      } catch (e) { gtFailed = true; }
    };
    var s = document.createElement("script");
    s.src = "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
    s.async = true;
    s.onerror = function () { gtFailed = true; showNote(); };
    document.head.appendChild(s);
  }

  function setCookie(code) {
    var v = code === "en" ? "" : "/en/" + code;
    try {
      document.cookie = "googtrans=" + v + ";path=/" + (v ? "" : ";expires=Thu, 01 Jan 1970 00:00:00 GMT");
      document.cookie = "googtrans=" + v + ";path=/;domain=" + location.hostname + (v ? "" : ";expires=Thu, 01 Jan 1970 00:00:00 GMT");
    } catch (e) {}
  }

  function applyLang(code) {
    setCookie(code);
    try { localStorage.setItem("jt-lang", code); } catch (e) {}
    var combo = document.querySelector("select.goog-te-combo");
    if (combo) {
      combo.value = code === "en" ? "" : code;
      combo.dispatchEvent(new Event("change"));
      if (code === "en") location.reload();
      return true;
    }
    if (!gtReady) { pending = code; }
    if (gtFailed) showNote();
    return false;
  }

  function showNote() {
    var n = document.querySelector(".lang-note");
    if (n) n.hidden = false;
  }

  var langBtn = document.querySelector(".lang-btn");
  var panel = document.querySelector(".lang-panel");
  if (langBtn && panel) {
    var search = panel.querySelector("input");
    var list = panel.querySelector(".lang-list");
    function render(q) {
      q = (q || "").trim().toLowerCase();
      list.innerHTML = "";
      LANGS.filter(function (l) {
        return !q || l[1].toLowerCase().indexOf(q) > -1 || l[2].toLowerCase().indexOf(q) > -1 || l[0].toLowerCase() === q;
      }).forEach(function (l) {
        var li = document.createElement("li");
        var b = document.createElement("button");
        b.type = "button";
        b.className = "notranslate";
        b.innerHTML = "<span>" + l[2] + "</span><small>" + l[1] + "</small>";
        b.addEventListener("click", function () {
          langBtn.querySelector(".lang-label").textContent = l[1];
          applyLang(l[0]);
          if (!gtFailed) panel.hidden = true;
        });
        li.appendChild(b);
        list.appendChild(li);
      });
      if (!list.children.length) list.innerHTML = '<li class="muted" style="padding:.5rem .6rem">No language found</li>';
    }
    render("");
    search.addEventListener("input", function () { render(search.value); });
    langBtn.addEventListener("click", function () {
      panel.hidden = !panel.hidden;
      langBtn.setAttribute("aria-expanded", panel.hidden ? "false" : "true");
      if (!panel.hidden) { loadGoogleTranslate(); search.value = ""; render(""); search.focus(); }
    });
    document.addEventListener("click", function (e) {
      if (!panel.hidden && !panel.contains(e.target) && !langBtn.contains(e.target)) panel.hidden = true;
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") panel.hidden = true; });
    // restore a previously chosen language
    var saved = null;
    try { saved = localStorage.getItem("jt-lang"); } catch (e) {}
    if (saved && saved !== "en") {
      var found = LANGS.filter(function (l) { return l[0] === saved; })[0];
      if (found) langBtn.querySelector(".lang-label").textContent = found[1];
      loadGoogleTranslate();
      pending = saved;
    }
  }

  /* ---------- Gallery lightbox ---------- */
  var dlg = document.querySelector("dialog.lightbox");
  if (dlg) {
    var dImg = dlg.querySelector("img"), dCap = dlg.querySelector(".cap");
    document.querySelectorAll(".gallery button").forEach(function (b) {
      b.addEventListener("click", function () {
        var img = b.querySelector("img");
        dImg.src = img.src; dImg.alt = img.alt; dCap.textContent = b.querySelector("span").textContent;
        dlg.showModal();
      });
    });
    dlg.querySelector(".close").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
  }

  /* ---------- Copy buttons ---------- */
  document.querySelectorAll("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var text = b.getAttribute("data-copy");
      var done = function () { var t = b.textContent; b.textContent = "Copied"; setTimeout(function () { b.textContent = t; }, 1500); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { selectText(b.previousElementSibling); });
      } else { selectText(b.previousElementSibling); }
    });
  });
  function selectText(el) {
    if (!el) return;
    var r = document.createRange(); r.selectNodeContents(el);
    var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
  }

  /* ---------- Enquiry form → WhatsApp message ---------- */
  var form = document.querySelector("form.enquiry");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var f = new FormData(form);
      var lines = [
        "Hello Jagannath Traders, I would like a quotation.",
        "Name: " + (f.get("name") || ""),
        f.get("company") ? "Company: " + f.get("company") : "",
        "Country / City: " + (f.get("country") || ""),
        "Product: " + (f.get("product") || ""),
        f.get("qty") ? "Quantity: " + f.get("qty") : "",
        f.get("message") ? "Details: " + f.get("message") : ""
      ].filter(Boolean).join("\n");
      var num = (f.get("region") === "intl" ? form.getAttribute("data-wa-intl") : form.getAttribute("data-wa-india")) || form.getAttribute("data-wa") || WHATSAPP;
      var url = "https://wa.me/" + num + "?text=" + encodeURIComponent(lines);
      var out = form.querySelector(".form-result");
      out.hidden = false;
      out.querySelector("a").href = url;
      out.querySelector("pre").textContent = lines;
      out.scrollIntoView({ block: "nearest", behavior: "smooth" });
    });
  }
})();

/* home banner slider */
(function () {
  var bn = document.querySelector(".banner");
  if (!bn) return;
  var track = bn.querySelector(".slides"), slides = bn.querySelectorAll(".slide"), dots = bn.querySelectorAll(".bn-dots button");
  var idx = 0, timer = null;
  function go(i) {
    idx = (i + slides.length) % slides.length;
    track.scrollTo({ left: slides[idx].offsetLeft, behavior: "smooth" });
  }
  function sync() {
    var i = Math.round(track.scrollLeft / track.clientWidth);
    idx = i;
    dots.forEach(function (d, k) { if (k === i) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current"); });
  }
  track.addEventListener("scroll", function () { window.requestAnimationFrame(sync); });
  bn.querySelector(".bn-prev").addEventListener("click", function () { go(idx - 1); restart(); });
  bn.querySelector(".bn-next").addEventListener("click", function () { go(idx + 1); restart(); });
  dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); restart(); }); });
  track.addEventListener("keydown", function (e) {
    if (e.key === "ArrowRight") { e.preventDefault(); go(idx + 1); restart(); }
    if (e.key === "ArrowLeft") { e.preventDefault(); go(idx - 1); restart(); }
  });
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function restart() { if (reduce) return; clearInterval(timer); timer = setInterval(function () { go(idx + 1); }, 5500); }
  bn.addEventListener("mouseenter", function () { clearInterval(timer); });
  bn.addEventListener("mouseleave", restart);
  restart();
})();
