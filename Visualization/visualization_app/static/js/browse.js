const PAGE_SIZE = 12;
const FOREST_PLOT_WIDTH = 1800;
const FOREST_PLOT_HEIGHT = 1320;
const HEATMAP_PLOT_WIDTH = 1600;
const HEATMAP_PLOT_HEIGHT = 1180;
const QUERY_SESSION_KEY = "nen-mrdb:browse-query-job:v5";
const PLOT_JOB_SESSION_KEY = "nen-mrdb:plot-jobs:v1";
const PLOT_JOB_SESSION_TTL_MS = 23 * 60 * 60 * 1000;
const hasGsap = typeof window.gsap !== "undefined";
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const shouldAnimate = hasGsap && !prefersReducedMotion;

const state = {
    datasets: [],
    selectedDatasetIds: [],
    methods: [],
    query: null,
    result: null,
    page: 1,
    view: "landing",
    loadingQuery: false,
    imageVersion: Date.now(),
    geneContext: null,
    geneFilters: {
        organs: [],
        status: "",
        celltypes: [],
    },
    geneFilterDraft: {
        organs: [],
        status: "",
        celltypes: [],
    },
    geneImageRunId: 0,
    aiChat: {
        contextKey: "",
        messages: [],
        loading: false,
        quotaExhausted: false,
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
        return fetchJson("/api/browse/query", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
    },
    async startQuery(payload) {
        return fetchJson("/api/browse/query-async", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
    },
    async getQueryJob(jobId) {
        return fetchJson(`/api/query-jobs/${encodeURIComponent(jobId)}`);
    },
    async getQueryJobResult(jobId) {
        return fetchJson(`/api/query-jobs/${encodeURIComponent(jobId)}/result`, {cache: "force-cache"});
    },
    async startPlotJob(href) {
        return fetchJson("/api/plot-jobs", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({href}),
        });
    },
    async getPlotJob(jobId) {
        return fetchJson(`/api/plot-jobs/${encodeURIComponent(jobId)}`);
    },
    async getGeneContext(gene, datasetId) {
        return fetchJson(`/api/gene/${encodeURIComponent(gene)}/context?dataset_id=${encodeURIComponent(datasetId)}`);
    },
    async chat(payload) {
        return fetchJson("/api/ai-chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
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

function sleep(ms) {
    return new Promise((resolve) => window.setTimeout(resolve, ms));
}

function normalizePlotSource(src) {
    try {
        const url = new URL(src, window.location.origin);
        url.searchParams.delete("_ts");
        return `${url.pathname}${url.search}`;
    } catch (error) {
        return String(src || "");
    }
}

function readPlotJobCache() {
    try {
        const cache = JSON.parse(sessionStorage.getItem(PLOT_JOB_SESSION_KEY) || "{}");
        return cache && typeof cache === "object" ? cache : {};
    } catch (error) {
        return {};
    }
}

function writePlotJobCache(cache) {
    try {
        sessionStorage.setItem(PLOT_JOB_SESSION_KEY, JSON.stringify(cache));
    } catch (error) {
        console.warn("Unable to persist plot job cache", error);
    }
}

function getCachedPlotJob(src) {
    const key = normalizePlotSource(src);
    const cache = readPlotJobCache();
    const record = cache[key];
    if (!record || !record.job_id || Date.now() - Number(record.saved_at || 0) > PLOT_JOB_SESSION_TTL_MS) {
        delete cache[key];
        writePlotJobCache(cache);
        return null;
    }
    return {
        key,
        job_id: record.job_id,
        assetSrc: `/api/plot-jobs/${encodeURIComponent(record.job_id)}/asset`,
    };
}

function rememberPlotJob(src, jobId) {
    const key = normalizePlotSource(src);
    const cache = readPlotJobCache();
    cache[key] = {job_id: jobId, saved_at: Date.now()};
    writePlotJobCache(cache);
    return `/api/plot-jobs/${encodeURIComponent(jobId)}/asset`;
}

function forgetCachedPlotJob(src) {
    const key = normalizePlotSource(src);
    const cache = readPlotJobCache();
    delete cache[key];
    writePlotJobCache(cache);
}

function saveQuerySnapshot(snapshot) {
    try {
        const slimSnapshot = {
            status: snapshot.status,
            job_id: snapshot.job_id || "",
            kind: snapshot.kind || "",
            query: snapshot.query || null,
            error: snapshot.error || "",
        };
        sessionStorage.setItem(QUERY_SESSION_KEY, JSON.stringify(slimSnapshot));
    } catch (error) {
        console.warn("Unable to persist query snapshot", error);
    }
}

function readQuerySnapshot() {
    try {
        return JSON.parse(sessionStorage.getItem(QUERY_SESSION_KEY) || "null");
    } catch (error) {
        return null;
    }
}

async function restoreQuerySnapshot() {
    const snapshot = readQuerySnapshot();
    if (!snapshot?.query) {
        return;
    }
    state.query = snapshot.query;
    syncGeneInputs(snapshot.query.gene || "");
    if (snapshot.query.dataset_ids?.length) {
        state.selectedDatasetIds = [...snapshot.query.dataset_ids];
    } else if (snapshot.query.dataset_id && snapshot.query.dataset_id !== "all") {
        state.selectedDatasetIds = [snapshot.query.dataset_id];
    } else {
        state.selectedDatasetIds = state.datasets.map((dataset) => dataset.dataset_id);
    }
    renderDatasetCatalog();
    if (snapshot.status === "succeeded" && snapshot.result) {
        state.result = snapshot.result;
        state.page = 1;
        await loadGeneContext();
        renderResultView();
        syncSidebarSnapshot();
        showView("results");
        return;
    }
    if (snapshot.job_id && ["queued", "running", "succeeded"].includes(snapshot.status)) {
        state.loadingQuery = true;
        setQueryBusy(true);
        showToast(snapshot.status === "succeeded" ? "Restoring completed browse query." : "Restored a running browse query.");
        try {
            await pollQueryJob(snapshot.job_id, snapshot.query);
        } catch (error) {
            showToast(`Browse query failed: ${error.message}`);
            state.loadingQuery = false;
            setQueryBusy(false);
        }
    }
}

async function pollQueryJob(jobId, payload) {
    while (true) {
        const job = await api.getQueryJob(jobId);
        saveQuerySnapshot({status: job.status, job_id: jobId, kind: job.kind, query: payload});
        if (job.status === "succeeded") {
            const result = await api.getQueryJobResult(jobId);
            state.query = payload;
            state.result = result;
            state.page = 1;
            await loadGeneContext();
            renderResultView();
            syncSidebarSnapshot();
            showView("results");
            state.loadingQuery = false;
            setQueryBusy(false);
            return;
        }
        if (job.status === "failed") {
            throw new Error(job.error || "Query job failed.");
        }
        await sleep(1200);
    }
}

async function init() {
    try {
        bindEvents();
        bindImageLightbox();
        setQueryBusy(false);

        const [datasetResult, methodResult] = await Promise.allSettled([api.getDatasets(), api.getMethods()]);
        state.datasets = datasetResult.status === "fulfilled" ? datasetResult.value.datasets || [] : [];
        state.methods = methodResult.status === "fulfilled" ? methodResult.value.methods || [] : [];
        if (datasetResult.status !== "fulfilled") {
            showToast(`Dataset loading failed: ${datasetResult.reason.message}`);
        }
        if (methodResult.status !== "fulfilled") {
            showToast(`Method loading failed: ${methodResult.reason.message}`);
        }

        renderDatasetOptions();
        renderMethodOptions();
        renderDatasetCatalog();
        toggleThresholdState();
        syncSidebarSnapshot();
        showView("landing");
        await restoreQuerySnapshot();
    } catch (error) {
        showToast(`Initialization failed: ${error.message}`);
    }
}

function bindEvents() {
    document.getElementById("nav-landing").addEventListener("click", () => showView("landing"));
    document.getElementById("nav-results").addEventListener("click", () => navigateRail("results"));
    document.getElementById("nav-gene").addEventListener("click", () => navigateRail("single-cell"));
    document.getElementById("run-query").addEventListener("click", runQuery);
    document.getElementById("results-run-query").addEventListener("click", runQuery);
    document.getElementById("dataset-select-all").addEventListener("click", selectAllDatasets);
    document.getElementById("results-dataset-select-all").addEventListener("click", selectAllDatasets);
    document.getElementById("dataset-reset").addEventListener("click", resetDatasetSelection);
    bindGeneInput("gene-input");
    bindGeneInput("results-gene-input");
    document.getElementById("dataset-select").addEventListener("change", onDatasetChange);
    document.getElementById("significance-mode").addEventListener("change", toggleThresholdState);
    document.getElementById("significance-mode").addEventListener("change", updateQueryStateBadge);
    document.getElementById("significance-threshold").addEventListener("input", updateQueryStateBadge);
    document.getElementById("back-to-search").addEventListener("click", () => showView("landing"));
    document.getElementById("page-prev").addEventListener("click", () => changePage(-1));
    document.getElementById("page-next").addEventListener("click", () => changePage(1));
    document.getElementById("gene-organ-filter").addEventListener("change", handleGeneMultiSelectChange("organ"));
    document.getElementById("gene-status-filter").addEventListener("change", updateGeneStatusDraft);
    document.getElementById("gene-celltype-filter").addEventListener("change", handleGeneMultiSelectChange("celltype"));
    document.getElementById("gene-organ-apply").addEventListener("click", () => applyGeneFilterGroup("organ"));
    document.getElementById("gene-organ-reset").addEventListener("click", () => resetGeneFilterGroup("organ"));
    document.getElementById("gene-status-apply").addEventListener("click", () => applyGeneFilterGroup("status"));
    document.getElementById("gene-status-reset").addEventListener("click", () => resetGeneFilterGroup("status"));
    document.getElementById("gene-celltype-apply").addEventListener("click", () => applyGeneFilterGroup("celltype"));
    document.getElementById("gene-celltype-reset").addEventListener("click", () => resetGeneFilterGroup("celltype"));
    document.getElementById("ai-chat-send").addEventListener("click", sendAiChatMessage);
    document.getElementById("ai-chat-messages").addEventListener("click", handleAiChatMessageClick);
    const aiChatInput = document.getElementById("ai-chat-input");
    aiChatInput.addEventListener("input", () => autoResizeAiChatInput(aiChatInput));
    aiChatInput.addEventListener("keydown", (event) => {
        if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
            event.preventDefault();
            sendAiChatMessage();
        }
    });
}

function bindGeneInput(elementId) {
    const input = document.getElementById(elementId);
    input.addEventListener("input", () => {
        syncGeneInputs(input.value);
        syncSidebarSnapshot();
        updateQueryStateBadge();
    });
    input.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            runQuery();
        }
    });
}

function syncGeneInputs(value) {
    ["gene-input", "results-gene-input"].forEach((elementId) => {
        const input = document.getElementById(elementId);
        if (input && input.value !== value) {
            input.value = value;
        }
    });
}

function renderDatasetOptions() {
    const select = document.getElementById("dataset-select");
    if (!state.selectedDatasetIds.length && state.datasets.length) {
        state.selectedDatasetIds = state.datasets.map((dataset) => dataset.dataset_id);
    }
    select.innerHTML = state.datasets
        .map((dataset) => `<option value="${escapeHtml(dataset.dataset_id)}">${escapeHtml(datasetBadgeLabel(dataset))}</option>`)
        .join("");
    syncDatasetSelectBridge();
    setText("dataset-count", `${state.datasets.length} records`);
    setText("results-dataset-count", `${state.datasets.length} records`);
    updateQueryStateBadge();
}

function renderDatasetCatalog() {
    renderDatasetCatalogList("dataset-catalog-list");
    renderDatasetCatalogList("results-dataset-catalog-list");
}

function renderDatasetCatalogList(elementId) {
    const list = document.getElementById(elementId);
    if (!list) return;
    const selected = new Set(state.selectedDatasetIds);
    list.innerHTML = state.datasets.map((dataset, index) => {
            const isSelected = selected.has(dataset.dataset_id);
            const hasSC = hasSingleCellData(dataset);
            const scClass = hasSC ? "sc-available" : "sc-unavailable";
            return `
                <article class="dataset-card ${isSelected ? "active" : ""} organ-${escapeHtml(organGroup(dataset))} ${scClass}" style="--item-index:${index}">
                    <button class="catalog-pick" type="button" data-dataset="${escapeHtml(dataset.dataset_id)}" aria-pressed="${isSelected ? "true" : "false"}" aria-label="Toggle ${escapeHtml(datasetBadgeLabel(dataset))}">
                        <div class="dataset-copy">
                            <div class="dataset-name" title="${escapeHtml(organDisplayName(dataset))}">${escapeHtml(organDisplayName(dataset))}</div>
                        </div>
                        <div class="dataset-meta-row">
                            <span class="dataset-chip">${escapeHtml(datasetSourceLabel(dataset))}</span>
                            <span class="dataset-chip">${escapeHtml(datasetTag(dataset))}</span>
                        </div>
                        <div class="dataset-footer">
                            <span class="dataset-sc-badge ${scClass}">${hasSC ? "SC Data +" : "SC Data -"}</span>
                            <span class="meta-chip ${isSelected ? "is-selected" : "is-idle"}">${isSelected ? "Selected" : "Select"}</span>
                        </div>
                    </button>
                </article>
            `;
        }).join("");

    list.querySelectorAll(".catalog-pick").forEach((button) => {
        button.addEventListener("click", () => {
            toggleDatasetSelection(button.dataset.dataset);
        });
    });
}

function renderMethodOptions() {
    const container = document.getElementById("method-options");
    container.innerHTML = ["ALL", ...state.methods]
        .map((method, index) => `
            <label class="method-option">
                <input type="checkbox" name="method" value="${escapeHtml(method)}" ${index === 0 ? "checked" : ""}>
                <span>${escapeHtml(method)}</span>
            </label>
        `)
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
            if (node.value !== "ALL") node.checked = false;
        });
        updateQueryStateBadge();
        return;
    }
    if (changed.value !== "ALL" && changed.checked) {
        all.find((node) => node.value === "ALL").checked = false;
    }
    if (!all.some((node) => node.value !== "ALL" && node.checked)) {
        all.find((node) => node.value === "ALL").checked = true;
    }
    updateQueryStateBadge();
}

function onDatasetChange() {
    state.result = null;
    const selected = document.getElementById("dataset-select").value;
    state.selectedDatasetIds = selected ? [selected] : [];
    renderDatasetCatalog();
    syncSidebarSnapshot();
    updateQueryStateBadge();
}

function collectQueryPayload() {
    const significanceMode = document.getElementById("significance-mode").value;
    const datasetIds = normalizedSelectedDatasetIds();
    const allSelected = datasetIds.length === state.datasets.length;
    return {
        gene: currentGeneValue(),
        dataset_id: allSelected ? "all" : datasetIds[0] || "",
        dataset_ids: allSelected ? [] : datasetIds,
        significance_mode: significanceMode,
        significance_threshold: significanceMode === "none" ? null : Number(document.getElementById("significance-threshold").value),
        methods: [...document.querySelectorAll('input[name="method"]:checked')].map((node) => node.value),
    };
}

async function runQuery() {
    const payload = collectQueryPayload();
    if (!payload.gene) {
        showToast("Enter a gene name first.");
        document.getElementById(state.view === "landing" ? "gene-input" : "results-gene-input").focus();
        return;
    }
    if (!payload.dataset_id && !payload.dataset_ids.length) {
        showToast("Select at least one dataset.");
        return;
    }
    try {
        state.loadingQuery = true;
        setQueryBusy(true);
        state.query = payload;
        const job = await api.startQuery(payload);
        saveQuerySnapshot({status: job.status, job_id: job.job_id, query: payload, result: null});
        await pollQueryJob(job.job_id, payload);
    } catch (error) {
        showToast(`Browse query failed: ${error.message}`);
        saveQuerySnapshot({status: "failed", query: payload, error: error.message});
        state.loadingQuery = false;
        setQueryBusy(false);
    } finally {
        if (!state.loadingQuery) {
            setQueryBusy(false);
        }
    }
}

async function loadGeneContext() {
    const contextDataset = firstSingleCellDatasetId() || normalizedSelectedDatasetIds().find((datasetId) => hasSingleCellData(findDataset(datasetId))) || state.datasets[0]?.dataset_id;
    if (!contextDataset) {
        state.geneContext = null;
        return;
    }
    state.geneContext = await api.getGeneContext(state.query.gene, contextDataset);
    state.geneFilters.organs = [];
    state.geneFilters.status = "";
    state.geneFilters.celltypes = [];
    state.geneFilterDraft.organs = [];
    state.geneFilterDraft.status = "";
    state.geneFilterDraft.celltypes = [];
}

function firstSingleCellDatasetId() {
    const rows = state.result?.rows || [];
    const rowWithOrgan = rows.find((row) => row.default_organ);
    return rowWithOrgan?.dataset_id || "";
}

function renderResultView() {
    const rows = state.result?.rows || [];
    const datasetCount = new Set(rows.map((row) => row.dataset_id).filter(Boolean)).size;
    document.getElementById("results-title").textContent = `${state.query.gene} MR evidence`;
    document.getElementById("query-summary").textContent = `${scopeLabelForQuery(state.query)} / ${state.query.significance_mode} / ${state.result.row_count} rows`;
    document.getElementById("summary-gene").textContent = state.query.gene;
    document.getElementById("summary-row-count").textContent = String(state.result.row_count);
    document.getElementById("summary-dataset-count").textContent = String(datasetCount);
    setDownloadLink("result-csv-download", state.result.csv_href, "browse_mr_results.csv");
    setDownloadLink("result-excel-download", state.result.excel_href, "browse_mr_results.xlsx");
    updateAiReportDownloadLink();
    refreshAiChatForCurrentContext();
    renderTablePage();
    syncResultFigures();
    renderGenePanel();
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
        ? pageRows.map((row) => `
            <tr>
                <td>${renderBrowseDatasetTableCell(row)}</td>
                <td><button class="gene-link" type="button" data-jump-single-cell>${safe(row.gene)}</button></td>
                <td>${safe(row.method)}</td>
                <td>${formatNumber(row.beta)}</td>
                <td>${formatNumber(row.se)}</td>
                <td>${formatNumber(row.or)}</td>
                <td>${formatNumber(row.or_lci95)}</td>
                <td>${formatNumber(row.or_uci95)}</td>
                <td>${formatNumber(row.pval)}</td>
                <td>${formatNumber(row.fdr)}</td>
                <td>${formatNumber(row.heterogeneity_pval)}</td>
                <td>${formatNumber(row.pleiotropy_pval)}</td>
                <td>${formatNumber(row.mrpresso_pval)}</td>
                <td>${safe(row.nsnp)}</td>
                <td>${safe(row.nen_cancer_type || row.outcome)}</td>
            </tr>
        `).join("")
        : '<tr><td colspan="15">No rows matched the current filter.</td></tr>';

    body.querySelectorAll("[data-jump-single-cell]").forEach((button) => {
        button.addEventListener("click", () => navigateRail("single-cell"));
    });

    document.getElementById("page-indicator").textContent = `Page ${state.page} / ${totalPages}`;
    document.getElementById("results-window-range").textContent = `Rows ${visibleStart}-${visibleEnd}`;
    document.getElementById("page-prev").disabled = state.page <= 1;
    document.getElementById("page-next").disabled = state.page >= totalPages;
    animateTableRows();
}

function changePage(delta) {
    if (!state.result) return;
    state.page += delta;
    renderTablePage();
}

function syncResultFigures() {
    refreshImageVersion();
    const forestWebp = buildBrowsePlotUrl("forest", "webp");
    const heatmapWebp = buildBrowsePlotUrl("heatmap", "webp");
    const forestPng = buildBrowsePlotUrl("forest", "png");
    const heatmapPng = buildBrowsePlotUrl("heatmap", "png");
    setImageLink("mr-forest-image", forestWebp, state.imageVersion);
    setDownloadLink("forest-download-png", forestPng, "browse_forest.png");
    const forestPdf = buildBrowsePlotUrl("forest", "pdf");
    setDownloadLink("forest-download-pdf", forestPdf, "browse_forest.pdf");
    setPlotDownloadTargets("mr-forest-image", "forest-download-png", "forest-download-pdf", "browse_forest", forestPdf);
    setImageLink("mr-heatmap-image", heatmapWebp, state.imageVersion);
    setDownloadLink("heatmap-download-png", heatmapPng, "browse_heatmap.png");
    const heatmapPdf = buildBrowsePlotUrl("heatmap", "pdf");
    setDownloadLink("heatmap-download-pdf", heatmapPdf, "browse_heatmap.pdf");
    setPlotDownloadTargets("mr-heatmap-image", "heatmap-download-png", "heatmap-download-pdf", "browse_heatmap", heatmapPdf);
}

function buildBrowsePlotUrl(plotType, format = "png") {
    const datasetIds = normalizedSelectedDatasetIds();
    const allSelected = datasetIds.length === state.datasets.length;
    const params = new URLSearchParams({
        gene: state.query.gene,
        dataset_id: allSelected ? "all" : datasetIds[0] || state.query.dataset_id || "",
        significance_mode: state.query.significance_mode,
        methods: state.query.methods.join(","),
        width: String(plotType === "forest" ? FOREST_PLOT_WIDTH : HEATMAP_PLOT_WIDTH),
        height: String(plotType === "forest" ? FOREST_PLOT_HEIGHT : HEATMAP_PLOT_HEIGHT),
    });
    if (!allSelected) {
        params.set("dataset_ids", datasetIds.join(","));
    }
    if (state.query.significance_threshold !== null && state.query.significance_threshold !== undefined && state.query.significance_threshold !== "") {
        params.set("significance_threshold", String(state.query.significance_threshold));
    }
    return `/api/browse/plots/${plotType}.${format}?${params.toString()}`;
}

function renderGenePanel() {
    if (!state.geneContext) {
        clearGeneImages();
        return;
    }
    state.geneFilterDraft.organs = [...state.geneFilters.organs];
    state.geneFilterDraft.status = state.geneFilters.status;
    state.geneFilterDraft.celltypes = [...state.geneFilters.celltypes];
    renderGeneFilterControls();
    renderGeneMeta();
    const emptyState = document.getElementById("gene-empty-state");
    if (!state.geneContext.gene_available) {
        emptyState.textContent = "Single-cell atlas does not contain this gene.";
        emptyState.classList.remove("hidden");
    } else {
        emptyState.classList.add("hidden");
    }
    updateGeneFilterSummary();
    updateGeneImages();
}

function renderGeneMeta() {
    const pills = [
        `Gene in atlas: ${state.geneContext.gene_available ? "Yes" : "No"}`,
        `Organ options: ${state.geneContext.organ_options.length}`,
        `Status options: ${state.geneContext.status_options.length}`,
        `Celltype options: ${state.geneContext.celltype_options.length}`,
    ];
    document.getElementById("gene-meta-pills").innerHTML = pills.map((pill) => `<span class="meta-pill">${escapeHtml(pill)}</span>`).join("");
}

function renderGeneFilterControls() {
    renderMultiSelectPicker("gene-organ-filter", state.geneContext.organ_options, state.geneFilterDraft.organs, "Add organ");
    renderSelect("gene-status-filter", state.geneContext.status_options, state.geneFilterDraft.status, true, "");
    renderMultiSelectPicker("gene-celltype-filter", state.geneContext.celltype_options, state.geneFilterDraft.celltypes, "Add celltype");
    renderSelectionPool("gene-organ-selected", state.geneFilterDraft.organs, "organ");
    renderStatusPool(state.geneFilterDraft.status);
    renderSelectionPool("gene-celltype-selected", state.geneFilterDraft.celltypes, "celltype");
}

function renderSelect(elementId, values, selectedValue, includeAny, fallbackValue) {
    const select = document.getElementById(elementId);
    const options = includeAny ? ['<option value="">Any</option>'] : [];
    for (const value of values) {
        options.push(`<option value="${escapeHtml(value)}" ${value === selectedValue ? "selected" : ""}>${escapeHtml(value)}</option>`);
    }
    select.innerHTML = options.join("");
    select.value = selectedValue || fallbackValue;
}

function renderMultiSelectPicker(elementId, values, selectedValues, label) {
    const remaining = values.filter((value) => !selectedValues.includes(value));
    document.getElementById(elementId).innerHTML = [
        `<option value="">${escapeHtml(label)}</option>`,
        ...remaining.map((value) => `<option value="${escapeHtml(value)}">${escapeHtml(value)}</option>`),
    ].join("");
}

function renderSelectionPool(elementId, values, kind) {
    const node = document.getElementById(elementId);
    if (!values.length) {
        node.innerHTML = `<span class="multi-select-empty">No ${escapeHtml(kind)} selected</span>`;
        return;
    }
    node.innerHTML = values.map((value) => `
        <button class="meta-pill multi-select-chip" data-filter-kind="${kind}" data-filter-value="${escapeHtml(value)}" type="button">
            <span>${escapeHtml(value)}</span>
            <strong aria-hidden="true">x</strong>
        </button>
    `).join("");
    node.querySelectorAll(".multi-select-chip").forEach((button) => {
        button.addEventListener("click", () => removeGeneMultiSelectValue(button.dataset.filterKind, button.dataset.filterValue));
    });
}

function renderStatusPool(selectedValue) {
    const node = document.getElementById("gene-status-selected");
    if (!selectedValue) {
        node.innerHTML = '<span class="multi-select-empty">No status selected</span>';
        return;
    }
    node.innerHTML = `
        <button class="meta-pill multi-select-chip" data-filter-kind="status" data-filter-value="${escapeHtml(selectedValue)}" type="button">
            <span>${escapeHtml(selectedValue)}</span>
            <strong aria-hidden="true">x</strong>
        </button>
    `;
    node.querySelector(".multi-select-chip")?.addEventListener("click", () => resetGeneFilterGroup("status"));
}

function handleGeneMultiSelectChange(kind) {
    return () => {
        const elementId = kind === "organ" ? "gene-organ-filter" : "gene-celltype-filter";
        const selectedValue = document.getElementById(elementId).value;
        if (!selectedValue) return;
        const key = kind === "organ" ? "organs" : "celltypes";
        if (!state.geneFilterDraft[key].includes(selectedValue)) {
            state.geneFilterDraft[key] = [...state.geneFilterDraft[key], selectedValue];
        }
        renderGeneFilterControls();
    };
}

function updateGeneStatusDraft() {
    state.geneFilterDraft.status = document.getElementById("gene-status-filter").value;
    renderStatusPool(state.geneFilterDraft.status);
}

function removeGeneMultiSelectValue(kind, value) {
    if (kind === "status") {
        state.geneFilterDraft.status = "";
    } else {
        const key = kind === "organ" ? "organs" : "celltypes";
        state.geneFilterDraft[key] = state.geneFilterDraft[key].filter((item) => item !== value);
    }
    renderGeneFilterControls();
}

function resetGeneFilterGroup(kind) {
    if (kind === "status") {
        state.geneFilterDraft.status = "";
    } else {
        state.geneFilterDraft[kind === "organ" ? "organs" : "celltypes"] = [];
    }
    renderGeneFilterControls();
}

function applyGeneFilterGroup(kind) {
    if (kind === "status") {
        state.geneFilters.status = state.geneFilterDraft.status;
    } else {
        const key = kind === "organ" ? "organs" : "celltypes";
        state.geneFilters[key] = [...state.geneFilterDraft[key]];
    }
    updateGeneFilterSummary();
    updateGeneImages();
}

function updateGeneImages() {
    updateAiReportDownloadLink();
    refreshAiChatForCurrentContext();
    if (!state.geneContext?.gene_available) {
        state.geneImageRunId += 1;
        clearGeneImages();
        return;
    }
    const params = new URLSearchParams();
    appendGeneMultiParams(params, "organ", state.geneFilters.organs, "ALL");
    if (state.geneFilters.status) params.set("status", state.geneFilters.status);
    appendGeneMultiParams(params, "celltype", state.geneFilters.celltypes, "");
    const base = `/api/gene/${encodeURIComponent(state.query.gene)}`;
    queueGeneImageLoads([
        prepareGenePlotAsset(base, "feature", "gene-feature-image", params),
        prepareGenePlotAsset(base, "density", "gene-density-image", params),
        prepareGenePlotAsset(base, "organ", "gene-organ-image", params),
        prepareGenePlotAsset(base, "status", "gene-status-image", params),
        prepareGenePlotAsset(base, "celltype", "gene-celltype-image", params),
        prepareGenePlotAsset(base, "status_compare", "gene-status-compare-image", params),
    ]);
}

function prepareGenePlotAsset(base, plotName, imageId, params) {
    const assetBase = `${base}/plots/${plotName}`;
    const plotParams = new URLSearchParams(params);
    if (plotName === "status_compare") {
        plotParams.set("summary", "mean");
    }
    const query = plotParams.toString();
    const pngHref = `${assetBase}.png?${query}`;
    const webpHref = `${assetBase}.webp?${query}`;
    const pdfHref = `${assetBase}.pdf?${query}`;
    setDownloadLink(`${imageId.replace("-image", "")}-download-png`, pngHref, `${state.query.gene}_${plotName}.png`);
    setDownloadLink(`${imageId.replace("-image", "")}-download-pdf`, pdfHref, `${state.query.gene}_${plotName}.pdf`);
    setPlotDownloadTargets(
        imageId,
        `${imageId.replace("-image", "")}-download-png`,
        `${imageId.replace("-image", "")}-download-pdf`,
        `${state.query.gene}_${plotName}`,
        pdfHref,
    );
    return {imageId, src: webpHref};
}

function appendGeneMultiParams(params, key, values, emptyFallback) {
    if (Array.isArray(values) && values.length) {
        values.forEach((value) => params.append(key, value));
        return;
    }
    if (emptyFallback) params.set(key, emptyFallback);
}

async function queueGeneImageLoads(loads) {
    const runId = ++state.geneImageRunId;
    const concurrency = 2;
    for (let idx = 0; idx < loads.length; idx += concurrency) {
        if (runId !== state.geneImageRunId) return;
        const batch = loads.slice(idx, idx + concurrency);
        await Promise.all(batch.map((load) => loadGeneImage(load, runId)));
    }
}

function loadGeneImage(load, runId) {
    return new Promise((resolve) => {
        if (runId !== state.geneImageRunId) {
            resolve();
            return;
        }
        setImageLink(load.imageId, load.src, state.imageVersion, resolve);
    });
}

function clearGeneImages() {
    [
        "gene-feature-image",
        "gene-density-image",
        "gene-organ-image",
        "gene-status-image",
        "gene-celltype-image",
        "gene-status-compare-image",
    ].forEach((imageId) => {
        const image = document.getElementById(imageId);
        image.removeAttribute("src");
        image.dataset.fullsrc = "";
        image.closest("[data-media-frame]")?.classList.remove("is-loading", "is-loaded");
    });
}

function showView(viewName) {
    state.view = viewName;
    document.body.dataset.view = viewName;
    document.getElementById("landing-view").classList.toggle("hidden", viewName !== "landing");
    document.getElementById("results-view").classList.toggle("hidden", viewName === "landing");
    if (viewName === "single-cell") {
        document.getElementById("single-cell-view")?.scrollIntoView({behavior: shouldAnimate ? "smooth" : "auto", block: "start"});
    }
    updateRail();
    animateView(viewName);
}

function navigateRail(targetView) {
    if (!state.result) {
        showToast("Run a query first.");
        return;
    }
    showView(targetView);
}

function updateRail() {
    const active = state.view === "landing" ? "nav-landing" : state.view === "single-cell" ? "nav-gene" : "nav-results";
    ["nav-landing", "nav-results", "nav-gene"].forEach((id) => document.getElementById(id).classList.toggle("active", id === active));
    document.getElementById("nav-results").disabled = !state.result;
    document.getElementById("nav-gene").disabled = !state.result;
}

function setQueryBusy(busy) {
    const button = document.getElementById("run-query");
    const resultsButton = document.getElementById("results-run-query");
    const badge = document.getElementById("query-state-badge");
    document.body.dataset.busy = busy ? "true" : "false";
    button.disabled = busy;
    button.textContent = busy ? "Running..." : "Run Browse Query";
    resultsButton.disabled = busy;
    resultsButton.textContent = busy ? "Running..." : "Run Browse Query";
    badge.textContent = busy ? "Running" : buildIdleBadgeText();
    badge.classList.toggle("busy", busy);
}

function syncSidebarSnapshot() {
    const gene = currentGeneValue() || "-";
    document.getElementById("active-gene-label").textContent = gene;
    document.getElementById("matched-rows").textContent = state.result ? String(state.result.row_count) : "0";
    document.getElementById("active-scope-label").textContent = scopeLabelForSelectedDatasets();
}

function toggleThresholdState() {
    const mode = document.getElementById("significance-mode").value;
    document.getElementById("significance-threshold").disabled = mode === "none";
}

function updateQueryStateBadge() {
    if (!state.loadingQuery) {
        document.getElementById("query-state-badge").textContent = buildIdleBadgeText();
    }
}

function buildIdleBadgeText() {
    const gene = currentGeneValue() || "Gene";
    return `${gene} / ${scopeLabelForSelectedDatasets().slice(0, 18)}`;
}

function currentGeneValue() {
    const active = document.activeElement;
    if (active?.id === "results-gene-input" || active?.id === "gene-input") {
        return active.value.trim();
    }
    return (document.getElementById("results-gene-input")?.value || document.getElementById("gene-input")?.value || "").trim();
}

function setText(elementId, text) {
    const node = document.getElementById(elementId);
    if (node) node.textContent = text;
}

function updateGeneFilterSummary() {
    document.getElementById("gene-current-organ").textContent = `Organ: ${state.geneFilters.organs.length ? state.geneFilters.organs.join(", ") : "Any"}`;
    document.getElementById("gene-current-status").textContent = `Status: ${state.geneFilters.status || "Any"}`;
    document.getElementById("gene-current-celltype").textContent = `Celltype: ${state.geneFilters.celltypes.length ? state.geneFilters.celltypes.join(", ") : "Any"}`;
}

function setImageLink(imageId, src, version = state.imageVersion, onComplete = null) {
    const image = document.getElementById(imageId);
    const frame = image.closest("[data-media-frame]");
    const cacheBust = version || Date.now();
    const canonicalSrc = normalizePlotSource(src);
    if (image.dataset.plotSource === canonicalSrc && image.complete && image.naturalWidth > 0) {
        frame?.classList.add("is-loaded");
        frame?.classList.remove("is-loading");
        finishImageCallback(onComplete);
        return;
    }
    const requestKey = `${canonicalSrc}|${cacheBust}`;
    image.dataset.plotRequestKey = requestKey;
    image.dataset.plotSource = canonicalSrc;
    image.onload = null;
    image.onerror = null;
    frame?.classList.remove("is-loaded");
    frame?.classList.add("is-loading");
    const cached = getCachedPlotJob(src);
    if (cached) {
        assignImageSource(image, frame, cached.assetSrc, onComplete, () => {
            forgetCachedPlotJob(src);
            loadAsyncImage(image, frame, src, cacheBust, requestKey, onComplete);
        });
        return;
    }
    loadAsyncImage(image, frame, src, cacheBust, requestKey, onComplete);
}

async function loadAsyncImage(image, frame, src, cacheBust, requestKey, onComplete) {
    try {
        const job = await api.startPlotJob(src);
        while (true) {
            if (image.dataset.plotRequestKey !== requestKey) {
                finishImageCallback(onComplete);
                return;
            }
            const status = await api.getPlotJob(job.job_id);
            if (status.status === "succeeded") {
                assignImageSource(image, frame, rememberPlotJob(src, job.job_id), onComplete);
                return;
            }
            if (status.status === "failed") {
                throw new Error(status.error || "Plot job failed.");
            }
            await sleep(1000);
        }
    } catch (error) {
        console.warn("Async plot render failed; falling back to direct image load", error);
        const fallback = src.includes("?") ? `${src}&_ts=${cacheBust}` : `${src}?_ts=${cacheBust}`;
        assignImageSource(image, frame, fallback, onComplete);
    }
}

function assignImageSource(image, frame, src, onComplete = null, onError = null) {
    image.onload = () => {
        frame?.classList.add("is-loaded");
        frame?.classList.remove("is-loading");
        syncLoadedImageDownloadLinks(image);
        finishImageCallback(onComplete);
    };
    image.onerror = () => {
        frame?.classList.remove("is-loading");
        if (typeof onError === "function") {
            onError();
            return;
        }
        finishImageCallback(onComplete);
    };
    image.src = src;
    image.dataset.fullsrc = src;
    if (image.complete && image.naturalWidth > 0) image.onload();
}

function finishImageCallback(onComplete) {
    if (typeof onComplete === "function") onComplete();
}


function updateAiReportDownloadLink() {
    if (!state.query?.gene) {
        return;
    }
    const params = new URLSearchParams({
        gene: state.query.gene,
        dataset_id: state.query.dataset_id || "all",
        significance_mode: state.query.significance_mode,
        methods: state.query.methods.join(","),
    });
    if (state.query.dataset_ids?.length) {
        params.set("dataset_ids", state.query.dataset_ids.join(","));
    }
    if (state.query.significance_threshold !== null && state.query.significance_threshold !== undefined && state.query.significance_threshold !== "") {
        params.set("significance_threshold", String(state.query.significance_threshold));
    }
    appendGeneMultiParams(params, "organ", state.geneFilters.organs, "ALL");
    if (state.geneFilters.status) {
        params.set("status", state.geneFilters.status);
    }
    appendGeneMultiParams(params, "celltype", state.geneFilters.celltypes, "");
    setDownloadLink(
        "ai-report-download",
        `/api/browse/export.md?${params.toString()}`,
        `NENIA_gene_browse_${safeFilenameToken(state.query.gene)}.md`,
    );
}

function buildAiChatParams() {
    if (!state.query?.gene) {
        return null;
    }
    const params = {
        gene: state.query.gene,
        dataset_id: state.query.dataset_id || "all",
        dataset_ids: state.query.dataset_ids || [],
        significance_mode: state.query.significance_mode,
        methods: state.query.methods,
        organ: state.geneFilters.organs,
        status: state.geneFilters.status || "",
        celltype: state.geneFilters.celltypes,
    };
    if (state.query.significance_threshold !== null && state.query.significance_threshold !== undefined && state.query.significance_threshold !== "") {
        params.significance_threshold = state.query.significance_threshold;
    }
    return params;
}

function aiChatHasInterpretation() {
    return state.aiChat.messages.some((message) => message.role === "assistant");
}

function setAiChatComposerMode(mode) {
    const input = document.getElementById("ai-chat-input");
    const label = document.getElementById("ai-chat-input-label");
    const button = document.getElementById("ai-chat-send");
    if (!input) {
        return;
    }
    const blocked = Boolean(state.aiChat.quotaExhausted);
    const followUp = mode === "follow-up";
    input.readOnly = !followUp || blocked;
    input.disabled = blocked;
    input.value = followUp ? "" : "Interpret the analysis results.";
    input.placeholder = followUp && !blocked ? "Ask a follow-up question about this result." : "";
    if (label) {
        label.textContent = followUp ? "Follow-up question" : "Report interpretation request";
    }
    if (button && !state.aiChat.loading) {
        button.disabled = blocked;
    }
    autoResizeAiChatInput(input);
}

function refreshAiChatForCurrentContext() {
    const params = buildAiChatParams();
    const contextKey = params ? JSON.stringify(params) : "";
    if (!params || contextKey === state.aiChat.contextKey) {
        return;
    }
    state.aiChat.contextKey = contextKey;
    state.aiChat.messages = [];
    renderAiChatMessages();
    setAiChatComposerMode("fixed");
    if (!state.aiChat.quotaExhausted) {
        setAiChatStatus("Ready. Click Send to interpret the current result.");
    }
}

async function sendAiChatMessage() {
    const params = buildAiChatParams();
    if (!params || state.aiChat.loading || state.aiChat.quotaExhausted) {
        return;
    }
    const followUp = aiChatHasInterpretation();
    const input = document.getElementById("ai-chat-input");
    const question = followUp && input ? input.value.trim() : "";
    if (followUp && !question) {
        setAiChatStatus("Enter a follow-up question about this result.");
        return;
    }
    if (followUp) {
        state.aiChat.messages.push({role: "user", content: question});
        input.value = "";
        autoResizeAiChatInput(input);
    }
    state.aiChat.loading = true;
    setAiChatBusy(true);
    const started = Date.now();
    const updateStatus = () => setAiChatStatus("Thinking about your report... " + Math.floor((Date.now() - started) / 1000) + " s");
    updateStatus();
    const progressTimer = window.setInterval(updateStatus, 1000);
    renderAiChatMessages();
    try {
        const response = await api.chat({
            module: "browse",
            params,
            messages: followUp ? state.aiChat.messages : [],
        });
        window.clearInterval(progressTimer);
        setAiChatStatus("Preparing the answer for display...");
        await new Promise(resolve => window.setTimeout(resolve, 0));
        if (!followUp) {
            state.aiChat.messages.push({role: "user", content: "Interpret the analysis results."});
        }
        state.aiChat.messages.push({role: "assistant", content: response.message});
        state.aiChat.quotaExhausted = response.remaining === 0;
        setAiChatComposerMode("follow-up");
        setAiChatStatus(response.remaining === 0
            ? "Daily limit reached. You can still download your answer or export the report."
            : "Ask a follow-up question about this result.");
    } catch (error) {
        if (followUp && state.aiChat.messages.at(-1)?.role === "user") {
            state.aiChat.messages.pop();
            if (input) {
                input.value = question;
                autoResizeAiChatInput(input);
            }
        }
        setAiChatStatus(`AI interpretation failed: ${cleanErrorMessage(error.message)}`);
    } finally {
        window.clearInterval(progressTimer);
        state.aiChat.loading = false;
        setAiChatBusy(false);
        renderAiChatMessages();
    }
}

function renderAiChatMessages() {
    const container = document.getElementById("ai-chat-messages");
    if (!container) {
        return;
    }
    const messages = state.aiChat.messages.length
        ? state.aiChat.messages.map(renderAiChatMessage).join("")
        : renderAiChatMessage({role: "assistant", content: "Click Send to interpret the current analysis result."});
    container.innerHTML = `${messages}${state.aiChat.loading ? renderAiChatTypingIndicator() : ""}`;
    container.scrollTop = container.scrollHeight;
}

function renderAiChatMessage(message, index = -1) {
    const isUser = message.role === "user";
    const copyButton = !isUser && index >= 0
        ? `<button class="ai-chat-copy" type="button" data-ai-chat-copy-index="${index}" aria-label="Copy AI response"><span aria-hidden="true"></span></button>`
        : "";
    return `
        <article class="ai-chat-message ${isUser ? "user" : "assistant"}">
            <span class="ai-chat-avatar" aria-hidden="true">${isUser ? "U" : "AI"}</span>
            <div class="ai-chat-bubble">
                ${copyButton}
                <span class="ai-chat-role">${isUser ? "You" : "AI"}</span>
                <p>${escapeHtml(message.content)}</p>
                ${!isUser && index >= 0 ? `<button type="button" data-export-answer="${index}">Download answer (.md)</button>` : ""}
            </div>
        </article>
    `;
}

function renderAiChatTypingIndicator() {
    return `
        <article class="ai-chat-message assistant ai-chat-typing-message" aria-label="AI is typing">
            <span class="ai-chat-avatar" aria-hidden="true">AI</span>
            <div class="ai-chat-bubble ai-chat-typing-bubble">
                <span class="ai-chat-role">AI</span>
                <span class="ai-chat-typing-dots" aria-hidden="true">
                    <span></span>
                    <span></span>
                    <span></span>
                </span>
            </div>
        </article>
    `;
}

function autoResizeAiChatInput(input) {
    if (!input) {
        return;
    }
    input.style.height = "auto";
    input.style.height = `${Math.min(input.scrollHeight, 180)}px`;
}

async function handleAiChatMessageClick(event) {
    const download = event.target.closest("[data-export-answer]");
    if (download) {
        const index = Number(download.dataset.exportAnswer);
        const answer = state.aiChat.messages[index];
        if (answer?.role === "assistant") {
            const url = URL.createObjectURL(new Blob([answer.content], {type: "text/markdown;charset=utf-8"}));
            const link = document.createElement("a");
            link.href = url;
            link.download = `NENIA_browse_answer_${index + 1}.md`;
            link.click();
            window.setTimeout(() => URL.revokeObjectURL(url), 1000);
        }
        return;
    }
    const copyButton = event.target.closest("[data-ai-chat-copy-index]");
    if (!copyButton) {
        return;
    }
    const index = Number(copyButton.dataset.aiChatCopyIndex);
    const message = state.aiChat.messages[index];
    if (!message || message.role === "user") {
        return;
    }
    try {
        await copyTextToClipboard(message.content);
        copyButton.classList.add("copied");
        setAiChatStatus("AI response copied.");
        window.setTimeout(() => copyButton.classList.remove("copied"), 900);
    } catch (error) {
        setAiChatStatus("Copy failed. Select the text manually.");
    }
}

async function copyTextToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return;
    }
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.top = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    const copied = document.execCommand("copy");
    textarea.remove();
    if (!copied) {
        throw new Error("Copy command failed");
    }
}

function setAiChatBusy(busy) {
    const button = document.getElementById("ai-chat-send");
    const input = document.getElementById("ai-chat-input");
    const blocked = Boolean(state.aiChat.quotaExhausted);
    if (button) {
        button.disabled = busy || blocked;
        button.textContent = busy ? "Sending..." : "Send";
    }
    if (input) {
        input.disabled = busy || blocked;
    }
}

function setAiChatStatus(message) {
    const status = document.getElementById("ai-chat-status");
    if (status) {
        status.textContent = message;
    }
}

function cleanErrorMessage(message) {
    try {
        const parsed = JSON.parse(message);
        return parsed.detail || message;
    } catch (error) {
        return message;
    }
}

function safeFilenameToken(value) {
    return String(value || "query").replace(/[^A-Za-z0-9_.-]+/g, "_").replace(/^_+|_+$/g, "") || "query";
}

function setDownloadLink(linkId, href, filename) {
    const link = document.getElementById(linkId);
    if (!link) return;
    link.href = href;
    link.setAttribute("download", filename);
}

function setPlotDownloadTargets(imageId, pngLinkId, pdfLinkId, filenameStem, pdfHref = "") {
    const image = document.getElementById(imageId);
    if (!image) return;
    image.dataset.downloadPngId = pngLinkId;
    image.dataset.downloadPdfId = pdfLinkId;
    image.dataset.downloadFilenameStem = filenameStem;
    image.dataset.downloadPdfHref = pdfHref;
    syncLoadedImageDownloadLinks(image);
}

function syncLoadedImageDownloadLinks(image) {
    const stem = image.dataset.downloadFilenameStem;
    if (!stem || !image.dataset.fullsrc) return;
    setDownloadLink(image.dataset.downloadPngId, deriveImageDownloadHref(image.dataset.fullsrc, "png"), `${stem}.png`);
    setDownloadLink(image.dataset.downloadPdfId, image.dataset.downloadPdfHref || deriveImageDownloadHref(image.dataset.fullsrc, "pdf"), `${stem}.pdf`);
}

function deriveImageDownloadHref(src, format) {
    try {
        const url = new URL(src, window.location.origin);
        url.searchParams.delete("_ts");
        if (/\/api\/plot-jobs\/[^/]+\/asset$/.test(url.pathname)) {
            url.searchParams.set("fmt", format);
        } else {
            url.pathname = url.pathname.replace(/\.(png|webp|pdf)$/i, `.${format}`);
        }
        return `${url.pathname}${url.search}`;
    } catch (error) {
        return src;
    }
}

function bindImageLightbox() {
    const modal = document.getElementById("image-lightbox");
    const closeButton = document.getElementById("lightbox-close");
    document.querySelectorAll(".media-frame img").forEach((image) => {
        image.addEventListener("dblclick", () => openImageLightbox(image));
    });
    closeButton.addEventListener("click", closeImageLightbox);
    modal.addEventListener("click", (event) => {
        if (event.target === modal) closeImageLightbox();
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") closeImageLightbox();
    });
}

function openImageLightbox(sourceImage) {
    const src = sourceImage.dataset.fullsrc || sourceImage.currentSrc || sourceImage.src;
    if (!src) return;
    document.getElementById("lightbox-image").src = src;
    document.getElementById("lightbox-caption").textContent = sourceImage.alt || "Expanded figure";
    const modal = document.getElementById("image-lightbox");
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
}

function closeImageLightbox() {
    const modal = document.getElementById("image-lightbox");
    modal.classList.add("hidden");
    modal.setAttribute("aria-hidden", "true");
}

function refreshImageVersion() {
    state.imageVersion = Date.now();
}

function toggleDatasetSelection(datasetId) {
    const selected = new Set(state.selectedDatasetIds);
    if (selected.size === state.datasets.length) {
        selected.clear();
        selected.add(datasetId);
    } else if (selected.has(datasetId)) {
        selected.delete(datasetId);
    } else {
        selected.add(datasetId);
    }
    state.selectedDatasetIds = state.datasets
        .map((dataset) => dataset.dataset_id)
        .filter((id) => selected.has(id));
    state.result = null;
    syncDatasetSelectBridge();
    renderDatasetCatalog();
    syncSidebarSnapshot();
    updateQueryStateBadge();
}

function selectAllDatasets() {
    state.selectedDatasetIds = state.datasets.map((dataset) => dataset.dataset_id);
    state.result = null;
    syncDatasetSelectBridge();
    renderDatasetCatalog();
    syncSidebarSnapshot();
    updateQueryStateBadge();
}

function resetDatasetSelection() {
    state.selectedDatasetIds = [];
    state.result = null;
    syncDatasetSelectBridge();
    renderDatasetCatalog();
    syncSidebarSnapshot();
    updateQueryStateBadge();
}

function normalizedSelectedDatasetIds() {
    const available = new Set(state.datasets.map((dataset) => dataset.dataset_id));
    return state.selectedDatasetIds.filter((datasetId) => available.has(datasetId));
}

function syncDatasetSelectBridge() {
    const select = document.getElementById("dataset-select");
    if (!select) return;
    select.value = normalizedSelectedDatasetIds()[0] || "";
}

function scopeLabelForSelectedDatasets() {
    const datasetIds = normalizedSelectedDatasetIds();
    if (!datasetIds.length) return "None selected";
    if (datasetIds.length === state.datasets.length) return "All";
    if (datasetIds.length === 1) return scopeLabel(datasetIds[0]);
    return `${datasetIds.length} selected`;
}

function scopeLabelForQuery(query) {
    const datasetIds = Array.isArray(query?.dataset_ids) ? query.dataset_ids : [];
    if (query?.dataset_id === "all" || !datasetIds.length && normalizedSelectedDatasetIds().length === state.datasets.length) {
        return "All";
    }
    if (datasetIds.length === 1) return scopeLabel(datasetIds[0]);
    if (datasetIds.length > 1) return `${datasetIds.length} selected`;
    return scopeLabel(query?.dataset_id || "");
}

function scopeLabel(datasetId) {
    if (!datasetId || datasetId === "all") return "All";
    return datasetBadgeLabel(findDataset(datasetId));
}

function findDataset(datasetId) {
    return state.datasets.find((dataset) => dataset.dataset_id === datasetId) || {
        dataset_id: datasetId || "",
        display_name: datasetId || "",
        default_organ: "",
    };
}

function hasSingleCellData(dataset) {
    return Boolean(dataset?.default_organ);
}

function datasetSourceLabel(dataset) {
    return dataset?.dataset_source || datasetProjectTagFromId(dataset?.dataset_id || "").replace(" C3", "");
}

function datasetTag(dataset) {
    const id = dataset?.dataset_id || "";
    if (id.includes("C3_")) return "C3";
    const gcstMatch = id.match(/GCST\d+/i);
    if (gcstMatch) return gcstMatch[0].toUpperCase();
    if (id.includes("Mix_cancer")) return "Pan-NENs";
    return id.replace(".csv", "").slice(0, 18);
}

function datasetBadgeLabel(dataset) {
    if (!dataset) return "Dataset";
    return dataset.display_name || organDisplayName(dataset);
}

function renderBrowseDatasetTableCell(row) {
    const label = browseDatasetTableLabel(row);
    return `
        <span class="browse-dataset-cell">
            <span class="browse-dataset-tumor">${safe(label.tumor)}</span>
            <span class="browse-dataset-source">${safe(label.source)}</span>
        </span>
    `;
}

function browseDatasetTableLabel(row) {
    const datasetId = row?.dataset_id || "";
    const tumor = row?.nen_cancer_type || organDisplayName(findDataset(datasetId)) || row?.outcome || "Dataset";
    return {
        tumor,
        source: row?.dataset_project_tag || datasetProjectTagFromId(datasetId),
    };
}

function datasetProjectTagFromId(datasetId) {
    const id = datasetId || "";
    if (id.includes("C3_")) return "FinnGen C3";
    const gcstMatch = id.match(/GCST\d+/i);
    if (gcstMatch) return "GWAS Catalog";
    if (id.includes("Mix_cancer")) return "GWAS Catalog";
    return id.replace(".csv", "") || "Dataset";
}

function nenTypeLabel(dataset) {
    const id = String(dataset?.dataset_id || "").toUpperCase();
    if (!id) return "";
    if (id.includes("GCST90624810") || id.includes("AFRICAN_AMERICAN")) {
        return "Small-cell lung cancer (African American)";
    }
    if (id.includes("GCST004746")) return "Small-cell lung cancer";
    if (id.includes("MIX_CANCER") || id.includes("PAN_CANCER") || id.includes("PAN-CANCER")) return "Pan-NENs";
    if (id.includes("SMALL_INTESTINE") || id.includes("SMALLINTESTINE")) return "Small intestinal NENs";
    if (id.includes("COLORECTAL")) return "Colorectal NENs";
    if (id.includes("RECTUM") || id.includes("RECTAL")) return "Rectal NENs";
    if (id.includes("PANCREA")) return "Pancreatic NENs";
    if (id.includes("STOMACH") || id.includes("GASTRIC")) return "Gastric NENs";
    if (id.includes("LUNG")) return "Lung NENs";
    return "";
}

function organDisplayName(dataset) {
    const id = dataset?.dataset_id || "";
    if (!id) return "Dataset";
    return nenTypeLabel(dataset) || id.replace(".csv", "");
}

function organGroup(dataset) {
    const id = (dataset?.dataset_id || "").toUpperCase();
    if (id.includes("MIX_CANCER")) return "pan-cancer";
    if (id.includes("LUNG")) return "lung";
    if (id.includes("COLORECTAL")) return "colorectal";
    if (id.includes("RECTUM") || id.includes("RECTAL")) return "rectum";
    if (id.includes("STOMACH") || id.includes("GASTRIC")) return "stomach";
    if (id.includes("PANCREA")) return "pancreas";
    if (id.includes("SMALL_INTESTINE") || id.includes("SMALLINTESTINE")) return "small-intestine";
    return "other";
}

function formatNumber(value) {
    if (value === null || value === undefined || value === "") return "-";
    const numeric = Number(value);
    if (Number.isNaN(numeric)) return safe(value);
    if (Math.abs(numeric) >= 1) return numeric.toFixed(3);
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

function animateView(viewName) {
    if (!shouldAnimate) return;
    const panel = document.getElementById(viewName === "landing" ? "landing-view" : "results-view");
    const nodes = panel.querySelectorAll(":scope > .workspace-hero, :scope > .summary-ribbon, :scope > .table-card, :scope > .figure-intro-card, :scope > .results-figure-grid, :scope > .browse-single-cell-panel, :scope > .landing-layout");
    window.gsap.fromTo(nodes, {opacity: 0.985, y: 3}, {opacity: 1, y: 0, duration: 0.1, stagger: 0.01, ease: "none"});
}

function animateTableRows() {
    if (!shouldAnimate) return;
    const rows = document.querySelectorAll("#results-table-body tr");
    window.gsap.set(rows, {opacity: 0.995});
    window.gsap.to(rows, {opacity: 1, duration: 0.06, stagger: 0.004, ease: "none"});
}

document.addEventListener("DOMContentLoaded", init);
