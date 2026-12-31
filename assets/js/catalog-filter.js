// Catalog search, filtering and sorting. Plain JS, no dependencies.
//
// The search menus are discovered from the page (<select data-facet="...">),
// so new CSV columns such as extra editorial roles need no changes here.
// Filters are mirrored in the URL query string (?composer=…&voices=2) so a
// filtered view can be bookmarked or linked to (e.g. from a work page).
document.addEventListener("DOMContentLoaded", () => {
  const table = document.getElementById("catalog");
  const tbody = table.tBodies[0];
  const emptyRow = tbody.querySelector(".empty-row");
  const rows = Array.from(tbody.rows).filter((r) => r !== emptyRow);
  const total = rows.length;

  const textInput = document.getElementById("filter-text");
  const selects = {};
  document.querySelectorAll("select[data-facet]").forEach((el) => {
    selects[el.dataset.facet] = el;
  });
  const resetButton = document.getElementById("filter-reset");

  // Date range (two-handled slider + number boxes). Absent if no dates.
  const dateBox = document.getElementById("date-filter");
  const date = dateBox && {
    min: Number(dateBox.dataset.min),
    max: Number(dateBox.dataset.max),
    from: document.getElementById("date-from"),
    to: document.getElementById("date-to"),
    fromNum: document.getElementById("date-from-num"),
    toNum: document.getElementById("date-to-num"),
    fill: document.getElementById("date-fill"),
  };
  const resultCount = document.getElementById("result-count");

  // Fields that may hold several values separated by ";" (e.g. editors).
  // A row matches a menu choice if any one of its values equals it.
  const separator = table.dataset.separator || ";";
  const multiFields = new Set((table.dataset.multiFields || "").split(",").filter(Boolean));

  // Row data lives in data-<field> attributes (underscores become hyphens).
  const attr = (row, key) => row.getAttribute("data-" + key.replace(/_/g, "-")) || "";
  const valuesOf = (row, key) => {
    const raw = attr(row, key);
    return multiFields.has(key)
      ? raw.split(separator).map((v) => v.trim()).filter(Boolean)
      : [raw];
  };

  // Strip accents so "bartok" matches "Bártok".
  const normalize = (s) =>
    (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();

  rows.forEach((row) => {
    const allData = Array.from(row.attributes)
      .filter((a) => a.name.startsWith("data-"))
      .map((a) => a.value);
    row._haystack = normalize(allData.join(" "));
    const start = row.getAttribute("data-date-start");
    row._date = start === null ? null : [Number(start), Number(row.getAttribute("data-date-end"))];
    row._values = {};
    Object.keys(selects).forEach((key) => (row._values[key] = valuesOf(row, key)));
  });

  function applyFilters() {
    const terms = normalize(textInput.value).split(/\s+/).filter(Boolean);
    let shown = 0;

    rows.forEach((row) => {
      const matchesSelects = Object.entries(selects).every(
        ([key, el]) => !el.value || row._values[key].includes(el.value)
      );
      const matchesText = terms.every((t) => row._haystack.includes(t));
      const visible = matchesSelects && matchesText && matchesDate(row);
      row.hidden = !visible;
      if (visible) shown += 1;
    });

    emptyRow.hidden = shown !== 0;
    resultCount.innerHTML = `Showing <strong>${shown}</strong> of ${total} pieces`;
    syncUrl();
  }

  // ----- Date range -----
  function dateRange() {
    return [Number(date.from.value), Number(date.to.value)];
  }
  function dateActive() {
    if (!date) return false;
    const [a, b] = dateRange();
    return a > date.min || b < date.max;
  }
  // A piece matches if its date range overlaps the chosen range. Undated
  // pieces only show while the slider covers the full span.
  function matchesDate(row) {
    if (!dateActive()) return true;
    if (!row._date) return false;
    const [a, b] = dateRange();
    return row._date[0] <= b && row._date[1] >= a;
  }
  function setDate(a, b) {
    a = Math.max(date.min, Math.min(date.max, Math.round(a)));
    b = Math.max(date.min, Math.min(date.max, Math.round(b)));
    if (a > b) [a, b] = [b, a];
    date.from.value = date.fromNum.value = a;
    date.to.value = date.toNum.value = b;
    const span = date.max - date.min || 1;
    date.fill.style.left = ((a - date.min) / span) * 100 + "%";
    date.fill.style.right = ((date.max - b) / span) * 100 + "%";
    // Keep the "from" handle grabbable when both handles meet at the far right.
    date.from.style.zIndex = a >= date.max - span * 0.05 ? 3 : "";
  }
  if (date) {
    date.from.addEventListener("input", () => {
      if (Number(date.from.value) > Number(date.to.value)) date.from.value = date.to.value;
      setDate(date.from.value, date.to.value);
      applyFilters();
    });
    date.to.addEventListener("input", () => {
      if (Number(date.to.value) < Number(date.from.value)) date.to.value = date.from.value;
      setDate(date.from.value, date.to.value);
      applyFilters();
    });
    [date.fromNum, date.toNum].forEach((el) =>
      el.addEventListener("change", () => {
        const a = date.fromNum.value === "" ? date.min : Number(date.fromNum.value);
        const b = date.toNum.value === "" ? date.max : Number(date.toNum.value);
        setDate(a, b);
        applyFilters();
      })
    );
    setDate(date.min, date.max);
  }

  function syncUrl() {
    const params = new URLSearchParams();
    if (textInput.value.trim()) params.set("q", textInput.value.trim());
    if (dateActive()) {
      const [a, b] = dateRange();
      params.set("from", a);
      params.set("to", b);
    }
    Object.entries(selects).forEach(([key, el]) => {
      if (el.value) params.set(key, el.value);
    });
    const qs = params.toString();
    history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
  }

  function loadFromUrl() {
    const params = new URLSearchParams(window.location.search);
    textInput.value = params.get("q") || "";
    if (date && (params.has("from") || params.has("to"))) {
      setDate(Number(params.get("from") || date.min), Number(params.get("to") || date.max));
    }
    Object.entries(selects).forEach(([key, el]) => {
      const value = params.get(key);
      if (value && Array.from(el.options).some((o) => o.value === value)) el.value = value;
    });
  }

  textInput.addEventListener("input", applyFilters);
  Object.values(selects).forEach((el) => el.addEventListener("change", applyFilters));

  resetButton.addEventListener("click", () => {
    textInput.value = "";
    Object.values(selects).forEach((el) => (el.value = ""));
    if (date) setDate(date.min, date.max);
    applyFilters();
    textInput.focus();
  });

  // Clicking a century in the stats sets the date range.
  document.querySelectorAll(".breakdown-item[data-date-from]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!date) return;
      setDate(Number(btn.dataset.dateFrom), Number(btn.dataset.dateTo));
      applyFilters();
      document.getElementById("catalog-search").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  // Clicking a stats entry applies that single filter.
  document.querySelectorAll(".breakdown-item[data-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const el = selects[btn.dataset.filter];
      if (!el) return;
      el.value = btn.dataset.value;
      applyFilters();
      document.getElementById("catalog-search").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  // Sortable columns
  const headers = Array.from(table.tHead.querySelectorAll("th"));
  let sortKey = null;
  let ascending = true;

  table.tHead.querySelectorAll(".sort-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.sort;
      ascending = sortKey === key ? !ascending : true;
      sortKey = key;

      // A column may supply a separate sort value (data-<key>-sort), e.g.
      // dates sort by start year. Empty values always sort last.
      const sortValue = (row) => row.getAttribute(`data-${key}-sort`) ?? attr(row, key);
      rows.sort((a, b) => {
        const va = sortValue(a), vb = sortValue(b);
        if (!va || !vb) return !va && !vb ? 0 : !va ? 1 : -1;
        const cmp = va.localeCompare(vb, undefined, {
          numeric: true,
          sensitivity: "base",
        });
        return ascending ? cmp : -cmp;
      });
      rows.forEach((row) => tbody.insertBefore(row, emptyRow));

      headers.forEach((th) => {
        th.removeAttribute("aria-sort");
        const icon = th.querySelector(".sort-icon");
        if (icon) icon.textContent = "↕";
      });
      const th = btn.closest("th");
      th.setAttribute("aria-sort", ascending ? "ascending" : "descending");
      btn.querySelector(".sort-icon").textContent = ascending ? "↑" : "↓";
    });
  });

  loadFromUrl();
  applyFilters();
});
