const PAGE_SIZE = 12;
const FOREST_DEFAULT_LIMIT = 12;
const VOLCANO_PLOT_WIDTH = 1800;
const VOLCANO_PLOT_HEIGHT = 1320;
const FOREST_PLOT_WIDTH = 1600;
const FOREST_PLOT_HEIGHT = 1180;
const HEATMAP_PLOT_WIDTH = 1600;
const HEATMAP_PLOT_HEIGHT = 1180;
const QUERY_SESSION_KEY = "nen-mrdb:eqtl-query-job:v4";
const PLOT_JOB_SESSION_KEY = "nen-mrdb:plot-jobs:v1";
const PLOT_JOB_SESSION_TTL_MS = 23 * 60 * 60 * 1000;
const hasGsap = typeof window.gsap !== "undefined";
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const shouldAnimate = hasGsap && !prefersReducedMotion;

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
    imageVersion: Date.now(),
    forestSelection: {
        mode: "default",
        genes: [],
        missing: [],
        defaultGenes: [],
    },
    volcanoSelection: {
        genes: [],
        missing: [],
    },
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
    geneLiteratureRunId: 0,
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
        return fetchJson("/api/mr/query", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
    },
    async startQuery(payload) {
        return fetchJson("/api/mr/query-async", {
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
    async getGeneLiterature(gene) {
        return fetchJson(`/api/gene/${encodeURIComponent(gene)}/literature`);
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
    if (snapshot.status === "succeeded" && snapshot.result) {
        state.result = snapshot.result;
        state.page = 1;
        renderResultView();
        syncSidebarSnapshot();
        showView("results");
        return;
    }
    if (snapshot.job_id && ["queued", "running", "succeeded"].includes(snapshot.status)) {
        state.loadingQuery = true;
        setQueryBusy(true);
        showToast(snapshot.status === "succeeded" ? "Restoring completed MR query." : "Restored a running MR query.");
        try {
            await pollQueryJob(snapshot.job_id, snapshot.query);
        } catch (error) {
            showToast(`MR query failed: ${error.message}`);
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

        if (datasetResult.status === "fulfilled") {
            state.datasets = datasetResult.value.datasets || [];
        } else {
            state.datasets = [];
            showToast(`Dataset loading failed: ${datasetResult.reason.message}`);
        }

        if (methodResult.status === "fulfilled") {
            state.methods = methodResult.value.methods || [];
        } else {
            state.methods = [];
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
    document.getElementById("volcano-apply").addEventListener("click", applyVolcanoSelection);
    document.getElementById("volcano-reset").addEventListener("click", resetVolcanoSelection);
    document.getElementById("volcano-gene-input").addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            applyVolcanoSelection();
        }
    });
    document.getElementById("forest-apply").addEventListener("click", applyForestSelection);
    document.getElementById("forest-reset").addEventListener("click", resetForestSelection);
    document.getElementById("forest-gene-input").addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            applyForestSelection();
        }
    });
    document.getElementById("heatmap-apply").addEventListener("click", applyHeatmapSelection);
    document.getElementById("heatmap-reset").addEventListener("click", resetHeatmapSelection);
    document.getElementById("heatmap-gene-input").addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            applyHeatmapSelection();
        }
    });
    document.getElementById("gene-organ-filter").addEventListener("change", handleGeneMultiSelectChange("organ"));
    document.getElementById("gene-status-filter").addEventListener("change", updateGeneStatusDraft);
    document.getElementById("gene-celltype-filter").addEventListener("change", handleGeneMultiSelectChange("celltype"));
    document.getElementById("gene-organ-apply").addEventListener("click", () => applyGeneFilterGroup("organ"));
    document.getElementById("gene-organ-reset").addEventListener("click", () => resetGeneFilterGroup("organ"));
    document.getElementById("gene-status-apply").addEventListener("click", () => applyGeneFilterGroup("status"));
    document.getElementById("gene-status-reset").addEventListener("click", () => resetGeneFilterGroup("status"));
    document.getElementById("gene-celltype-apply").addEventListener("click", () => applyGeneFilterGroup("celltype"));
    document.getElementById("gene-celltype-reset").addEventListener("click", () => resetGeneFilterGroup("celltype"));
    document.getElementById("gene-literature-toggle").addEventListener("click", toggleGeneLiteratureResults);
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
        .map((dataset) => `<option value="${escapeHtml(dataset.dataset_id)}">${escapeHtml(datasetBadgeLabel(dataset))}</option>`)
        .join("");
    const heroTotal = document.getElementById("hero-dataset-total");
    if (heroTotal) {
        heroTotal.textContent = `${state.datasets.length} loaded`;
    }
    updateQueryStateBadge();
}

function renderDatasetCatalog() {
    const list = document.getElementById("dataset-catalog-list");
    const selected = document.getElementById("dataset-select")?.value;
    document.getElementById("dataset-count").textContent = `${state.datasets.length} records`;
    list.innerHTML = state.datasets
        .map((dataset, index) => {
            const isSelected = dataset.dataset_id === selected;
            const activeClass = isSelected ? "active" : "";
            const group = organGroup(dataset);
            const hasSC = hasSingleCellData(dataset);
            const scClass = hasSC ? "sc-available" : "sc-unavailable";
            return `
                <article class="dataset-card ${activeClass} organ-${escapeHtml(group)} ${scClass}" style="--item-index:${index}">
                    <button
                        class="catalog-pick"
                        type="button"
                        data-dataset="${escapeHtml(dataset.dataset_id)}"
                        aria-pressed="${isSelected ? "true" : "false"}"
                        aria-label="Select ${escapeHtml(datasetBadgeLabel(dataset))}"
                    >
                        <div class="dataset-copy">
                            <div class="dataset-name" title="${escapeHtml(organDisplayName(dataset))}">${escapeHtml(organDisplayName(dataset))}</div>
                        </div>
                        <div class="dataset-meta-row">
                            <span class="dataset-chip">${escapeHtml(datasetSourceLabel(dataset))}</span>
                            <span class="dataset-chip">${escapeHtml(datasetTag(dataset))}</span>
                        </div>
                        <div class="dataset-footer">
                            <span class="dataset-sc-badge ${scClass}">${hasSC ? "SC Data +" : "SC Data -"}</span>
                            <span class="meta-chip ${isSelected ? "is-selected" : "is-idle"}">${isSelected ? "✓ Selected" : "Select"}</span>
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
    const payload = collectQueryPayload();
    try {
        state.loadingQuery = true;
        setQueryBusy(true);
        state.query = payload;
        const job = await api.startQuery(payload);
        saveQuerySnapshot({status: job.status, job_id: job.job_id, query: payload, result: null});
        await pollQueryJob(job.job_id, payload);
    } catch (error) {
        showToast(`MR query failed: ${error.message}`);
        saveQuerySnapshot({status: "failed", query: payload, error: error.message});
        state.loadingQuery = false;
        setQueryBusy(false);
    } finally {
        if (!state.loadingQuery) {
            setQueryBusy(false);
        }
    }
}

function renderResultView() {
    const dataset = findDataset(state.query.dataset_id);
    document.getElementById("query-summary").textContent =
        `${datasetBadgeLabel(dataset)} · ${state.query.significance_mode} · ${state.result.row_count} rows`;
    document.getElementById("summary-row-count").textContent = String(state.result.row_count);
    document.getElementById("summary-methods").textContent = state.query.methods.join(", ");
    document.getElementById("summary-threshold").textContent = formatThresholdLabel();
    setDownloadLink("result-csv-download", state.result.csv_href, "mr_results.csv");
    setDownloadLink("result-excel-download", state.result.excel_href, "mr_results.xlsx");
    resetForestSelectionFromResults();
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
                `
            )
            .join("")
        : '<tr><td colspan="14">No rows matched the current filter.</td></tr>';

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

function resetForestSelectionFromResults() {
    state.forestSelection.mode = "default";
    state.forestSelection.missing = [];
    state.forestSelection.defaultGenes = getDefaultForestGenes();
    state.forestSelection.genes = [...state.forestSelection.defaultGenes];
    state.volcanoSelection.genes = [];
    state.volcanoSelection.missing = [];
    syncSharedGeneInputs();
    document.getElementById("volcano-gene-input").value = "";
    syncResultFigures();
}

function getDefaultForestGenes() {
    if (!state.result?.rows?.length) {
        return [];
    }
    const uniqueGenes = [];
    const seen = new Set();
    for (const row of state.result.rows) {
        const gene = row.gene || row.gene_symbol;
        if (!gene) {
            continue;
        }
        const pval = parseNumeric(row.pval);
        if (pval === null || pval >= 0.05 || !resolveForestInterval(row)) {
            continue;
        }
        const normalized = String(gene).trim().toUpperCase();
        if (seen.has(normalized)) {
            continue;
        }
        seen.add(normalized);
        uniqueGenes.push(String(gene).trim());
        if (uniqueGenes.length >= FOREST_DEFAULT_LIMIT) {
            break;
        }
    }
    return uniqueGenes;
}

function collectAvailableResultGenes() {
    const geneMap = new Map();
    for (const row of state.result?.rows || []) {
        const gene = row.gene || row.gene_symbol;
        if (!gene) {
            continue;
        }
        geneMap.set(String(gene).trim().toUpperCase(), String(gene).trim());
    }
    return geneMap;
}

function parseGeneInput(elementId) {
    const raw = document.getElementById(elementId).value.trim();
    if (!raw) {
        return [];
    }
    return [...new Set(raw.split(/[,\n;，]+/).map((token) => token.trim()).filter(Boolean))];
}

function resolveRequestedGenes(requestedGenes) {
    const available = collectAvailableResultGenes();
    const present = [];
    const missing = [];
    const seen = new Set();
    for (const gene of requestedGenes) {
        const normalized = String(gene).trim().toUpperCase();
        if (!normalized || seen.has(normalized)) {
            continue;
        }
        seen.add(normalized);
        if (available.has(normalized)) {
            present.push(available.get(normalized));
        } else {
            missing.push(String(gene).trim());
        }
    }
    return {present, missing};
}

function refreshImageVersion() {
    state.imageVersion = Date.now();
}

function syncSharedGeneInputs() {
    const value = state.forestSelection.mode === "custom" ? state.forestSelection.genes.join(", ") : "";
    document.getElementById("forest-gene-input").value = value;
    document.getElementById("heatmap-gene-input").value = value;
}

function applySharedGeneSelection(sourceInputId) {
    const requestedGenes = parseGeneInput(sourceInputId);
    if (!requestedGenes.length) {
        resetForestSelection();
        return;
    }
    const resolved = resolveRequestedGenes(requestedGenes);
    state.forestSelection.mode = "custom";
    state.forestSelection.genes = requestedGenes;
    state.forestSelection.missing = resolved.missing;
    syncSharedGeneInputs();
    refreshImageVersion();
    syncForestPlot();
    syncHeatmapPlot();
}

function applyForestSelection() {
    applySharedGeneSelection("forest-gene-input");
}

function applyHeatmapSelection() {
    applySharedGeneSelection("heatmap-gene-input");
}

function resetForestSelection() {
    if (!state.result) {
        return;
    }
    state.forestSelection.mode = "default";
    state.forestSelection.genes = [...state.forestSelection.defaultGenes];
    state.forestSelection.missing = [];
    syncSharedGeneInputs();
    refreshImageVersion();
    syncForestPlot();
    syncHeatmapPlot();
}

function resetHeatmapSelection() {
    resetForestSelection();
}

function applyVolcanoSelection() {
    const requestedGenes = parseGeneInput("volcano-gene-input");
    if (!requestedGenes.length) {
        resetVolcanoSelection();
        return;
    }
    const resolved = resolveRequestedGenes(requestedGenes);
    state.volcanoSelection.genes = requestedGenes;
    state.volcanoSelection.missing = resolved.missing;
    document.getElementById("volcano-gene-input").value = requestedGenes.join(", ");
    refreshImageVersion();
    syncVolcanoPlot();
}

function resetVolcanoSelection() {
    state.volcanoSelection.genes = [];
    state.volcanoSelection.missing = [];
    document.getElementById("volcano-gene-input").value = "";
    refreshImageVersion();
    syncVolcanoPlot();
}

function syncResultFigures() {
    refreshImageVersion();
    syncVolcanoPlot();
    syncForestPlot();
    syncHeatmapPlot();
}

function syncForestPlot() {
    const isCustom = state.forestSelection.mode === "custom";
    const genes = isCustom ? state.forestSelection.genes : state.forestSelection.defaultGenes;
    const imageHref = buildPlotUrl("forest", "webp", {genes});
    const pngHref = buildPlotUrl("forest", "png", {genes});
    const pdfHref = buildPlotUrl("forest", "pdf", {genes});
    setImageLink("mr-forest-image", imageHref, state.imageVersion);
    setDownloadLink("forest-download-png", pngHref, "mr_forest.png");
    setDownloadLink("forest-download-pdf", pdfHref, "mr_forest.pdf");
    setPlotDownloadTargets("mr-forest-image", "forest-download-png", "forest-download-pdf", "mr_forest", pdfHref);
    renderForestSelectionSummary(genes);
}

function renderForestSelectionSummary(genes) {
    const node = document.getElementById("forest-selection-summary");
    if (state.forestSelection.mode === "custom") {
        node.textContent = buildSharedSelectionSummary("Forest", genes, state.forestSelection.missing);
        return;
    }
    node.textContent = `Default forest view: ${state.forestSelection.defaultGenes.length} ranked genes from the filtered result set.`;
}

function syncHeatmapPlot() {
    const isCustom = state.forestSelection.mode === "custom";
    const genes = isCustom ? state.forestSelection.genes : state.forestSelection.defaultGenes;
    const imageHref = buildPlotUrl("heatmap", "webp", {genes});
    const pngHref = buildPlotUrl("heatmap", "png", {genes});
    const pdfHref = buildPlotUrl("heatmap", "pdf", {genes});
    setImageLink("mr-heatmap-image", imageHref, state.imageVersion);
    setDownloadLink("heatmap-download-png", pngHref, "mr_heatmap.png");
    setDownloadLink("heatmap-download-pdf", pdfHref, "mr_heatmap.pdf");
    setPlotDownloadTargets("mr-heatmap-image", "heatmap-download-png", "heatmap-download-pdf", "mr_heatmap", pdfHref);
    renderHeatmapSelectionSummary(genes);
}

function renderHeatmapSelectionSummary(genes) {
    const node = document.getElementById("heatmap-selection-summary");
    if (state.forestSelection.mode === "custom") {
        node.textContent = buildSharedSelectionSummary("Heatmap", genes, state.forestSelection.missing);
        return;
    }
    node.textContent = `Default heatmap view: matched to the forest panel with ${state.forestSelection.defaultGenes.length} ranked genes.`;
}

function syncVolcanoPlot() {
    const genes = state.volcanoSelection.genes;
    const imageHref = buildPlotUrl("volcano", "webp", {highlightGenes: genes});
    const pngHref = buildPlotUrl("volcano", "png", {highlightGenes: genes});
    const pdfHref = buildPlotUrl("volcano", "pdf", {highlightGenes: genes});
    setImageLink("mr-volcano-image", imageHref, state.imageVersion);
    setDownloadLink("volcano-download-png", pngHref, "mr_volcano.png");
    setDownloadLink("volcano-download-pdf", pdfHref, "mr_volcano.pdf");
    setPlotDownloadTargets("mr-volcano-image", "volcano-download-png", "volcano-download-pdf", "mr_volcano", pdfHref);
    renderVolcanoSelectionSummary(genes);
}

function renderVolcanoSelectionSummary(genes) {
    const node = document.getElementById("volcano-selection-summary");
    if (!genes.length) {
        node.textContent = "Default volcano view: the five smallest-p genes with Beta > 0 and the five smallest-p genes with Beta < 0 are labeled automatically.";
        return;
    }
    node.textContent = buildSharedSelectionSummary("Volcano", genes, state.volcanoSelection.missing);
}

function buildSharedSelectionSummary(label, genes, missing) {
    const missingText = missing.length ? ` Missing from current results: ${missing.join(", ")}.` : "";
    return `${label} selection: ${genes.length} requested gene${genes.length === 1 ? "" : "s"} entered.${missingText}`;
}

async function openGene(gene) {
    try {
        state.gene = gene;
        state.geneContext = await api.getGeneContext(gene, state.query.dataset_id);
        state.geneFilters.organs = [];
        state.geneFilters.status = "";
        state.geneFilters.celltypes = [];
        state.geneFilterDraft.organs = [];
        state.geneFilterDraft.status = "";
        state.geneFilterDraft.celltypes = [];
        renderGeneView();
        syncSidebarSnapshot();
        showView("gene");
    } catch (error) {
        showToast(`Gene view failed: ${error.message}`);
    }
}

function renderGeneView() {
    document.getElementById("gene-title").innerHTML = buildGeneContextTitleMarkup();
    document.getElementById("gene-subtitle").textContent = datasetBadgeLabel(findDataset(state.query.dataset_id));
    state.geneFilterDraft.organs = [...state.geneFilters.organs];
    state.geneFilterDraft.status = state.geneFilters.status;
    state.geneFilterDraft.celltypes = [...state.geneFilters.celltypes];
    renderGeneFilterControls();
    renderGeneMeta();
    renderGeneLiteratureLoading();

    const emptyState = document.getElementById("gene-empty-state");
    if (!state.geneContext.gene_available) {
        emptyState.textContent = "Single-cell atlas does not contain this gene.";
        emptyState.classList.remove("hidden");
    } else if (!state.geneContext.organ_options.length) {
        emptyState.textContent = "Single-cell data for this gene context is not available yet.";
        emptyState.classList.remove("hidden");
    } else {
        emptyState.classList.add("hidden");
    }

    updateGeneFilterSummary();
    updateAiReportDownloadLink();
    refreshAiChatForCurrentContext();
    updateGeneImages();
    loadGeneLiterature();
}

function renderGeneMeta() {
    const pills = [
        `Gene in atlas: ${state.geneContext.gene_available ? "Yes" : "No"}`,
        `Dataset mapped organ: ${state.geneContext.default_organ || "Any"}`,
        `Organ options: ${state.geneContext.organ_options.length}`,
        `Status options: ${state.geneContext.status_options.length}`,
        `Celltype options: ${state.geneContext.celltype_options.length}`,
    ];
    document.getElementById("gene-meta-pills").innerHTML = pills.map((pill) => `<span class="meta-pill">${escapeHtml(pill)}</span>`).join("");
}

function renderGeneLiteratureLoading() {
    const geneName = activeGeneName();
    const pubmedUrl = buildPubMedSearchUrl(geneName);
    document.getElementById("gene-literature-name").textContent = geneName;
    document.getElementById("gene-literature-count").textContent = "Loading";
    document.getElementById("gene-literature-status").textContent = "Searching literature records...";
    document.getElementById("gene-literature-results").innerHTML = "";
    document.getElementById("gene-literature-results").classList.add("hidden");
    const toggle = document.getElementById("gene-literature-toggle");
    toggle.disabled = true;
    toggle.setAttribute("aria-expanded", "false");
    document.getElementById("gene-literature-toggle-label").textContent = "Show records";
    const link = document.getElementById("gene-literature-pubmed-link");
    link.href = pubmedUrl;
}

async function loadGeneLiterature() {
    const runId = ++state.geneLiteratureRunId;
    const gene = activeGeneName();
    if (!gene) {
        return;
    }
    try {
        const payload = await api.getGeneLiterature(gene);
        if (runId !== state.geneLiteratureRunId) {
            return;
        }
        renderGeneLiterature(payload);
    } catch (error) {
        if (runId !== state.geneLiteratureRunId) {
            return;
        }
        renderGeneLiterature({
            gene,
            count: null,
            pubmed_url: buildPubMedSearchUrl(gene),
            query: buildLiteratureQuery(gene),
            articles: [],
            error: "Automated lookup could not be completed from this server. Open the search link to review records manually.",
        });
    }
}

function renderGeneLiterature(payload) {
    const articles = Array.isArray(payload.articles) ? payload.articles : [];
    const hasLookupError = Boolean(payload.error);
    const countText = hasLookupError ? "Manual Check" : payload.count === null || payload.count === undefined ? "Pending" : String(payload.count);
    document.getElementById("gene-literature-name").textContent = payload.gene || activeGeneName();
    document.getElementById("gene-literature-count").textContent = countText;
    const link = document.getElementById("gene-literature-pubmed-link");
    link.href = payload.pubmed_url || buildPubMedSearchUrl(activeGeneName());

    const status = document.getElementById("gene-literature-status");
    status.classList.toggle("is-warning", hasLookupError);
    if (hasLookupError) {
        status.textContent = payload.error;
    } else if (!payload.count) {
        status.textContent = "No literature records found for this query.";
    } else {
        status.textContent = `${payload.count} literature record${payload.count === 1 ? "" : "s"} found via ${payload.source || "the active source"}.`;
    }

    const results = document.getElementById("gene-literature-results");
    results.innerHTML = articles.length ? renderGeneLiteratureArticles(articles) : "";
    const toggle = document.getElementById("gene-literature-toggle");
    toggle.disabled = !articles.length;
    toggle.setAttribute("aria-expanded", "false");
    results.classList.add("hidden");
    document.getElementById("gene-literature-toggle-label").textContent = articles.length ? "Show records" : "No records to show";
}

function renderGeneLiteratureArticles(articles) {
    return articles
        .map((article) => {
            const details = [
                article.source,
                article.journal,
                article.year,
                article.pmid ? `PMID ${article.pmid}` : "",
                article.pmcid ? article.pmcid : "",
                article.doi ? `DOI ${article.doi}` : "",
                Array.isArray(article.authors) && article.authors.length ? article.authors.join(", ") : "",
            ].filter(Boolean).join(" · ");
            return `
                <article class="gene-literature-item">
                    <a href="${escapeHtml(article.url || "#")}" target="_blank" rel="noopener">${escapeHtml(article.title || "Untitled literature record")}</a>
                    <p>${escapeHtml(details)}</p>
                </article>
            `;
        })
        .join("");
}

function toggleGeneLiteratureResults() {
    const results = document.getElementById("gene-literature-results");
    const toggle = document.getElementById("gene-literature-toggle");
    if (toggle.disabled) {
        return;
    }
    const isHidden = results.classList.toggle("hidden");
    toggle.setAttribute("aria-expanded", String(!isHidden));
    document.getElementById("gene-literature-toggle-label").textContent = isHidden ? "Show records" : "Hide records";
}

function buildPubMedSearchUrl(gene) {
    const query = buildLiteratureQuery(gene);
    return `https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(query)}`;
}

function buildLiteratureQuery(gene) {
    return `Neuroendocrine AND ${gene || ""}`.trim();
}

function activeGeneName() {
    return state.gene || state.geneContext?.gene || "-";
}

function buildGeneContextTitle() {
    const dataset = findDataset(state.query?.dataset_id);
    const tumorLabel = organDisplayName(dataset);
    return `${state.gene} from ${tumorLabel} MR result`;
}

function buildGeneContextTitleMarkup() {
    const dataset = findDataset(state.query?.dataset_id);
    const tumorLabel = organDisplayName(dataset);
    return `<span class="gene-title-line">${escapeHtml(state.gene)} from</span><span class="gene-title-line">${escapeHtml(tumorLabel)} MR result</span>`;
}

function syncSidebarSnapshot() {
    const datasetId = document.getElementById("dataset-select")?.value || "";
    const datasetValue = datasetId ? datasetBadgeLabel(findDataset(datasetId)) : "Not selected";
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

function renderMultiSelectPicker(elementId, values, selectedValues, label) {
    const select = document.getElementById(elementId);
    const remaining = values.filter((value) => !selectedValues.includes(value));
    const options = [`<option value="">${escapeHtml(label)}</option>`];
    for (const value of remaining) {
        options.push(`<option value="${escapeHtml(value)}">${escapeHtml(value)}</option>`);
    }
    select.innerHTML = options.join("");
    select.value = "";
}

function renderSelectionPool(elementId, values, kind) {
    const node = document.getElementById(elementId);
    if (!values.length) {
        node.innerHTML = `<span class="multi-select-empty">No ${escapeHtml(kind)} selected</span>`;
        return;
    }
    node.innerHTML = values
        .map(
            (value) => `
                <button class="meta-pill multi-select-chip" data-filter-kind="${kind}" data-filter-value="${escapeHtml(value)}" type="button">
                    <span>${escapeHtml(value)}</span>
                    <strong aria-hidden="true">x</strong>
                </button>
            `
        )
        .join("");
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

function renderGeneFilterControls() {
    renderMultiSelectPicker("gene-organ-filter", state.geneContext.organ_options, state.geneFilterDraft.organs, "Add organ");
    renderSelect("gene-status-filter", state.geneContext.status_options, state.geneFilterDraft.status, true, "");
    renderMultiSelectPicker("gene-celltype-filter", state.geneContext.celltype_options, state.geneFilterDraft.celltypes, "Add celltype");
    renderSelectionPool("gene-organ-selected", state.geneFilterDraft.organs, "organ");
    renderStatusPool(state.geneFilterDraft.status);
    renderSelectionPool("gene-celltype-selected", state.geneFilterDraft.celltypes, "celltype");
}

function handleGeneMultiSelectChange(kind) {
    return () => {
        const elementId = kind === "organ" ? "gene-organ-filter" : "gene-celltype-filter";
        const selectedValue = document.getElementById(elementId).value;
        if (!selectedValue) {
            return;
        }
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
    const key = kind === "organ" ? "organs" : kind === "celltype" ? "celltypes" : "status";
    if (kind === "status") {
        state.geneFilterDraft.status = "";
    } else {
        state.geneFilterDraft[key] = state.geneFilterDraft[key].filter((item) => item !== value);
    }
    renderGeneFilterControls();
}

function resetGeneFilterGroup(kind) {
    if (kind === "status") {
        state.geneFilterDraft.status = "";
    } else {
        const key = kind === "organ" ? "organs" : "celltypes";
        state.geneFilterDraft[key] = [];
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
    if (!state.geneContext?.gene_available) {
        state.geneImageRunId += 1;
        clearGeneImages();
        return;
    }
    const params = new URLSearchParams();
    appendGeneMultiParams(params, "organ", state.geneFilters.organs, "ALL");
    if (state.geneFilters.status) {
        params.set("status", state.geneFilters.status);
    }
    appendGeneMultiParams(params, "celltype", state.geneFilters.celltypes, "");
    const base = `/api/gene/${encodeURIComponent(state.gene)}`;
    queueGeneImageLoads([
        prepareGenePlotAsset(base, "feature", "gene-feature-image", params),
        prepareGenePlotAsset(base, "density", "gene-density-image", params),
        prepareGenePlotAsset(base, "organ", "gene-organ-image", params),
        prepareGenePlotAsset(base, "status", "gene-status-image", params),
        prepareGenePlotAsset(base, "celltype", "gene-celltype-image", params),
        prepareGenePlotAsset(base, "status_compare", "gene-status-compare-image", params),
    ]);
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
        if (!image) {
            return;
        }
        image.removeAttribute("src");
        image.dataset.fullsrc = "";
        const frame = image.closest("[data-media-frame]");
        if (frame) {
            frame.classList.remove("is-loading");
            frame.classList.remove("is-loaded");
        }
    });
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
    setDownloadLink(`${imageId.replace("-image", "")}-download-png`, pngHref, `${state.gene}_${plotName}.png`);
    setDownloadLink(`${imageId.replace("-image", "")}-download-pdf`, pdfHref, `${state.gene}_${plotName}.pdf`);
    setPlotDownloadTargets(
        imageId,
        `${imageId.replace("-image", "")}-download-png`,
        `${imageId.replace("-image", "")}-download-pdf`,
        `${state.gene}_${plotName}`,
        pdfHref,
    );
    return {imageId, src: webpHref};
}

function appendGeneMultiParams(params, key, values, emptyFallback) {
    if (Array.isArray(values) && values.length) {
        values.forEach((value) => params.append(key, value));
        return;
    }
    if (emptyFallback !== undefined && emptyFallback !== null && emptyFallback !== "") {
        params.set(key, emptyFallback);
    }
}

function setImageLink(imageId, src, version = state.imageVersion, onComplete = null) {
    const image = document.getElementById(imageId);
    const frame = image.closest("[data-media-frame]");
    const cacheBust = version || Date.now();
    const canonicalSrc = normalizePlotSource(src);
    if (image.dataset.plotSource === canonicalSrc && image.complete && image.naturalWidth > 0) {
        if (frame) {
            frame.classList.add("is-loaded");
            frame.classList.remove("is-loading");
        }
        finishImageCallback(onComplete);
        return;
    }
    const requestKey = `${canonicalSrc}|${cacheBust}`;
    image.dataset.plotRequestKey = requestKey;
    image.dataset.plotSource = canonicalSrc;
    image.onload = null;
    image.onerror = null;
    if (frame) {
        frame.classList.remove("is-loaded");
        frame.classList.add("is-loading");
    }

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
                const assetSrc = rememberPlotJob(src, job.job_id);
                assignImageSource(image, frame, assetSrc, onComplete);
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
        if (frame) {
            frame.classList.add("is-loaded");
            frame.classList.remove("is-loading");
        }
        syncLoadedImageDownloadLinks(image);
        finishImageCallback(onComplete);
    };

    image.onerror = () => {
        if (frame) {
            frame.classList.remove("is-loading");
        }
        if (typeof onError === "function") {
            onError();
            return;
        }
        finishImageCallback(onComplete);
    };

    image.src = src;
    image.dataset.fullsrc = src;

    if (image.complete && image.naturalWidth > 0) {
        image.onload();
    }
}

function finishImageCallback(onComplete) {
    if (typeof onComplete === "function") {
        onComplete();
    }
}

async function queueGeneImageLoads(loads) {
    const runId = ++state.geneImageRunId;
    const concurrency = 2;
    for (let idx = 0; idx < loads.length; idx += concurrency) {
        if (runId !== state.geneImageRunId) {
            return;
        }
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
        const image = document.getElementById(load.imageId);
        if (!image) {
            resolve();
            return;
        }
        setImageLink(load.imageId, load.src, state.imageVersion, resolve);
    });
}


function updateAiReportDownloadLink() {
    if (!state.query || !state.gene) {
        return;
    }
    const params = new URLSearchParams({
        dataset_id: state.query.dataset_id,
        gene: state.gene,
        significance_mode: state.query.significance_mode,
        methods: state.query.methods.join(","),
    });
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
        `/api/mr/export.md?${params.toString()}`,
        `NENIA_eqtl_single_cell_${safeFilenameToken(state.gene)}.md`,
    );
}

function buildAiChatParams() {
    if (!state.query || !state.gene) {
        return null;
    }
    const params = {
        dataset_id: state.query.dataset_id,
        gene: state.gene,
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
            module: "eqtl",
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
            link.download = `NENIA_app_answer_${index + 1}.md`;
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
    if (!link) {
        return;
    }
    link.href = href;
    link.setAttribute("download", filename);
}

function setPlotDownloadTargets(imageId, pngLinkId, pdfLinkId, filenameStem, pdfHref = "") {
    const image = document.getElementById(imageId);
    if (!image) {
        return;
    }
    image.dataset.downloadPngId = pngLinkId;
    image.dataset.downloadPdfId = pdfLinkId;
    image.dataset.downloadFilenameStem = filenameStem;
    image.dataset.downloadPdfHref = pdfHref;
    syncLoadedImageDownloadLinks(image);
}

function syncLoadedImageDownloadLinks(image) {
    const stem = image.dataset.downloadFilenameStem;
    if (!stem || !image.dataset.fullsrc) {
        return;
    }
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

function buildPlotUrl(plotType, format = "png", extra = {}) {
    const params = new URLSearchParams({
        dataset_id: state.query.dataset_id,
        significance_mode: state.query.significance_mode,
        methods: state.query.methods.join(","),
    });
    if (state.query.significance_threshold !== null && state.query.significance_threshold !== undefined && state.query.significance_threshold !== "") {
        params.set("significance_threshold", String(state.query.significance_threshold));
    }
    if (plotType === "volcano") {
        params.set("width", String(extra.width || VOLCANO_PLOT_WIDTH));
        params.set("height", String(extra.height || VOLCANO_PLOT_HEIGHT));
    }
    if (plotType === "forest") {
        params.set("width", String(extra.width || FOREST_PLOT_WIDTH));
        params.set("height", String(extra.height || FOREST_PLOT_HEIGHT));
    }
    if (plotType === "heatmap") {
        params.set("width", String(extra.width || HEATMAP_PLOT_WIDTH));
        params.set("height", String(extra.height || HEATMAP_PLOT_HEIGHT));
    }
    if (Array.isArray(extra.genes) && extra.genes.length) {
        params.set("genes", extra.genes.join(","));
    }
    if (Array.isArray(extra.highlightGenes) && extra.highlightGenes.length) {
        params.set("highlight_genes", extra.highlightGenes.join(","));
    }
    return `/api/mr/plots/${plotType}.${format}?${params.toString()}`;
}

function bindImageLightbox() {
    const modal = document.getElementById("image-lightbox");
    const closeButton = document.getElementById("lightbox-close");
    document.querySelectorAll(".media-frame img").forEach((image) => {
        image.addEventListener("dblclick", () => openImageLightbox(image));
    });
    closeButton.addEventListener("click", closeImageLightbox);
    modal.addEventListener("click", (event) => {
        if (event.target === modal) {
            closeImageLightbox();
        }
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            closeImageLightbox();
        }
    });
}

function openImageLightbox(sourceImage) {
    const src = sourceImage.dataset.fullsrc || sourceImage.currentSrc || sourceImage.src;
    if (!src) {
        return;
    }
    const modal = document.getElementById("image-lightbox");
    const image = document.getElementById("lightbox-image");
    const caption = document.getElementById("lightbox-caption");
    image.src = src;
    image.alt = sourceImage.alt || "Expanded figure";
    caption.textContent = `${sourceImage.alt || "Figure"} · Double-click in the workspace to inspect a full-size view.`;
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
    document.body.dataset.lightboxOpen = "true";
}

function closeImageLightbox() {
    const modal = document.getElementById("image-lightbox");
    if (!modal || modal.classList.contains("hidden")) {
        return;
    }
    modal.classList.add("hidden");
    modal.setAttribute("aria-hidden", "true");
    delete document.body.dataset.lightboxOpen;
}

function setQueryBusy(busy) {
    const button = document.getElementById("run-query");
    const badge = document.getElementById("query-state-badge");
    document.body.dataset.busy = busy ? "true" : "false";
    button.disabled = busy;
    button.textContent = busy ? "Running..." : "Run MR Query";
    badge.textContent = busy ? "Running" : buildIdleBadgeText();
    badge.classList.toggle("busy", busy);

    if (busy && shouldAnimate) {
        window.gsap.fromTo(button, {scale: 1}, {scale: 0.992, yoyo: true, repeat: 1, duration: 0.1});
    }
}

function updateGeneFilterSummary() {
    const organ = state.geneFilters.organs.length ? state.geneFilters.organs.join(", ") : "Any";
    const status = state.geneFilters.status || "Any";
    const celltype = state.geneFilters.celltypes.length ? state.geneFilters.celltypes.join(", ") : "Any";
    document.getElementById("gene-current-organ").textContent = `Organ: ${organ}`;
    document.getElementById("gene-current-status").textContent = `Status: ${status}`;
    document.getElementById("gene-current-celltype").textContent = `Celltype: ${celltype}`;
}

function updateQueryStateBadge() {
    if (state.loadingQuery) {
        return;
    }
    document.getElementById("query-state-badge").textContent = buildIdleBadgeText();
}

function buildIdleBadgeText() {
    const payload = collectQueryPayload();
    const datasetShort = payload.dataset_id ? datasetBadgeLabel(findDataset(payload.dataset_id)).slice(0, 22) : "Idle";
    if (payload.significance_mode === "none") {
        return datasetShort;
    }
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

function parseNumeric(value) {
    if (value === null || value === undefined || value === "") {
        return null;
    }
    const numeric = Number(value);
    return Number.isFinite(numeric) ? numeric : null;
}

function resolveForestInterval(row) {
    const orValue = parseNumeric(row.or);
    const low = parseNumeric(row.or_lci95);
    const high = parseNumeric(row.or_uci95);
    if (orValue !== null && low !== null && high !== null && orValue > 0 && low > 0 && high > 0) {
        return {or: orValue, low, high};
    }
    const beta = parseNumeric(row.beta);
    const se = parseNumeric(row.se);
    if (beta === null || se === null) {
        return null;
    }
    const derivedOr = Math.exp(beta);
    const derivedLow = Math.exp(beta - 1.96 * se);
    const derivedHigh = Math.exp(beta + 1.96 * se);
    if (derivedOr <= 0 || derivedLow <= 0 || derivedHigh <= 0) {
        return null;
    }
    return {or: derivedOr, low: derivedLow, high: derivedHigh};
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
    if (!shouldAnimate) {
        return;
    }
    const panel = document.getElementById(`${viewName}-view`);
    if (!panel || panel.classList.contains("hidden")) {
        return;
    }
    const nodes = panel.querySelectorAll(":scope > .workspace-hero, :scope > .summary-ribbon, :scope > .results-layout, :scope > .figure-intro-card, :scope > .results-figure-grid, :scope > .gene-top-grid, :scope > .canvas-grid, :scope > .landing-layout");
    window.gsap.killTweensOf(nodes);
    window.gsap.fromTo(nodes, {opacity: 0.985, y: 3}, {opacity: 1, y: 0, duration: 0.1, stagger: 0.01, ease: "none"});
}

function animateTableRows() {
    if (!shouldAnimate) {
        return;
    }
    const rows = document.querySelectorAll("#results-table-body tr");
    window.gsap.set(rows, {opacity: 0.995});
    window.gsap.to(rows, {opacity: 1, duration: 0.06, stagger: 0.004, ease: "none"});
}

function findDataset(datasetId) {
    return state.datasets.find((dataset) => dataset.dataset_id === datasetId) || {
        dataset_id: datasetId || "",
        display_name: datasetId || "",
        default_organ: "",
    };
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
    if (id.includes("BREAST")) return "breast";
    if (id.includes("PROSTATE")) return "prostate";
    if (id.includes("THYROID")) return "thyroid";
    if (id.includes("BLADDER")) return "bladder";
    if (id.includes("KIDNEY") || id.includes("RENAL")) return "kidney";
    return "other";
}

function hasSingleCellData(dataset) {
    return !!(dataset.default_organ) && !isKnownSingleCellUnavailableDataset(dataset);
}

function isKnownSingleCellUnavailableDataset(dataset) {
    const id = (dataset?.dataset_id || "").toUpperCase();
    return id.includes("C3_COLORECTAL") || id.includes("C3_RECTUM") || id.includes("COLON") || id.includes("RECTAL") || id.includes("RECTUM");
}

function compactDatasetLabel(dataset) {
    const datasetId = dataset?.dataset_id || "";
    if (!datasetId) {
        return "Dataset";
    }
    const nen = nenTypeLabel(dataset) || "NEN";
    if (datasetId.includes("C3_")) {
        return `FinnGen ${nen}`;
    }
    return `GWAS ${nen}`;
}

function datasetSourceLabel(dataset) {
    if (dataset?.dataset_source) {
        return dataset.dataset_source;
    }
    const display = dataset?.display_name || "";
    return display === "finngen-cancertype" ? "FinnGen" : "GWAS Catalog";
}

function datasetTag(dataset) {
    const datasetId = dataset?.dataset_id || "";
    const gcstMatch = datasetId.match(/GCST\d+/i);
    if (gcstMatch) {
        return gcstMatch[0].toUpperCase();
    }
    if (datasetId.includes("C3")) {
        return "C3";
    }
    return datasetId.replace(".csv", "").slice(0, 18);
}

function datasetBadgeLabel(dataset) {
    return `${compactDatasetLabel(dataset)} · ${datasetTag(dataset)}`;
}

document.addEventListener("DOMContentLoaded", init);
