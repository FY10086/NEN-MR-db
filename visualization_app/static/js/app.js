const PAGE_SIZE = 12;
const hasGsap = typeof window.gsap !== "undefined";

const state = {
    datasets: [],
    methods: [],
    query: null,
    result: null,
    view: "landing",
    page: 1,
    gene: null,
    geneContext: null,
    loadingQuery: false,
    startupHidden: false,
    geneFilters: {
        organ: "ALL",
        condition_group: "",
        celltype: "",
    },
};

const api = {
    async getDatasets() {
        return fetchJson("/api/mr/datasets");
    },
    async getMethods() {
        return fetchJson("/api/mr/methods");
    },
    async runQuery(payload) {
        return fetchJson("/api/mr/query", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
    },
    async getGeneContext(gene, datasetId) {
        return fetchJson(`/api/gene/${encodeURIComponent(gene)}/context?dataset_id=${encodeURIComponent(datasetId)}`);
    },
};

function fetchJson(url, options = {}) {
    return fetch(url, options).then(async (response) => {
        if (!response.ok) {
            const detail = await response.text();
            throw new Error(detail || `Request failed: ${response.status}`);
        }
        return response.json();
    });
}

async function init() {
    try {
        bindAmbientPointer();
        bindEvents();
        bindSurfaceTilt(document);
        setQueryBusy(false);

        const [datasetPayload, methodPayload] = await Promise.all([api.getDatasets(), api.getMethods()]);
        state.datasets = datasetPayload.datasets || [];
        state.methods = methodPayload.methods || [];

        renderDatasetOptions();
        renderMethodOptions();
        renderDatasetCatalog();
        toggleThresholdState();
        syncSidebarSnapshot();
        showView("landing");
        finishStartup();
    } catch (error) {
        finishStartup();
        showToast(`Initialization failed: ${error.message}`);
    }
}

function bindEvents() {
    document.getElementById("nav-landing").addEventListener("click", () => showView("landing"));
    document.getElementById("nav-results").addEventListener("click", () => navigateRail("results"));
    document.getElementById("nav-gene").addEventListener("click", () => navigateRail("gene"));
    document.getElementById("run-query").addEventListener("click", runQuery);
    document.getElementById("significance-mode").addEventListener("change", toggleThresholdState);
    document.getElementById("significance-mode").addEventListener("change", updateQueryStateBadge);
    document.getElementById("significance-threshold").addEventListener("input", updateQueryStateBadge);
    document.getElementById("dataset-select").addEventListener("change", onDatasetChange);
    document.getElementById("back-to-search").addEventListener("click", () => showView("landing"));
    document.getElementById("back-to-results").addEventListener("click", () => showView("results"));
    document.getElementById("page-prev").addEventListener("click", () => changePage(-1));
    document.getElementById("page-next").addEventListener("click", () => changePage(1));
    document.getElementById("gene-organ-filter").addEventListener("change", updateGeneFilters);
    document.getElementById("gene-condition-filter").addEventListener("change", updateGeneFilters);
    document.getElementById("gene-celltype-filter").addEventListener("change", updateGeneFilters);
}

function onDatasetChange() {
    state.query = null;
    updateQueryStateBadge();
    renderDatasetCatalog();
    syncSidebarSnapshot();
}

function showView(viewName) {
    state.view = viewName;
    document.body.dataset.view = viewName;
    toggleSection("landing-view", viewName !== "landing");
    toggleSection("results-view", viewName !== "results");
    toggleSection("gene-view", viewName !== "gene");
    updateRail();
    animateView(viewName);
}

function toggleSection(id, hidden) {
    document.getElementById(id).classList.toggle("hidden", hidden);
}

function updateRail() {
    const map = {
        landing: "nav-landing",
        results: "nav-results",
        gene: "nav-gene",
    };
    Object.values(map).forEach((id) => {
        document.getElementById(id).classList.remove("active");
    });
    document.getElementById(map[state.view]).classList.add("active");
    document.getElementById("nav-results").disabled = !state.result;
    document.getElementById("nav-gene").disabled = !state.gene;
}

function navigateRail(targetView) {
    if (targetView === "results" && !state.result) {
        showToast("Run a query first.");
        return;
    }
    if (targetView === "gene" && !state.gene) {
        showToast("Open a gene row first.");
        return;
    }
    showView(targetView);
}

function renderDatasetOptions() {
    const select = document.getElementById("dataset-select");
    select.innerHTML = state.datasets
        .map((dataset) => `<option value="${escapeHtml(dataset.dataset_id)}">${escapeHtml(dataset.display_name)} | ${escapeHtml(dataset.dataset_id)}</option>`)
        .join("");
    document.getElementById("hero-dataset-total").textContent = `${state.datasets.length} loaded`;
    updateQueryStateBadge();
}

function renderDatasetCatalog() {
    const list = document.getElementById("dataset-catalog-list");
    const selected = document.getElementById("dataset-select")?.value;
    document.getElementById("dataset-count").textContent = `${state.datasets.length} records`;
    list.innerHTML = state.datasets
        .map((dataset, index) => {
            const activeClass = dataset.dataset_id === selected ? "active" : "";
            return `
                <article class="dataset-card ${activeClass}" style="--item-index:${index}">
                    <button class="catalog-pick" type="button" data-dataset="${escapeHtml(dataset.dataset_id)}">
                        <div>
                            <div class="dataset-name">${escapeHtml(dataset.display_name)}</div>
                            <div class="dataset-id">${escapeHtml(dataset.dataset_id)}</div>
                        </div>
                        <p class="dataset-meta">Dataset-first MR filtering with atlas routing preset for the downstream gene view.</p>
                        <div class="dataset-footer">
                            <span class="dataset-organ">${escapeHtml(dataset.default_organ || "manual organ")}</span>
                            <span class="meta-chip">Open in query builder</span>
                        </div>
                    </button>
                </article>
            `;
        })
        .join("");

    list.querySelectorAll(".catalog-pick").forEach((button) => {
        button.addEventListener("click", () => {
            document.getElementById("dataset-select").value = button.dataset.dataset;
            onDatasetChange();
        });
    });

    bindSurfaceTilt(list);
    animateDatasetCards();
}

function renderMethodOptions() {
    const container = document.getElementById("method-options");
    container.innerHTML = ["ALL", ...state.methods]
        .map(
            (method, index) => `
                <label class="method-option">
                    <input type="checkbox" name="method" value="${escapeHtml(method)}" ${index === 0 ? "checked" : ""}>
                    <span>${escapeHtml(method)}</span>
                </label>
            `
        )
        .join("");
    container.querySelectorAll('input[name="method"]').forEach((input) => {
        input.addEventListener("change", onMethodToggle);
    });
}

function onMethodToggle(event) {
    const changed = event.target;
    const all = [...document.querySelectorAll('input[name="method"]')];
    if (changed.value === "ALL" && changed.checked) {
        all.forEach((node) => {
            if (node.value !== "ALL") {
                node.checked = false;
            }
        });
        updateQueryStateBadge();
        return;
    }
    if (changed.value !== "ALL" && changed.checked) {
        const allNode = all.find((node) => node.value === "ALL");
        allNode.checked = false;
    }
    const anySpecific = all.some((node) => node.value !== "ALL" && node.checked);
    if (!anySpecific) {
        all.find((node) => node.value === "ALL").checked = true;
    }
    updateQueryStateBadge();
}

function toggleThresholdState() {
    const mode = document.getElementById("significance-mode").value;
    document.getElementById("significance-threshold").disabled = mode === "none";
}

function collectQueryPayload() {
    const datasetId = document.getElementById("dataset-select").value;
    const significanceMode = document.getElementById("significance-mode").value;
    const thresholdRaw = document.getElementById("significance-threshold").value;
    const selectedMethods = [...document.querySelectorAll('input[name="method"]:checked')].map((node) => node.value);
    return {
        dataset_id: datasetId,
        significance_mode: significanceMode,
        significance_threshold: significanceMode === "none" ? null : Number(thresholdRaw),
        methods: selectedMethods,
    };
}

async function runQuery() {
    try {
        state.loadingQuery = true;
        setQueryBusy(true);
        const payload = collectQueryPayload();
        state.query = payload;
        state.result = await api.runQuery(payload);
        state.page = 1;
        renderResultView();
        syncSidebarSnapshot();
        showView("results");
    } catch (error) {
        showToast(`MR query failed: ${error.message}`);
    } finally {
        state.loadingQuery = false;
        setQueryBusy(false);
    }
}

function renderResultView() {
    document.getElementById("query-summary").textContent =
        `${state.query.dataset_id} · ${state.query.significance_mode} · ${state.result.row_count} rows ready for review`;
    document.getElementById("summary-row-count").textContent = String(state.result.row_count);
    document.getElementById("summary-methods").textContent = state.query.methods.join(", ");
    document.getElementById("summary-threshold").textContent = formatThresholdLabel();
    setImageLink("mr-forest-image", state.result.forest_plot_href);
    setImageLink("mr-robustness-image", state.result.robustness_plot_href);
    setDownloadLink("forest-download", state.result.forest_plot_href, "mr_forest.png");
    setDownloadLink("robustness-download", state.result.robustness_plot_href, "mr_robustness.png");
    setDownloadLink("result-excel-download", state.result.excel_href, "mr_results.xlsx");
    renderTablePage();
}

function renderTablePage() {
    const rows = state.result ? state.result.rows : [];
    const totalPages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
    state.page = Math.min(Math.max(1, state.page), totalPages);
    const start = (state.page - 1) * PAGE_SIZE;
    const pageRows = rows.slice(start, start + PAGE_SIZE);
    const visibleStart = rows.length ? start + 1 : 0;
    const visibleEnd = start + pageRows.length;

    const body = document.getElementById("results-table-body");
    body.innerHTML = pageRows.length
        ? pageRows
            .map(
                (row) => `
                    <tr>
                        <td><button class="gene-link" data-gene="${escapeHtml(row.gene)}" type="button">${escapeHtml(row.gene)}</button></td>
                        <td>${safe(row.method)}</td>
                        <td>${formatNumber(row.beta)}</td>
                        <td>${formatNumber(row.se)}</td>
                        <td>${formatNumber(row.pval)}</td>
                        <td>${formatNumber(row.fdr)}</td>
                        <td>${safe(row.nsnp)}</td>
                        <td>${safe(row.outcome)}</td>
                    </tr>
                `
            )
            .join("")
        : '<tr><td colspan="8">No rows matched the current filter.</td></tr>';

    body.querySelectorAll(".gene-link").forEach((button) => {
        button.addEventListener("click", () => openGene(button.dataset.gene));
    });

    document.getElementById("page-indicator").textContent = `Page ${state.page} / ${totalPages}`;
    document.getElementById("results-window-range").textContent = `Rows ${visibleStart}-${visibleEnd}`;
    document.getElementById("page-prev").disabled = state.page <= 1;
    document.getElementById("page-next").disabled = state.page >= totalPages;
    animateTableRows();
}

function changePage(delta) {
    if (!state.result) {
        return;
    }
    state.page += delta;
    renderTablePage();
}

async function openGene(gene) {
    try {
        state.gene = gene;
        state.geneContext = await api.getGeneContext(gene, state.query.dataset_id);
        state.geneFilters.organ = state.geneContext.default_organ || "ALL";
        state.geneFilters.condition_group = "";
        state.geneFilters.celltype = "";
        renderGeneView();
        syncSidebarSnapshot();
        showView("gene");
    } catch (error) {
        showToast(`Gene view failed: ${error.message}`);
    }
}

function renderGeneView() {
    document.getElementById("gene-title").textContent = `${state.gene} single-cell evidence`;
    document.getElementById("gene-subtitle").textContent = `${state.query.dataset_id} · celltype source: ${state.geneContext.celltype_source_column}`;
    renderSelect("gene-organ-filter", state.geneContext.organ_options, state.geneFilters.organ, false, "ALL");
    renderSelect("gene-condition-filter", state.geneContext.condition_group_options, "", true, "");
    renderSelect("gene-celltype-filter", state.geneContext.celltype_options, "", true, "");
    renderGeneMeta();

    const emptyState = document.getElementById("gene-empty-state");
    if (!state.geneContext.default_organ) {
        emptyState.textContent = "Single-cell data for this cancer type is not available yet.";
        emptyState.classList.remove("hidden");
    } else {
        emptyState.classList.add("hidden");
    }

    updateGeneFilterSummary();
    updateGeneImages();
}

function renderGeneMeta() {
    const pills = [
        `Default organ: ${state.geneContext.default_organ || "manual"}`,
        `Organ options: ${state.geneContext.organ_options.length}`,
        `Celltype options: ${state.geneContext.celltype_options.length}`,
    ];
    document.getElementById("gene-meta-pills").innerHTML = pills.map((pill) => `<span class="meta-pill">${escapeHtml(pill)}</span>`).join("");
}

function syncSidebarSnapshot() {
    const datasetValue = document.getElementById("dataset-select")?.value || "Not selected";
    document.getElementById("active-dataset-label").textContent = datasetValue;
    document.getElementById("matched-rows").textContent = state.result ? String(state.result.row_count) : "0";
    document.getElementById("gene-default-organ").textContent =
        state.geneContext?.default_organ || state.result?.default_organ || "-";
}

function renderSelect(elementId, values, selectedValue, includeAny, fallbackValue) {
    const select = document.getElementById(elementId);
    const options = [];
    if (includeAny) {
        options.push('<option value="">Any</option>');
    }
    for (const value of values) {
        const selected = value === selectedValue ? "selected" : "";
        options.push(`<option value="${escapeHtml(value)}" ${selected}>${escapeHtml(value)}</option>`);
    }
    select.innerHTML = options.join("");
    select.value = selectedValue || fallbackValue;
}

function updateGeneFilters() {
    state.geneFilters.organ = document.getElementById("gene-organ-filter").value || "ALL";
    state.geneFilters.condition_group = document.getElementById("gene-condition-filter").value;
    state.geneFilters.celltype = document.getElementById("gene-celltype-filter").value;
    updateGeneFilterSummary();
    updateGeneImages();
}

function updateGeneImages() {
    const params = new URLSearchParams({
        organ: state.geneFilters.organ || "ALL",
        condition_group: state.geneFilters.condition_group || "",
        celltype: state.geneFilters.celltype || "",
    });
    const base = `/api/gene/${encodeURIComponent(state.gene)}`;
    setImageLink("gene-feature-image", `${base}/plots/feature.png?${params}`);
    setImageLink("gene-density-image", `${base}/plots/density.png?${params}`);
    setImageLink("gene-organ-image", `${base}/plots/organ.png?${params}`);
    setImageLink("gene-celltype-image", `${base}/plots/celltype.png?${params}`);
    setDownloadLink("export-png", `${base}/export.png?${params}`, `${state.gene}_canvas.png`);
    setDownloadLink("export-pdf", `${base}/export.pdf?${params}`, `${state.gene}_canvas.pdf`);
}

function setImageLink(imageId, src) {
    const image = document.getElementById(imageId);
    const frame = image.closest("[data-media-frame]");
    if (frame) {
        frame.classList.remove("is-loaded");
        frame.classList.add("is-loading");
    }

    image.onload = () => {
        if (frame) {
            frame.classList.add("is-loaded");
            frame.classList.remove("is-loading");
            animateImageFrame(frame);
        }
    };

    image.onerror = () => {
        if (frame) {
            frame.classList.remove("is-loading");
        }
    };

    image.src = src;

    if (image.complete && image.naturalWidth > 0) {
        image.onload();
    }
}

function setDownloadLink(linkId, href, filename) {
    const link = document.getElementById(linkId);
    link.href = href;
    link.setAttribute("download", filename);
}

function setQueryBusy(busy) {
    const button = document.getElementById("run-query");
    const badge = document.getElementById("query-state-badge");
    document.body.dataset.busy = busy ? "true" : "false";
    button.disabled = busy;
    button.textContent = busy ? "Running..." : "Run MR Query";
    badge.textContent = busy ? "Running" : buildIdleBadgeText();
    badge.classList.toggle("busy", busy);

    if (busy && hasGsap) {
        window.gsap.fromTo(button, {scale: 1}, {scale: 0.985, yoyo: true, repeat: 1, duration: 0.16});
    }
}

function updateGeneFilterSummary() {
    const organ = state.geneFilters.organ || "ALL";
    const condition = state.geneFilters.condition_group || "Any";
    const celltype = state.geneFilters.celltype || "Any";
    document.getElementById("gene-current-organ").textContent = `Organ: ${organ}`;
    document.getElementById("gene-current-filters").textContent = `Condition / Celltype: ${condition} / ${celltype}`;
}

function updateQueryStateBadge() {
    if (state.loadingQuery) {
        return;
    }
    document.getElementById("query-state-badge").textContent = buildIdleBadgeText();
}

function buildIdleBadgeText() {
    const payload = collectQueryPayload();
    const datasetShort = payload.dataset_id ? payload.dataset_id.replace(".csv", "").slice(0, 18) : "Idle";
    return `${datasetShort} / ${payload.significance_mode}`;
}

function formatThresholdLabel() {
    if (!state.query || state.query.significance_mode === "none") {
        return "none";
    }
    return `${state.query.significance_mode} < ${state.query.significance_threshold}`;
}

function formatNumber(value) {
    if (value === null || value === undefined || value === "") {
        return "-";
    }
    const numeric = Number(value);
    if (Number.isNaN(numeric)) {
        return safe(value);
    }
    if (Math.abs(numeric) >= 1) {
        return numeric.toFixed(3);
    }
    return numeric.toPrecision(3);
}

function safe(value) {
    return value === null || value === undefined ? "-" : escapeHtml(String(value));
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.add("active");
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => toast.classList.remove("active"), 3200);
}

function bindAmbientPointer() {
    document.addEventListener("pointermove", (event) => {
        const x = `${(event.clientX / window.innerWidth) * 100}%`;
        const y = `${(event.clientY / window.innerHeight) * 100}%`;
        document.documentElement.style.setProperty("--pointer-x", x);
        document.documentElement.style.setProperty("--pointer-y", y);
    });
}

function finishStartup() {
    if (state.startupHidden) {
        return;
    }
    state.startupHidden = true;
    document.body.classList.add("is-ready");
    const curtain = document.getElementById("startup-curtain");

    if (hasGsap) {
        const timeline = window.gsap.timeline();
        timeline
            .fromTo(".brand-block, .query-panel, .compact-panel, .note-panel", {y: 28, opacity: 0}, {y: 0, opacity: 1, stagger: 0.08, duration: 0.6, ease: "power3.out"})
            .fromTo("#landing-view .workspace-hero, #landing-view .landing-layout", {y: 36, opacity: 0}, {y: 0, opacity: 1, stagger: 0.1, duration: 0.72, ease: "power3.out"}, "-=0.42")
            .to(curtain, {autoAlpha: 0, duration: 0.55, ease: "power2.out"}, "-=0.4");
    } else {
        curtain.classList.add("is-hidden");
    }

    window.setTimeout(() => {
        curtain.classList.add("is-hidden");
    }, 900);
}

function animateView(viewName) {
    if (!hasGsap) {
        return;
    }
    const panel = document.getElementById(`${viewName}-view`);
    if (!panel || panel.classList.contains("hidden")) {
        return;
    }
    const nodes = panel.querySelectorAll(".workspace-hero, .summary-ribbon, .results-layout, .gene-top-grid, .canvas-grid, .landing-layout, .section-card, .hero-board, .ribbon-card");
    window.gsap.killTweensOf(nodes);
    window.gsap.fromTo(nodes, {opacity: 0, y: 20}, {opacity: 1, y: 0, duration: 0.55, stagger: 0.035, ease: "power2.out"});
}

function animateDatasetCards() {
    if (!hasGsap) {
        return;
    }
    const cards = document.querySelectorAll(".dataset-card");
    window.gsap.set(cards, {opacity: 0, y: 18});
    window.gsap.to(cards, {opacity: 1, y: 0, duration: 0.45, stagger: 0.04, ease: "power2.out"});
}

function animateTableRows() {
    if (!hasGsap) {
        return;
    }
    const rows = document.querySelectorAll("#results-table-body tr");
    window.gsap.set(rows, {opacity: 0, y: 10});
    window.gsap.to(rows, {opacity: 1, y: 0, duration: 0.28, stagger: 0.03, ease: "power2.out"});
}

function animateImageFrame(frame) {
    if (!hasGsap) {
        return;
    }
    window.gsap.fromTo(frame, {opacity: 0.6, y: 8}, {opacity: 1, y: 0, duration: 0.4, ease: "power2.out"});
}

function bindSurfaceTilt(scope) {
    const surfaces = scope.querySelectorAll ? scope.querySelectorAll(".dataset-card, .section-card, .hero-board, .ribbon-card") : [];
    surfaces.forEach((surface) => {
        if (surface.dataset.tiltBound === "true") {
            return;
        }
        surface.dataset.tiltBound = "true";
        surface.addEventListener("pointermove", (event) => onSurfaceMove(event, surface));
        surface.addEventListener("pointerleave", () => resetSurface(surface));
    });
}

function onSurfaceMove(event, surface) {
    const rect = surface.getBoundingClientRect();
    const px = (event.clientX - rect.left) / rect.width;
    const py = (event.clientY - rect.top) / rect.height;
    const rx = (py - 0.5) * -3;
    const ry = (px - 0.5) * 4;
    surface.style.transform = `perspective(1200px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-2px)`;
}

function resetSurface(surface) {
    surface.style.transform = "";
}

document.addEventListener("DOMContentLoaded", init);
