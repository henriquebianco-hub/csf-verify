/* csf-verify report: filters, search, sorting and chart-to-table links.
   Plain JavaScript, no dependencies. The page is complete without it. Text from the analysis
   is only ever read with textContent; nothing is written as HTML. */
(function () {
  "use strict";
  var doc = document;
  doc.documentElement.classList.remove("no-js");
  doc.documentElement.classList.add("js");

  /* Theme button: system setting, light, dark. Not stored, so the file stays self-contained and
     opening it again starts from the system setting. */
  var themeButton = doc.getElementById("theme-toggle");
  if (themeButton) {
    var themes = ["system", "light", "dark"];
    var themeIndex = 0;
    themeButton.addEventListener("click", function () {
      themeIndex = (themeIndex + 1) % themes.length;
      if (themes[themeIndex] === "system") {
        doc.documentElement.removeAttribute("data-theme");
      } else {
        doc.documentElement.setAttribute("data-theme", themes[themeIndex]);
      }
      themeButton.textContent = "Theme: " + themes[themeIndex];
    });
  }

  var form = doc.getElementById("controls");
  var table = doc.getElementById("findings-table");
  if (!form || !table) { return; }
  var tbody = table.tBodies[0];
  var rows = Array.prototype.slice.call(tbody.rows);
  var total = rows.length;
  var count = doc.getElementById("count");
  var search = doc.getElementById("f-search");
  var selects = Array.prototype.slice.call(form.querySelectorAll("select[data-key]"));
  var details = {};
  Array.prototype.forEach.call(doc.querySelectorAll("article.finding"), function (a) {
    details[a.getAttribute("data-id")] = a;
  });
  Array.prototype.forEach.call(doc.querySelectorAll(".js-only"), function (el) {
    el.hidden = false;
  });

  function plural(n) { return n === 1 ? "finding" : "findings"; }

  /* Large reports (R14): read each row's attributes and search text once, and touch the DOM
     only for rows whose state changes. */
  var items = rows.map(function (tr) {
    var id = tr.getAttribute("data-id");
    return { tr: tr, detail: details[id] || null, data: tr.dataset, text: null, hidden: false };
  });
  function searchText(item) {
    if (item.text === null) {
      item.text = (item.tr.textContent + " " +
        (item.detail ? item.detail.textContent : "")).toLowerCase();
    }
    return item.text;
  }

  function apply() {
    var query = search.value.trim().toLowerCase();
    var wanted = selects.filter(function (s) { return s.value; }).map(function (s) {
      return { key: s.getAttribute("data-key"), value: s.value };
    });
    var shown = 0;
    items.forEach(function (item) {
      var ok = wanted.every(function (w) { return item.data[w.key] === w.value; });
      if (ok && query) { ok = searchText(item).indexOf(query) !== -1; }
      if (item.hidden === ok) {
        item.hidden = !ok;
        item.tr.classList.toggle("is-filtered", !ok);
        if (item.detail) { item.detail.classList.toggle("is-filtered", !ok); }
      }
      if (ok) { shown += 1; }
    });
    count.textContent = shown === total
      ? "Showing all " + total + " " + plural(total)
      : "Showing " + shown + " of " + total + " " + plural(total);
  }

  selects.forEach(function (s) { s.addEventListener("change", apply); });
  var pending = null;
  search.addEventListener("input", function () {
    if (total <= 1000) { apply(); return; }
    clearTimeout(pending);  /* debounce typing in large reports */
    pending = setTimeout(apply, 120);
  });
  form.addEventListener("submit", function (e) { e.preventDefault(); });
  form.addEventListener("reset", function () { setTimeout(apply, 0); });

  /* Sorting: each header becomes a button; aria-sort tells assistive technology the state. */
  var headers = Array.prototype.slice.call(table.tHead.rows[0].cells);
  headers.forEach(function (th, index) {
    var button = doc.createElement("button");
    button.type = "button";
    button.className = "sort";
    button.textContent = th.textContent;
    th.textContent = "";
    th.appendChild(button);
    button.addEventListener("click", function () {
      var dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
      headers.forEach(function (h) { h.removeAttribute("aria-sort"); });
      th.setAttribute("aria-sort", dir);
      var kind = th.getAttribute("data-sort");
      var keyed = rows.map(function (tr) {
        var key;
        if (kind === "num" || kind === "order") { key = Number(tr.getAttribute("data-order")); }
        else if (kind === "sev") { key = Number(tr.getAttribute("data-sev")); }
        else { key = tr.cells[index].textContent.trim().toLowerCase(); }
        return { tr: tr, key: key, order: Number(tr.getAttribute("data-order")) };
      });
      keyed.sort(function (a, b) {
        var c = a.key < b.key ? -1 : a.key > b.key ? 1 : 0;
        if (dir === "descending") { c = -c; }
        return c || a.order - b.order;
      });
      keyed.forEach(function (k) { tbody.appendChild(k.tr); });
    });
  });

  /* Charts: bars and map cells become buttons that filter the table. */
  function filterTo(key, value) {
    form.reset();
    selects.forEach(function (s) { s.value = ""; });
    search.value = "";
    var select = form.querySelector('select[data-key="' + key + '"]');
    if (select) { select.value = value; }
    apply();
    doc.getElementById("findings").scrollIntoView();
    count.focus();
  }
  count.setAttribute("tabindex", "-1");
  Array.prototype.forEach.call(doc.querySelectorAll(".chart [data-filter-key]"), function (el) {
    el.setAttribute("role", "button");
    el.setAttribute("tabindex", "0");
    function go() { filterTo(el.getAttribute("data-filter-key"), el.getAttribute("data-filter-value")); }
    el.addEventListener("click", go);
    el.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); }
    });
  });

  /* Stable links: #finding-<id> opens that finding, clearing filters that hide it. */
  var current = null;
  function openFromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (id.indexOf("finding-") !== 0) { return; }
    var el = doc.getElementById(id);
    if (!el) { return; }
    if (el.classList.contains("is-filtered")) {
      form.reset();
      selects.forEach(function (s) { s.value = ""; });
      search.value = "";
      apply();
    }
    if (current) { current.classList.remove("is-current"); }
    current = el;
    el.classList.add("is-current");
    el.scrollIntoView();
    el.focus();
  }
  window.addEventListener("hashchange", openFromHash);
  apply();
  openFromHash();
})();
