/* Founders Archive */
(function () {
  "use strict";

  var APP_VERSION = 1;
  var THEME_KEY = "fa-theme";
  var STOP = new Set(
    "a an the of to and in for on with at by from as is was be or that this it its are were been being have has had do does did not no nor but if then so than into over after before between through during without within under about against among each every other more most such own same both few many much very can will just also only once here there when where why how what which who whom whose any all shall may must upon their them they our we you his her him she he".split(" ")
  );
  var MONTHS = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var KIND_LABEL = {
    charter: "Charters",
    federalist: "Federalist",
    antifederalist: "Anti-Federalist",
    convention: "Convention",
    amendment: "Amendments",
  };
  var KIND_ORDER = ["charter", "federalist", "antifederalist", "convention", "amendment"];

  var state = {
    docs: [],
    byId: {},
    faq: [],
    thenNow: [],
    glossary: [],
    who: null,
    fuse: null,
    query: "",
    kinds: new Set(),
    theme: document.documentElement.getAttribute("data-theme") || "dark",
    mode: "list",
    focus: null,
    compare: null,
  };

  var main = document.getElementById("main");
  var banner = document.getElementById("banner");
  var search = document.getElementById("search");
  var filtersEl = document.getElementById("filters");
  var listTools = document.getElementById("list-tools");

  function stem(w) {
    w = w.toLowerCase();
    if (w.length <= 3) return w;
    w = w.replace(/'s$/, "");
    w = w.replace(/ies$/, "y");
    if (w.endsWith("sses")) w = w.slice(0, -2);
    else if (w.endsWith("s") && !w.endsWith("ss")) w = w.slice(0, -1);
    w = w.replace(/(ing|ed|ly)$/, "");
    w = w.replace(/tion$/, "t");
    return w || w.toLowerCase();
  }

  function tokens(s) {
    return String(s || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, " ")
      .split(" ")
      .filter(function (t) {
        return t && t.length > 1 && !STOP.has(t);
      })
      .map(stem);
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function prettyDate(iso) {
    if (!iso) return "";
    var p = iso.split("-");
    var m = MONTHS[+p[1]] || p[1];
    return m + " " + Number(p[2]) + ", " + p[0];
  }

  function groupLabel(key) {
    if (key.length === 7) {
      var p = key.split("-");
      return (MONTHS[+p[1]] || p[1]) + " " + p[0];
    }
    return key;
  }

  function showBanner(msg) {
    banner.hidden = !msg;
    banner.textContent = msg || "";
  }

  function setTheme(next) {
    state.theme = next;
    document.documentElement.setAttribute("data-theme", next);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", next === "light" ? "#e8eaed" : "#121518");
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch (e) {}
    var btn = document.getElementById("btn-theme");
    if (btn) btn.textContent = next === "dark" ? "L" : "D";
  }

  function parseHash() {
    var raw = (location.hash || "").replace(/^#/, "");
    if (raw.charAt(0) === "/") raw = raw.slice(1);
    var parts = raw.split("/").filter(Boolean);
    var mode = parts[0] || "list";
    var rest = parts.slice(1).join("/");
    if (mode === "compare") {
      var ids = rest.split("+").filter(Boolean);
      return { mode: "compare", compare: ids.slice(0, 2), focus: null };
    }
    if (mode === "doc") return { mode: "list", focus: rest, compare: null };
    if (["list", "faq", "then", "who", "glossary"].indexOf(mode) < 0) {
      return { mode: "list", focus: null, compare: null };
    }
    return { mode: mode, focus: rest || null, compare: null };
  }

  function writeHash() {
    var h = state.mode;
    if (state.mode === "compare" && state.compare && state.compare.length) {
      h = "compare/" + state.compare.join("+");
    } else if (state.mode === "list" && state.focus) {
      h = "doc/" + state.focus;
    } else if (state.focus && state.mode !== "list") {
      h = state.mode + "/" + state.focus;
    }
    var next = "#" + h;
    if (location.hash !== next) history.replaceState(null, "", next);
  }

  function applyHash() {
    var p = parseHash();
    state.mode = p.mode;
    state.focus = p.focus;
    state.compare = p.compare;
    render();
  }

  function filteredDocs() {
    var list = state.docs;
    if (state.kinds.size) {
      list = list.filter(function (d) {
        return state.kinds.has(d.kind);
      });
    }
    var q = tokens(state.query).join(" ");
    if (q && state.fuse) {
      list = state.fuse.search(q).map(function (r) {
        return r.item;
      });
      if (state.kinds.size) {
        list = list.filter(function (d) {
          return state.kinds.has(d.kind);
        });
      }
    } else if (state.query && !q) {
      var raw = state.query.toLowerCase();
      list = list.filter(function (d) {
        return (
          (d.title || "").toLowerCase().indexOf(raw) >= 0 ||
          (d.author || "").toLowerCase().indexOf(raw) >= 0
        );
      });
    }
    return list;
  }

  function groupDocs(docs) {
    var byYear = {};
    docs.forEach(function (d) {
      var y = (d.date || "").slice(0, 4) || "undated";
      (byYear[y] || (byYear[y] = [])).push(d);
    });
    var years = Object.keys(byYear).sort();
    var blocks = [];
    years.forEach(function (y) {
      var list = byYear[y];
      if (y !== "undated" && list.length > 8) {
        var byMonth = {};
        list.forEach(function (d) {
          var m = d.date.slice(0, 7);
          (byMonth[m] || (byMonth[m] = [])).push(d);
        });
        Object.keys(byMonth)
          .sort()
          .forEach(function (m) {
            blocks.push({ key: m, label: groupLabel(m), docs: byMonth[m] });
          });
      } else {
        blocks.push({ key: y, label: y === "undated" ? "Undated" : y, docs: list });
      }
    });
    return blocks;
  }

  function kindChipBar() {
    var present = {};
    state.docs.forEach(function (d) {
      present[d.kind] = (present[d.kind] || 0) + 1;
    });
    filtersEl.hidden = false;
    filtersEl.innerHTML = KIND_ORDER.filter(function (k) {
      return present[k];
    })
      .map(function (k) {
        var on = !state.kinds.size || state.kinds.has(k);
        return (
          '<button type="button" class="chip" data-kind="' +
          k +
          '" aria-pressed="' +
          (state.kinds.has(k) ? "true" : "false") +
          '">' +
          esc(KIND_LABEL[k] || k) +
          " " +
          present[k] +
          "</button>"
        );
      })
      .join("");
  }

  function cardHtml(d, open) {
    var mark = d.disputed ? '<span class="mark">disputed</span>' : "";
    var kicker =
      '<div class="card-kicker"><span>' +
      esc(prettyDate(d.date)) +
      "</span><span>" +
      esc(d.author || "") +
      "</span></div>";
    var sub = d.subtitle
      ? '<p class="card-sum">' + esc(d.subtitle) + "</p>"
      : '<p class="card-sum">' + esc(d.summary || "") + "</p>";
    return (
      '<details class="card" data-id="' +
      esc(d.id) +
      '"' +
      (open ? " open" : "") +
      "><summary>" +
      kicker +
      '<p class="card-title">' +
      esc(d.title) +
      mark +
      "</p>" +
      sub +
      '</summary><div class="card-body" data-body></div></details>'
    );
  }

  function fillBody(details, d) {
    var body = details.querySelector("[data-body]");
    if (!body || body.dataset.ready) return;
    body.dataset.ready = "1";
    var src =
      '<p class="source-line">' +
      esc(d.source || "") +
      (d.sourceUrl
        ? ' · <a href="' + esc(d.sourceUrl) + '" target="_blank" rel="noopener">original</a>'
        : "") +
      (d.disputed ? " · authorship disputed" : "") +
      "</p>";
    if (d.kind === "convention" && d.sources && d.sources.length > 1) {
      var tabs = d.sources
        .map(function (s, i) {
          return (
            '<button type="button" class="mode" data-src="' +
            i +
            '" aria-pressed="' +
            (i === 0 ? "true" : "false") +
            '">' +
            esc(s.author) +
            "</button>"
          );
        })
        .join("");
      var panes = d.sources
        .map(function (s, i) {
          return (
            '<div class="doc-text" data-pane="' +
            i +
            '" ' +
            (i ? "hidden" : "") +
            ">" +
            esc(s.text) +
            "</div>"
          );
        })
        .join("");
      body.innerHTML = src + '<div class="tabs">' + tabs + "</div>" + panes;
      body.querySelectorAll("[data-src]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var i = btn.getAttribute("data-src");
          body.querySelectorAll("[data-src]").forEach(function (b) {
            b.setAttribute("aria-pressed", b === btn ? "true" : "false");
          });
          body.querySelectorAll("[data-pane]").forEach(function (p) {
            p.hidden = p.getAttribute("data-pane") !== i;
          });
        });
      });
      return;
    }
    body.innerHTML = src + '<div class="doc-text">' + esc(d.text || d.summary || "") + "</div>";
  }

  function renderList() {
    listTools.hidden = false;
    kindChipBar();
    var docs = filteredDocs();
    if (!docs.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    var html = "";
    groupDocs(docs).forEach(function (g) {
      html += '<h2 class="group-h">' + esc(g.label) + "</h2>";
      g.docs.forEach(function (d) {
        html += cardHtml(d, state.focus === d.id);
      });
    });
    main.innerHTML = html;
    main.querySelectorAll("details.card").forEach(function (el) {
      var id = el.getAttribute("data-id");
      var d = state.byId[id];
      if (el.open) fillBody(el, d);
      el.addEventListener("toggle", function () {
        if (el.open) {
          fillBody(el, d);
          state.focus = id;
          writeHash();
        } else if (state.focus === id) {
          state.focus = null;
          writeHash();
        }
      });
    });
    if (state.focus) {
      var openEl = main.querySelector('details[data-id="' + CSS.escape(state.focus) + '"]');
      if (openEl) openEl.scrollIntoView({ block: "start" });
    }
  }

  function renderFaq() {
    listTools.hidden = true;
    filtersEl.hidden = true;
    var html = '<p class="lede">Common questions, each paired with two readings.</p>';
    state.faq.forEach(function (item) {
      var open = state.focus === item.id;
      html +=
        '<details class="card" data-faq="' +
        esc(item.id) +
        '"' +
        (open ? " open" : "") +
        "><summary><p class=\"card-title\">" +
        esc(item.q) +
        '</p></summary><div class="card-body"><p>' +
        esc(item.a) +
        '</p><p class="source-line"><a href="#compare/' +
        esc(item.left) +
        "+" +
        esc(item.right) +
        '">Read them side by side</a></p></div></details>';
    });
    main.innerHTML = html;
  }

  function renderThen() {
    listTools.hidden = true;
    filtersEl.hidden = true;
    var html =
      '<p class="lede">A clause as written, beside a later famous case. Pairing, not a verdict.</p>';
    state.thenNow.forEach(function (item) {
      var open = state.focus === item.id;
      html +=
        '<details class="card" data-then="' +
        esc(item.id) +
        '"' +
        (open ? " open" : "") +
        "><summary><div class=\"card-kicker\"><span>" +
        esc(String(item.year)) +
        "</span><span>" +
        esc(item.cite) +
        '</span></div><p class="card-title">' +
        esc(item.case) +
        '</p><p class="card-sum">' +
        esc(item.clauseLabel) +
        '</p></summary><div class="card-body"><div class="pair"><div class="then"><span class="lbl">Then</span>' +
        esc(item.then) +
        '</div><div class="now"><span class="lbl">Now</span>' +
        esc(item.now) +
        "</div></div></div></details>";
    });
    main.innerHTML = html;
  }

  function renderWho() {
    listTools.hidden = true;
    filtersEl.hidden = true;
    var w = state.who || {};
    var rows = (w.delegates || [])
      .map(function (d) {
        return (
          "<tr><td>" +
          esc(d.name) +
          "</td><td>" +
          esc(d.state) +
          "</td><td>" +
          (d.signed ? "signed" : "did not sign") +
          "</td></tr>"
        );
      })
      .join("");
    var rats = (w.ratifications || [])
      .map(function (r) {
        return (
          "<tr><td>" +
          esc(r.state) +
          "</td><td>" +
          esc(prettyDate(r.date)) +
          "</td><td>" +
          esc(r.vote) +
          "</td><td>" +
          esc(r.note) +
          "</td></tr>"
        );
      })
      .join("");
    main.innerHTML =
      '<h2 class="block">Who wrote The Federalist</h2><p class="lede">' +
      esc(w.authorshipNote || "") +
      "</p>" +
      '<h2 class="block">Convention attendance</h2><p class="lede">Twelve states sent 55 men. Rhode Island sent no one. Thirty-nine signed on September 17.</p>' +
      '<table class="who-table"><thead><tr><th>Delegate</th><th>State</th><th></th></tr></thead><tbody>' +
      rows +
      "</tbody></table>" +
      '<h2 class="block">State ratification</h2>' +
      '<table class="who-table"><thead><tr><th>State</th><th>Date</th><th>Vote</th><th></th></tr></thead><tbody>' +
      rats +
      "</tbody></table>";
  }

  function renderGlossary() {
    listTools.hidden = false;
    filtersEl.hidden = true;
    var q = state.query.toLowerCase().trim();
    var items = state.glossary.filter(function (g) {
      if (!q) return true;
      return (
        g.term.toLowerCase().indexOf(q) >= 0 ||
        g.def.toLowerCase().indexOf(q) >= 0
      );
    });
    if (!items.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    main.innerHTML = items
      .map(function (g) {
        return (
          '<details class="card"><summary><p class="card-title">' +
          esc(g.term) +
          '</p></summary><div class="card-body"><p>' +
          esc(g.def) +
          "</p></div></details>"
        );
      })
      .join("");
  }

  function renderCompare() {
    listTools.hidden = true;
    filtersEl.hidden = true;
    var ids = state.compare || [];
    var cols = ids
      .map(function (id) {
        var d = state.byId[id];
        if (!d) return '<div class="compare-col"><p>Missing ' + esc(id) + "</p></div>";
        var body = d.text || "";
        if (d.sources && d.sources[0]) body = d.sources[0].text;
        return (
          '<article class="compare-col"><h2>' +
          esc(d.title) +
          "</h2><p class=\"source-line\">" +
          esc(d.author || "") +
          " · " +
          esc(prettyDate(d.date)) +
          '</p><div class="doc-text">' +
          esc(body) +
          "</div></article>"
        );
      })
      .join("");
    main.innerHTML =
      '<p class="lede"><a href="#faq">Back to FAQ</a></p><div class="compare">' +
      cols +
      "</div>";
  }

  function syncModes() {
    document.querySelectorAll(".mode[data-mode]").forEach(function (btn) {
      var m = btn.getAttribute("data-mode");
      var on = m === state.mode || (state.mode === "compare" && m === "faq");
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function render() {
    syncModes();
    if (state.mode === "list") renderList();
    else if (state.mode === "faq") renderFaq();
    else if (state.mode === "then") renderThen();
    else if (state.mode === "who") renderWho();
    else if (state.mode === "glossary") renderGlossary();
    else if (state.mode === "compare") renderCompare();
  }

  function buildFuse() {
    if (typeof Fuse === "undefined") return;
    state.fuse = new Fuse(state.docs, {
      keys: [
        { name: "title", weight: 2 },
        { name: "author", weight: 1.4 },
        { name: "summary", weight: 1.2 },
        { name: "search", weight: 1 },
        { name: "subtitle", weight: 1 },
      ],
      ignoreLocation: true,
      threshold: 0.36,
      minMatchCharLength: 3,
      includeScore: false,
    });
  }

  function json(path) {
    return fetch(path).then(function (res) {
      if (!res.ok) throw new Error(path + " " + res.status);
      return res.json();
    });
  }

  document.querySelectorAll(".mode[data-mode]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      state.mode = btn.getAttribute("data-mode");
      state.focus = null;
      state.compare = null;
      writeHash();
      render();
      window.scrollTo(0, 0);
    });
  });

  document.getElementById("btn-theme").addEventListener("click", function () {
    setTheme(state.theme === "dark" ? "light" : "dark");
  });

  filtersEl.addEventListener("click", function (ev) {
    var btn = ev.target.closest("[data-kind]");
    if (!btn) return;
    var k = btn.getAttribute("data-kind");
    if (state.kinds.has(k)) state.kinds.delete(k);
    else state.kinds.add(k);
    render();
  });

  var searchTimer = 0;
  search.addEventListener("input", function () {
    state.query = search.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(render, 80);
  });

  window.addEventListener("hashchange", applyHash);
  setTheme(state.theme);

  Promise.all([
    json("data/documents.json"),
    json("data/faq.json"),
    json("data/then-now.json"),
    json("data/glossary.json"),
    json("data/who.json"),
  ])
    .then(function (pack) {
      state.docs = pack[0].documents || [];
      state.docs.forEach(function (d) {
        state.byId[d.id] = d;
      });
      state.faq = pack[1].items || [];
      state.thenNow = pack[2].items || [];
      state.glossary = pack[3].items || [];
      state.who = pack[4];
      buildFuse();
      var n = pack[0].meta && pack[0].meta.n;
      document.getElementById("ver").textContent = "v" + APP_VERSION + (n ? " · " + n + " documents" : "");
      applyHash();
      if (!state.docs.length) showBanner("The bake has not landed any documents yet.");
    })
    .catch(function (err) {
      showBanner("Could not load the archive.");
      console.error(err);
    });

  if (!/^(localhost|127\.0\.0\.1|\d+\.\d+\.\d+\.\d+)$/.test(location.hostname || "")) {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("sw.js").catch(function () {});
    }
  }
})();
