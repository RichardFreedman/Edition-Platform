// Catalog search, filtering and sorting. Plain JS, no dependencies.
// Filters are mirrored in the URL query string (?composer=…&voices=2) so a
// filtered view can be bookmarked or linked to (e.g. from a work page).
document.addEventListener("DOMContentLoaded", () => {
  const table = document.getElementById("catalog");
  const tbody = table.tBodies[0];
  const emptyRow = tbody.querySelector(".empty-row");
  const rows = Array.from(tbody.rows).filter((r) => r !== emptyRow);
  const total = rows.length;

  const textInput = document.getElementById("filter-text");
  const selects = {
    composer: document.getElementById("filter-composer"),
    editor: document.getElementById("filter-editor"),
    voices: document.getElementById("filter-voices"),
    corpus: document.getElementById("filter-corpus"),
  };
  const resetButton = document.getElementById("filter-reset");
  const resultCount = document.getElementById("result-count");

  // Strip accents so "bartok" matches "Bártok".
  const normalize = (s) =>
    (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();

  rows.forEach((row) => {
    const d = row.dataset;
    row._haystack = normalize([d.title, d.composer, d.editor, d.corpus, d.filename].join(" "));
  });

  function applyFilters() {
    const terms = normalize(textInput.value).split(/\s+/).filter(Boolean);
    let shown = 0;

    rows.forEach((row) => {
      const matchesSelects = Object.entries(selects).every(
        ([key, el]) => !el.value || row.dataset[key] === el.value
      );
      const matchesText = terms.every((t) => row._haystack.includes(t));
      const visible = matchesSelects && matchesText;
      row.hidden = !visible;
      if (visible) shown += 1;
    });

    emptyRow.hidden = shown !== 0;
    resultCount.innerHTML =
      shown === total
        ? `Showing <strong>${total}</strong> of ${total} pieces`
        : `Showing <strong>${shown}</strong> of ${total} pieces`;
    syncUrl();
  }

  function syncUrl() {
    const params = new URLSearchParams();
    if (textInput.value.trim()) params.set("q", textInput.value.trim());
    Object.entries(selects).forEach(([key, el]) => {
      if (el.value) params.set(key, el.value);
    });
    const qs = params.toString();
    history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
  }

  function loadFromUrl() {
    const params = new URLSearchParams(window.location.search);
    textInput.value = params.get("q") || "";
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
    applyFilters();
    textInput.focus();
  });

  // Clicking a stats entry applies that single filter.
  document.querySelectorAll(".breakdown-item").forEach((btn) => {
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

      rows.sort((a, b) => {
        const cmp = (a.dataset[key] || "").localeCompare(b.dataset[key] || "", undefined, {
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
