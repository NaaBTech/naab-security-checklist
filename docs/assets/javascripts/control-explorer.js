/* Control Explorer: filter the generated controls index by domain,
   priority, verification type and free text. Data comes from the
   same export as dist/catalog (docs/assets/data/controls-index.json,
   kept in sync by tests/test_export_catalog.py). No external
   requests: the index is a same-site static asset. */
(function () {
  "use strict";
  var MAX_ROWS = 200;
  var DEBOUNCE_MS = 100;

  function pageUrl(file) {
    /* file is docs/<domain>/<page>.md; the explorer lives at
       00-overview/control-explorer/, so strip docs/ and .md and
       walk up two levels. */
    if (
      typeof file !== "string" ||
      !/^docs\/.+\.md$/.test(file) ||
      file.indexOf("\\") !== -1 ||
      file.split("/").indexOf("..") !== -1
    ) {
      return "#";
    }
    return "../../" + file.replace(/^docs\//, "").replace(/\.md$/, "/");
  }

  function fillOptions(select, values) {
    values.sort().forEach(function (value) {
      if (!value) return;
      var option = document.createElement("option");
      option.value = value;
      option.textContent = value;
      select.appendChild(option);
    });
  }

  function init() {
    var root = document.getElementById("control-explorer");
    if (!root || root.dataset.ceInitialized) return;
    root.dataset.ceInitialized = "1";

    var domainSel = document.getElementById("ce-domain");
    var prioritySel = document.getElementById("ce-priority");
    var typeSel = document.getElementById("ce-type");
    var queryInput = document.getElementById("ce-query");
    var status = document.getElementById("ce-status");
    var tbody = document.getElementById("ce-rows");
    var controls = [];
    var queryTimer = null;

    function render() {
      var domain = domainSel.value;
      var priority = prioritySel.value;
      var type = typeSel.value;
      var query = queryInput.value.trim().toLowerCase();
      var matches = controls.filter(function (c) {
        if (domain && c.domain !== domain) return false;
        if (priority && c.priority !== priority) return false;
        if (type && c.verification_type !== type) return false;
        if (query && c._haystack.indexOf(query) === -1) return false;
        return true;
      });
      tbody.textContent = "";
      matches.slice(0, MAX_ROWS).forEach(function (c) {
        var tr = document.createElement("tr");
        var idCell = document.createElement("td");
        var link = document.createElement("a");
        link.href = pageUrl(c.file);
        link.textContent = c.control_id;
        idCell.appendChild(link);
        tr.appendChild(idCell);
        [c.title, c.domain, c.priority, c.verification_type].forEach(
          function (value) {
            var td = document.createElement("td");
            td.textContent = value;
            tr.appendChild(td);
          }
        );
        tbody.appendChild(tr);
      });
      status.textContent = matches.length + " control(s) match" +
        (matches.length > MAX_ROWS
          ? "; showing the first " + MAX_ROWS + " — narrow the filters."
          : ".");
    }

    [domainSel, prioritySel, typeSel].forEach(function (select) {
      select.addEventListener("change", render);
    });
    queryInput.addEventListener("input", function () {
      if (queryTimer !== null) clearTimeout(queryTimer);
      queryTimer = setTimeout(function () {
        queryTimer = null;
        render();
      }, DEBOUNCE_MS);
    });

    fetch("../../assets/data/controls-index.json")
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (data) {
        controls = (data.controls || []).map(function (c) {
          c._haystack = (c.control_id + " " + c.title + " " +
            c.checklist_id).toLowerCase();
          return c;
        });
        fillOptions(domainSel, Array.from(new Set(
          controls.map(function (c) { return c.domain; }))));
        fillOptions(prioritySel, Array.from(new Set(
          controls.map(function (c) { return c.priority; }))));
        fillOptions(typeSel, Array.from(new Set(
          controls.map(function (c) { return c.verification_type; }))));
        render();
      })
      .catch(function (error) {
        status.textContent = "Could not load the controls index (" +
          error.message + "). Use the site search or the catalog " +
          "exports in dist/catalog instead.";
      });
  }

  if (typeof document$ !== "undefined") {
    document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
