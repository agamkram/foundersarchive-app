/* Founders Archive */
(function () {
  "use strict";

  var THEME_KEY = "fa-theme";
  var STOP = new Set(
    "a an the of to and in for on with at by from as is was be or that this it its are were been being have has had do does did not no nor but if then so than into over after before between through during without within under about against among each every other more most such own same both few many much very can will just also only once here there when where why how what which who whom whose any all shall may must upon their them they our we you his her him she he".split(" ")
  );
  var MONTHS = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var GROUP_LABEL = {
    before: "Before the Constitution",
    constitution: "The Constitution",
    convention: "Philadelphia Convention",
    federalist: "The Federalist",
    antifederalist: "The Anti-Federalist",
    ratification: "Ratification",
    amendments: "Amendments",
    after: "After ratification",
  };
  var GROUP_ORDER = [
    "before",
    "constitution",
    "convention",
    "federalist",
    "antifederalist",
    "ratification",
    "amendments",
    "after",
  ];
  var ANTI_SERIES_ORDER = [
    "Brutus",
    "Federal Farmer",
    "Cato",
    "Centinel",
    "Agrippa",
    "John DeWitt",
    "Delegates who objected",
  ];

  var state = {
    docs: [],
    byId: {},
    meta: null,
    originals: null,
    flags: null,
    faq: [],
    thenNow: [],
    glossary: [],
    who: null,
    fuse: null,
    query: "",
    theme: document.documentElement.getAttribute("data-theme") || "light",
    mode: "list",
    focus: null,
    compare: null,
  };

  var main = document.getElementById("main");
  var wrap = document.getElementById("wrap");
  var banner = document.getElementById("banner");
  var search = document.getElementById("search");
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

  var MONTHS_SHORT = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  function prettyDate(iso) {
    if (!iso) return "";
    var p = iso.split("-");
    var m = MONTHS[+p[1]] || p[1];
    return m + " " + Number(p[2]) + ", " + p[0];
  }

  function dateHtml(iso, label) {
    if (label != null) {
      return '<span class="row-date">' + esc(label) + "</span>";
    }
    if (!iso) return '<span class="row-date"></span>';
    var p = iso.split("-");
    var day = (MONTHS_SHORT[+p[1]] || p[1]) + " " + Number(p[2]);
    return (
      '<span class="row-date"><span class="d">' +
      esc(day) +
      '</span><span class="y">' +
      esc(p[0]) +
      "</span></span>"
    );
  }

  function docGroup(d) {
    if (d.group && GROUP_LABEL[d.group]) return d.group;
    if (d.kind === "federalist") return "federalist";
    if (d.kind === "antifederalist") return "antifederalist";
    if (d.kind === "amendment") return "amendments";
    if (d.kind === "convention" || d.kind === "plan") return "convention";
    if (d.kind === "ratification") return "ratification";
    if (d.kind === "address") return "after";
    if (d.kind === "charter") return d.id === "constitution" ? "constitution" : "before";
    return "before";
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
    if (btn) btn.textContent = next === "dark" ? "Light" : "Dark";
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
    if (["list", "originals", "flags", "faq", "then", "who", "glossary"].indexOf(mode) < 0) {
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

  function goHome() {
    state.mode = "list";
    state.focus = null;
    state.compare = null;
    state.query = "";
    search.value = "";
    writeHash();
    render();
    window.scrollTo(0, 0);
  }

  function applyHash() {
    var p = parseHash();
    if (p.mode !== state.mode) {
      state.query = "";
      search.value = "";
    }
    state.mode = p.mode;
    state.focus = p.focus;
    state.compare = p.compare;
    render();
    if (p.mode !== "list" || !p.focus) window.scrollTo(0, 0);
  }

  function filteredDocs() {
    var list = state.docs;
    var q = tokens(state.query).join(" ");
    if (q && state.fuse) {
      list = state.fuse.search(q).map(function (r) {
        return r.item;
      });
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

  function byGroup(docs, group) {
    return docs.filter(function (d) {
      return docGroup(d) === group;
    });
  }

  function formatText(raw) {
    var t = String(raw || "").replace(/\r\n/g, "\n").replace(/\r/g, "\n").trim();
    if (!t) return "";
    var blocks = t.split(/\n{2,}/).map(function (block) {
      return block.split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
    }).filter(function (lines) { return lines.length; });
    var html = [];
    var shortRun = [];
    function flushShort() {
      if (!shortRun.length) return;
      html.push("<p>" + shortRun.map(esc).join("<br>") + "</p>");
      shortRun = [];
    }
    blocks.forEach(function (lines) {
      var isName = lines.length === 1 && lines[0].length < 48;
      if (isName) {
        shortRun.push(lines[0]);
        return;
      }
      flushShort();
      var short = 0;
      lines.forEach(function (l) {
        if (l.length < 90) short += 1;
      });
      var inner =
        lines.length > 1 && short >= lines.length * 0.55
          ? lines.map(esc).join("<br>")
          : esc(lines.join(" "));
      html.push("<p>" + inner + "</p>");
    });
    flushShort();
    return html.join("");
  }

  function rowHtml(d, open, opts) {
    opts = opts || {};
    var mark = d.disputed ? '<span class="mark">disputed</span>' : "";
    var title = opts.title || d.title;
    var lede = d.summary || "";
    return (
      '<details class="row" data-id="' +
      esc(d.id) +
      '"' +
      (open ? " open" : "") +
      "><summary>" +
      dateHtml(d.date, opts.date) +
      '<div class="row-main"><span class="row-title">' +
      esc(title) +
      mark +
      "</span>" +
      (lede ? '<p class="row-lede">' + esc(lede) + "</p>" : "") +
      '</div></summary><div class="row-body" data-body></div></details>'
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
            '<button type="button" class="tab" data-src="' +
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
            formatText(s.text) +
            "</div>"
          );
        })
        .join("");
      body.innerHTML = '<div class="tabs">' + tabs + "</div>" + panes + src;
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
    body.innerHTML = '<div class="doc-text">' + formatText(docText(d) || d.summary || "") + "</div>" + src;
  }

  function docText(d) {
    if (d.text) return d.text;
    if (d.sources && d.sources[0]) return d.sources[0].text || "";
    return "";
  }

  function bindRows(root) {
    root.querySelectorAll("details.row").forEach(function (el) {
      var id = el.getAttribute("data-id");
      var d = state.byId[id];
      if (!d) return;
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
  }

  function packHtml(packId, title, lede, yearLabel, rowsHtml, openPack) {
    return (
      '<details class="pack" data-pack="' +
      esc(packId) +
      '"' +
      (openPack ? " open" : "") +
      "><summary>" +
      dateHtml(null, yearLabel) +
      '<div class="row-main">' +
      '<span class="row-title">' +
      esc(title) +
      "</span>" +
      (lede ? '<p class="row-lede">' + esc(lede) + "</p>" : "") +
      '</div></summary><div class="pack-body">' +
      rowsHtml +
      "</div></details>"
    );
  }

  function rowsFor(docs, focusId, titleFn) {
    return docs
      .map(function (d) {
        return rowHtml(d, focusId === d.id, titleFn ? { title: titleFn(d) } : undefined);
      })
      .join("");
  }

  function hasFocus(docs, focusId) {
    return docs.some(function (d) {
      return d.id === focusId;
    });
  }

  function renderSeriesPacks(slice, seriesOrder, focusId, searching, forceOpen) {
    var bySeries = {};
    slice.forEach(function (d) {
      var key = d.series || "Other";
      if (!bySeries[key]) bySeries[key] = [];
      bySeries[key].push(d);
    });
    var keys = seriesOrder.filter(function (k) {
      return bySeries[k] && bySeries[k].length;
    });
    Object.keys(bySeries).forEach(function (k) {
      if (keys.indexOf(k) < 0) keys.push(k);
    });
    if (searching) {
      return keys
        .map(function (k) {
          return (
            '<h3 class="series-h">' +
            esc(k) +
            "</h3>" +
            rowsFor(bySeries[k], focusId)
          );
        })
        .join("");
    }
    return keys
      .map(function (k) {
        var items = bySeries[k];
        return packHtml(
          "series-" + k,
          k,
          items.length + (items.length === 1 ? " document" : " documents"),
          items[0] && items[0].date ? items[0].date.slice(0, 4) : "",
          rowsFor(items, focusId),
          forceOpen || hasFocus(items, focusId)
        );
      })
      .join("");
  }

  function renderList() {
    listTools.hidden = false;
    setSearchPlaceholder("list");
    var docs = filteredDocs();
    if (!docs.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    var searching = !!(state.query && state.query.trim());
    var forceAll = searching && docs.length < 40;
    var html = "";
    var order = (state.meta && state.meta.groups) || GROUP_ORDER;
    var labels = (state.meta && state.meta.groupLabels) || GROUP_LABEL;
    var antiOrder = (state.meta && state.meta.antiSeries) || ANTI_SERIES_ORDER;

    order.forEach(function (g) {
      var slice = byGroup(docs, g);
      if (!slice.length) return;
      html += '<h2 class="group-h">' + esc(labels[g] || GROUP_LABEL[g] || g) + "</h2>";

      if (g === "convention") {
        var plans = slice.filter(function (d) {
          return d.kind === "plan";
        });
        var days = slice.filter(function (d) {
          return d.kind !== "plan";
        });
        if (plans.length) html += rowsFor(plans, state.focus);
        if (days.length) {
          if (searching) {
            html += rowsFor(days, state.focus, function (d) {
              return d.title;
            });
          } else {
            html += packHtml(
              "convention-days",
              "Sitting days",
              "Madison’s notes, stacked with Yates and Hamilton when they wrote. " +
                days.length +
                " days.",
              "1787",
              rowsFor(days, state.focus, function (d) {
                return d.author || "Notes";
              }),
              forceAll || hasFocus(days, state.focus)
            );
          }
        }
        return;
      }

      if (g === "federalist") {
        if (searching) {
          html += rowsFor(slice, state.focus);
        } else {
          html += packHtml(
            "federalist",
            "The Federalist Papers",
            "Hamilton, Madison, and Jay as Publius — all " + slice.length + " essays.",
            "1787–88",
            rowsFor(slice, state.focus),
            forceAll || hasFocus(slice, state.focus)
          );
        }
        return;
      }

      if (g === "antifederalist") {
        html += renderSeriesPacks(slice, antiOrder, state.focus, searching, forceAll);
        return;
      }

      if (g === "ratification") {
        html += renderSeriesPacks(
          slice,
          ["Debate", "State ratifications"],
          state.focus,
          searching,
          forceAll
        );
        return;
      }

      slice.forEach(function (d) {
        html += rowHtml(d, state.focus === d.id);
      });
    });
    main.innerHTML = html;
    bindRows(main);
    if (state.focus) {
      var openEl = main.querySelector('details[data-id="' + CSS.escape(state.focus) + '"]');
      if (openEl) openEl.scrollIntoView({ block: "start" });
    }
  }

  function textMatch(q, parts) {
    if (!q) return true;
    return parts.join(" ").toLowerCase().indexOf(q) >= 0;
  }

  function setSearchPlaceholder(mode) {
    if (mode === "glossary") search.placeholder = "Search terms…";
    else if (mode === "who") search.placeholder = "Search people, pen names, states…";
    else if (mode === "faq") search.placeholder = "Search questions…";
    else if (mode === "then") search.placeholder = "Search cases…";
    else if (mode === "originals") search.placeholder = "Search scans…";
    else if (mode === "flags") search.placeholder = "Search flags…";
    else search.placeholder = "Search the texts…";
  }

  function renderFaq() {
    listTools.hidden = false;
    setSearchPlaceholder("faq");
    var q = state.query.toLowerCase().trim();
    var items = state.faq.filter(function (item) {
      return textMatch(q, [item.q, item.a, item.left, item.right]);
    });
    if (!items.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    var html = '<p class="lede">Common questions, each paired with two readings.</p>';
    items.forEach(function (item) {
      var open = state.focus === item.id;
      html +=
        '<details class="row" data-faq="' +
        esc(item.id) +
        '"' +
        (open ? " open" : "") +
        '><summary><span class="row-title">' +
        esc(item.q) +
        '</span></summary><div class="row-body"><p>' +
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
    listTools.hidden = false;
    setSearchPlaceholder("then");
    var q = state.query.toLowerCase().trim();
    var items = state.thenNow.filter(function (item) {
      return textMatch(q, [
        item.case,
        item.clauseLabel,
        item.cite,
        String(item.year || ""),
        item.then,
        item.now,
      ]);
    });
    if (!items.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    var html = '<p class="lede">A clause as written, beside a later famous case.</p>';
    items.forEach(function (item) {
      var open = state.focus === item.id;
      html +=
        '<details class="row" data-then="' +
        esc(item.id) +
        '"' +
        (open ? " open" : "") +
        "><summary>" +
        dateHtml(null, String(item.year)) +
        '<div class="row-main"><span class="row-title">' +
        esc(item.case) +
        '</span><p class="row-lede">' +
        esc(item.clauseLabel) +
        " · " +
        esc(item.cite) +
        '</p></div></summary><div class="row-body"><div class="pair"><div class="then"><span class="lbl">Then</span>' +
        esc(item.then) +
        '</div><div class="now"><span class="lbl">Now</span>' +
        esc(item.now) +
        "</div></div></div></details>";
    });
    main.innerHTML = html;
  }

  function whoMatch(q, parts) {
    return textMatch(q, parts);
  }

  function whoDocLink(id, label) {
    if (!id) return esc(label || "");
    return '<a href="#doc/' + esc(id) + '">' + esc(label || id) + "</a>";
  }

  function whoPaperLinks(nums, disputed) {
    var mark = {};
    (disputed || []).forEach(function (n) {
      mark[n] = true;
    });
    return (nums || [])
      .map(function (n) {
        var tip = mark[n] ? ' class="who-disputed" title="Disputed authorship"' : "";
        return (
          '<a href="#doc/federalist-' +
          esc(String(n)) +
          '"' +
          tip +
          ">" +
          esc(String(n)) +
          "</a>"
        );
      })
      .join(" ");
  }

  function whoStatusLabel(status) {
    if (status === "refused") return "Refused";
    if (status === "left") return "Left early";
    return "Signed";
  }

  function renderWho() {
    listTools.hidden = false;
    setSearchPlaceholder("who");
    var w = state.who || {};
    var q = state.query.toLowerCase().trim();
    var sections = [];
    function section(head, body) {
      if (body) sections.push(head + body);
    }

    var fedCards = (w.federalistAuthors || [])
      .filter(function (a) {
        return whoMatch(q, [a.name, a.pen, a.note, (a.papers || []).join(" ")]);
      })
      .map(function (a) {
        return (
          '<article class="who-card">' +
          "<h3>" +
          esc(a.name) +
          ' <span class="who-pen">as ' +
          esc(a.pen) +
          "</span></h3><p class=\"who-note\">" +
          esc(a.note || "") +
          '</p><p class="who-papers">' +
          whoPaperLinks(a.papers, a.disputed || w.disputed) +
          "</p></article>"
        );
      })
      .join("");
    section(
      '<h2 class="block">Who wrote The Federalist</h2><p class="lede">' + esc(w.authorshipNote || "") + "</p>",
      fedCards && '<div class="who-grid">' + fedCards + "</div>"
    );

    var antiCards = (w.antiPens || [])
      .filter(function (p) {
        return whoMatch(q, [p.pen, p.attributed, p.series, p.note]);
      })
      .map(function (p) {
        return (
          '<article class="who-card">' +
          "<h3>" +
          whoDocLink(p.firstId, p.pen) +
          "</h3><p class=\"who-meta\">" +
          esc(p.attributed || "") +
          '</p><p class="who-note">' +
          esc(p.note || "") +
          "</p></article>"
        );
      })
      .join("");
    section(
      '<h2 class="block">Anti-Federalist pen names</h2><p class="lede">Anonymous essays against the plan, and Convention delegates who wrote against it under their own names.</p>',
      antiCards && '<div class="who-grid">' + antiCards + "</div>"
    );

    var charterCards = (w.charterVoices || [])
      .filter(function (c) {
        return whoMatch(q, [c.name, c.role, c.note]);
      })
      .map(function (c) {
        return (
          '<article class="who-card">' +
          "<h3>" +
          whoDocLink(c.docId, c.name) +
          "</h3><p class=\"who-meta\">" +
          esc(c.role || "") +
          '</p><p class="who-note">' +
          esc(c.note || "") +
          "</p></article>"
        );
      })
      .join("");
    section('<h2 class="block">Charters and later voices</h2>', charterCards && '<div class="who-grid">' + charterCards + "</div>");

    var roleRows = (w.conventionRoles || [])
      .filter(function (r) {
        return whoMatch(q, [r.name, r.role]);
      })
      .map(function (r) {
        return (
          "<tr><td>" +
          (r.docId ? whoDocLink(r.docId, r.name) : esc(r.name)) +
          "</td><td>" +
          esc(r.role || "") +
          "</td></tr>"
        );
      })
      .join("");
    var convention = "";
    if (roleRows) {
      convention +=
        '<table class="who-table"><thead><tr><th>Role</th><th></th></tr></thead><tbody>' +
        roleRows +
        "</tbody></table>";
    }

    var order = w.stateOrder || [];
    var byState = {};
    (w.delegates || []).forEach(function (d) {
      if (!byState[d.state]) byState[d.state] = [];
      byState[d.state].push(d);
    });
    var stateBlocks = "";
    order.forEach(function (st) {
      var people = (byState[st] || []).filter(function (d) {
        return whoMatch(q, [d.name, d.state, d.role, d.note, d.status, whoStatusLabel(d.status)]);
      });
      if (!people.length) return;
      var rows = people
        .map(function (d) {
          var name = d.docId ? whoDocLink(d.docId, d.name) : esc(d.name);
          var detail = d.role || d.note || "";
          return (
            "<tr><td>" +
            name +
            '</td><td><span class="who-status who-status-' +
            esc(d.status || "signed") +
            '">' +
            esc(whoStatusLabel(d.status)) +
            "</span>" +
            (detail ? '<span class="who-detail"> · ' + esc(detail) + "</span>" : "") +
            "</td></tr>"
          );
        })
        .join("");
      stateBlocks +=
        '<h3 class="who-state">' +
        esc(st) +
        '</h3><table class="who-table who-table-tight"><tbody>' +
        rows +
        "</tbody></table>";
    });
    convention += stateBlocks;
    if (convention && !q) {
      convention +=
        '<p class="lede">Rhode Island sent no delegates. William Jackson served as secretary and was not a voting member.</p>';
    }
    section('<h2 class="block">Philadelphia Convention</h2><p class="lede">' + esc(w.conventionNote || "") + "</p>", convention);

    var ratVoiceCards = (w.ratificationVoices || [])
      .filter(function (v) {
        return whoMatch(q, [v.name, v.state, v.side, v.note]);
      })
      .map(function (v) {
        var linked = v.docId && state.byId[v.docId];
        return (
          '<article class="who-card">' +
          "<h3>" +
          esc(v.name) +
          "</h3><p class=\"who-meta\">" +
          esc(v.state || "") +
          " · " +
          esc(v.side || "") +
          '</p><p class="who-note">' +
          esc(v.note || "") +
          "</p>" +
          (linked
            ? '<p class="who-meta who-read">Read: ' + whoDocLink(v.docId, linked.title) + "</p>"
            : "") +
          "</article>"
        );
      })
      .join("");
    section('<h2 class="block">Ratification voices</h2>', ratVoiceCards && '<div class="who-grid">' + ratVoiceCards + "</div>");

    var rats = (w.ratifications || [])
      .filter(function (r) {
        return whoMatch(q, [r.state, r.note, r.vote, r.date]);
      })
      .map(function (r) {
        return (
          "<tr><td>" +
          (r.docId ? whoDocLink(r.docId, r.state) : esc(r.state)) +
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
    section(
      '<h2 class="block">State ratification</h2>',
      rats &&
        '<table class="who-table"><thead><tr><th>State</th><th>Date</th><th>Vote</th><th></th></tr></thead><tbody>' +
          rats +
          "</tbody></table>"
    );

    main.innerHTML = sections.length ? sections.join("") : '<p class="empty">Nothing matches.</p>';
  }

  function renderGlossary() {
    listTools.hidden = false;
    setSearchPlaceholder("glossary");
    var q = state.query.toLowerCase().trim();
    var items = state.glossary.filter(function (g) {
      return textMatch(q, [g.term, g.def]);
    });
    if (!items.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    main.innerHTML = items
      .map(function (g) {
        return (
          '<details class="row"><summary><span class="row-title">' +
          esc(g.term) +
          '</span></summary><div class="row-body"><p>' +
          esc(g.def) +
          "</p></div></details>"
        );
      })
      .join("");
  }

  function renderCompare() {
    listTools.hidden = true;
    var ids = state.compare || [];
    var cols = ids
      .map(function (id) {
        var d = state.byId[id];
        if (!d) return '<div class="compare-col"><p>Missing ' + esc(id) + "</p></div>";
        var body = docText(d);
        return (
          '<article class="compare-col"><h2>' +
          esc(d.title) +
          '</h2><p class="source-line">' +
          esc(d.author || "") +
          " · " +
          esc(prettyDate(d.date)) +
          '</p><div class="doc-text">' +
          formatText(body) +
          "</div></article>"
        );
      })
      .join("");
    main.innerHTML =
      '<p class="lede"><a href="#faq">Back to Questions</a></p><div class="compare">' +
      cols +
      "</div>";
  }

  function originalsById(id) {
    var items = (state.originals && state.originals.items) || [];
    for (var i = 0; i < items.length; i++) {
      if (items[i].id === id) return items[i];
    }
    return null;
  }

  function originalsSeries(item) {
    if (!item || !item.series) return [item].filter(Boolean);
    return ((state.originals && state.originals.items) || []).filter(function (x) {
      return x.series === item.series;
    });
  }

  function renderOriginals() {
    listTools.hidden = false;
    setSearchPlaceholder("originals");
    var pack = state.originals;
    if (!pack || !pack.items || !pack.items.length) {
      main.innerHTML =
        '<p class="empty">Original scans are not in this bake yet. Run <code>python3 scripts/fetch-originals.py</code>.</p>';
      return;
    }

    var q = state.query.toLowerCase().trim();
    var focus = !q && state.focus ? originalsById(state.focus) : null;
    if (focus) {
      var series = originalsSeries(focus);
      var idx = 0;
      series.forEach(function (p, i) {
        if (p.id === focus.id) idx = i;
      });
      var prev = series[idx - 1];
      var next = series[idx + 1];
      var nav = "";
      if (series.length > 1) {
        nav =
          '<div class="orig-nav">' +
          (prev
            ? '<a class="btn" href="#originals/' + esc(prev.id) + '">← ' + esc(prev.label || "Prev") + "</a>"
            : '<span class="btn dead">←</span>') +
          '<span class="orig-page">' +
          esc(String(idx + 1)) +
          " / " +
          esc(String(series.length)) +
          "</span>" +
          (next
            ? '<a class="btn" href="#originals/' + esc(next.id) + '">' + esc(next.label || "Next") + " →</a>"
            : '<span class="btn dead">→</span>') +
          "</div>";
      }
      var transcript = focus.docId
        ? ' · <a href="#doc/' + esc(focus.docId) + '">read the text</a>'
        : "";
      main.innerHTML =
        '<p class="lede"><a href="#originals">All scans</a>' +
        transcript +
        "</p><article class=\"orig-view\">" +
        "<h2>" +
        esc(focus.title) +
        "</h2><p class=\"row-lede\">" +
        esc(focus.note || "") +
        "</p>" +
        nav +
        '<div class="orig-frame"><img src="' +
        esc(focus.src) +
        '" alt="' +
        esc(focus.title) +
        '" width="' +
        esc(focus.width) +
        '" height="' +
        esc(focus.height) +
        '" decoding="async" /></div>' +
        '<p class="source-line">' +
        esc(focus.source || "National Archives") +
        ' · <a href="' +
        esc(focus.fullUrl) +
        '" target="_blank" rel="noopener">full scan</a></p></article>';
      return;
    }

    var html =
      '<p class="lede">' +
      esc(pack.note || "National Archives scans of the original parchments.") +
      "</p>";
    var groups = [
      { title: "Declaration of Independence", ids: ["declaration", "declaration-stone"] },
      {
        title: "Constitution of the United States",
        ids: ["constitution-1", "constitution-2", "constitution-3", "constitution-4"],
      },
      { title: "Bill of Rights", ids: ["bill-of-rights"] },
    ];
    var shown = 0;
    groups.forEach(function (g) {
      var cards = g.ids
        .map(function (id) {
          return originalsById(id);
        })
        .filter(Boolean)
        .filter(function (item) {
          return textMatch(q, [item.title, item.label, item.note, item.series]);
        });
      if (!cards.length) return;
      shown += cards.length;
      html += '<h2 class="group-h">' + esc(g.title) + "</h2><div class=\"orig-grid\">";
      cards.forEach(function (item) {
        html +=
          '<a class="orig-card" href="#originals/' +
          esc(item.id) +
          '"><img src="' +
          esc(item.thumb) +
          '" alt="" width="360" height="440" loading="lazy" decoding="async" /><span class="orig-card-title">' +
          esc(item.label || item.title) +
          "</span></a>";
      });
      html += "</div>";
    });
    if (!shown) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    html +=
      '<p class="source-line">' +
      esc(pack.credit || "") +
      (pack.items[0] && pack.items[0].sourceUrl
        ? ' · <a href="' + esc(pack.items[0].sourceUrl) + '" target="_blank" rel="noopener">downloads</a>'
        : "") +
      "</p>";
    main.innerHTML = html;
  }

  function flagsById(id) {
    var items = (state.flags && state.flags.items) || [];
    for (var i = 0; i < items.length; i++) {
      if (items[i].id === id) return items[i];
    }
    return null;
  }

  function renderFlags() {
    listTools.hidden = false;
    setSearchPlaceholder("flags");
    var pack = state.flags;
    if (!pack || !pack.items || !pack.items.length) {
      main.innerHTML =
        '<p class="empty">Flags are not in this bake yet. Run <code>python3 scripts/fetch-flags.py</code>.</p>';
      return;
    }
    var q = state.query.toLowerCase().trim();
    var items = pack.items.filter(function (item) {
      return textMatch(q, [
        item.title,
        item.years,
        item.note,
        item.stars != null ? String(item.stars) + " stars" : "",
      ]);
    });
    var focus = !q && state.focus ? flagsById(state.focus) : null;
    if (focus) {
      var idx = 0;
      items.forEach(function (f, i) {
        if (f.id === focus.id) idx = i;
      });
      var prev = items[idx - 1];
      var next = items[idx + 1];
      main.innerHTML =
        '<p class="lede"><a href="#flags">All flags</a></p>' +
        '<article class="flag-view">' +
        "<h2>" +
        esc(focus.title) +
        "</h2>" +
        '<p class="row-lede">' +
        esc(focus.years) +
        (focus.stars ? " · " + esc(String(focus.stars)) + " stars" : "") +
        "</p>" +
        '<p class="row-lede">' +
        esc(focus.note || "") +
        "</p>" +
        '<div class="orig-nav">' +
        (prev
          ? '<a class="btn" href="#flags/' + esc(prev.id) + '">← ' + esc(prev.years) + "</a>"
          : '<span class="btn dead">←</span>') +
        '<span class="orig-page">' +
        esc(String(idx + 1)) +
        " / " +
        esc(String(items.length)) +
        "</span>" +
        (next
          ? '<a class="btn" href="#flags/' + esc(next.id) + '">' + esc(next.years) + " →</a>"
          : '<span class="btn dead">→</span>') +
        "</div>" +
        '<div class="flag-frame"><img src="' +
        esc(focus.src) +
        '" alt="' +
        esc(focus.title) +
        '" decoding="async" /></div>' +
        '<p class="source-line">' +
        esc(focus.source || "Wikimedia Commons") +
        (focus.sourceUrl
          ? ' · <a href="' + esc(focus.sourceUrl) + '" target="_blank" rel="noopener">source</a>'
          : "") +
        "</p></article>";
      return;
    }

    if (!items.length) {
      main.innerHTML = '<p class="empty">Nothing matches.</p>';
      return;
    }
    var html =
      '<p class="lede">' +
      esc(pack.note || "United States flags from the founding era to today.") +
      "</p><div class=\"flag-grid\">";
    items.forEach(function (item) {
      html +=
        '<a class="flag-card" href="#flags/' +
        esc(item.id) +
        '"><span class="flag-card-flag"><img src="' +
        esc(item.src) +
        '" alt="" loading="lazy" decoding="async" /></span><span class="flag-card-years">' +
        esc(item.years) +
        "</span><span class=\"flag-card-title\">" +
        esc(item.title) +
        "</span></a>";
    });
    html +=
      "</div><p class=\"source-line\">" +
      esc(pack.credit || "") +
      "</p>";
    main.innerHTML = html;
  }

  function syncModes() {
    document.querySelectorAll(".more-link[data-mode]").forEach(function (btn) {
      var m = btn.getAttribute("data-mode");
      var on = m === state.mode || (state.mode === "compare" && m === "faq");
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
    if (wrap) {
      wrap.classList.toggle(
        "compare-wide",
        state.mode === "compare" || state.mode === "originals" || state.mode === "flags"
      );
    }
  }

  function render() {
    syncModes();
    if (state.mode === "list") renderList();
    else if (state.mode === "originals") renderOriginals();
    else if (state.mode === "flags") renderFlags();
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
        { name: "series", weight: 1.3 },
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

  document.querySelectorAll(".more-link[data-mode]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      state.mode = btn.getAttribute("data-mode");
      state.focus = null;
      state.compare = null;
      state.query = "";
      search.value = "";
      setSearchPlaceholder(state.mode);
      writeHash();
      render();
      window.scrollTo(0, 0);
    });
  });

  document.getElementById("brand").addEventListener("click", goHome);
  document.getElementById("btn-theme").addEventListener("click", function () {
    setTheme(state.theme === "dark" ? "light" : "dark");
  });

  var searchTimer = 0;
  search.addEventListener("input", function () {
    state.query = search.value;
    if (
      state.query.trim() &&
      state.focus &&
      (state.mode === "originals" || state.mode === "flags")
    ) {
      state.focus = null;
      writeHash();
    }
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
    json("data/originals.json").catch(function () {
      return { items: [] };
    }),
    json("data/flags.json").catch(function () {
      return { items: [] };
    }),
  ])
    .then(function (pack) {
      state.meta = pack[0].meta || null;
      state.docs = pack[0].documents || [];
      state.docs.forEach(function (d) {
        state.byId[d.id] = d;
      });
      state.faq = pack[1].items || [];
      state.thenNow = pack[2].items || [];
      state.glossary = pack[3].items || [];
      state.who = pack[4];
      state.originals = pack[5] || { items: [] };
      state.flags = pack[6] || { items: [] };
      buildFuse();
      var start = parseHash();
      state.mode = "list";
      state.focus = start.mode === "list" && start.focus && state.byId[start.focus] ? start.focus : null;
      state.compare = null;
      state.query = "";
      search.value = "";
      setSearchPlaceholder("list");
      if (location.hash && !state.focus) {
        history.replaceState(null, "", location.pathname + location.search);
      }
      writeHash();
      render();
      if (!state.docs.length) showBanner("The bake has not landed any documents yet.");
    })
    .catch(function (err) {
      showBanner("Could not load the archive.");
      console.error(err);
    });

  if (!/^(localhost|127\.0\.0\.1|\d+\.\d+\.\d+\.\d+)$/.test(location.hostname || "")) {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker
        .register("/sw.js", { updateViaCache: "none" })
        .then(function (reg) {
          reg.update();
        })
        .catch(function () {});
    }
  }
})();
