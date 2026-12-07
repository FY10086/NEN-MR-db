const PAGE_SIZE = 12;
const FOREST_DEFAULT_LIMIT = 12;
const FOREST_DEFAULT_OR_MAX = 10;
const VOLCANO_PLOT_WIDTH = 2600;
const VOLCANO_PLOT_HEIGHT = 1900;
const FOREST_PLOT_WIDTH = 2200;
const FOREST_PLOT_HEIGHT = 1600;
const HEATMAP_PLOT_WIDTH = 2200;
const HEATMAP_PLOT_HEIGHT = 1600;
const QUERY_SESSION_KEY = "nen-mrdb:trait-mr-query-job";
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
    aiChat: {
        contextKey: "",
        messages: [],
        loading: false,
        quotaExhausted: false,
    },
};

const api = {
    async getDatasets() {
        return fetchJson("/api/trait-mr/datasets");
    },
    async getMethods() {
        return fetchJson("/api/trait-mr/methods");
    },
    async runQuery(payload) {
        return fetchJson("/api/trait-mr/query", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
    },
    async startQuery(payload) {
        return fetchJson("/api/trait-mr/query-async", {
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
        showToast(snapshot.status === "succeeded" ? "Restoring completed trait MR query." : "Restored a running trait MR query.");
        try {
            await pollQueryJob(snapshot.job_id, snapshot.query);
        } catch (error) {
            showToast(`Trait MR query failed: ${error.message}`);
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
            showToast(`Dataset loading failed: ${datasetResult.reason.message}`);
        }
        if (methodResult.status === "fulfilled") {
            state.methods = methodResult.value.methods || [];
        } else {
            showToast(`Method loading failed: ${methodResult.reason.message}`);
        }

        renderDatasetOptions();
        renderMethodOptions();
        renderDatasetCatalog();
        renderIvOptions();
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
    document.getElementById("dataset-select").addEventListener("change", onDatasetChange);
    document.getElementById("iv-strength-select").addEventListener("change", onIvStrengthChange);
    document.getElementById("significance-mode").addEventListener("change", toggleThresholdState);
    document.getElementById("significance-mode").addEventListener("change", updateQueryStateBadge);
    document.getElementById("significance-threshold").addEventListener("input", updateQueryStateBadge);
    document.getElementById("run-query").addEventListener("click", runQuery);
    document.getElementById("back-to-search").addEventListener("click", () => showView("landing"));
    document.getElementById("page-prev").addEventListener("click", () => changePage(-1));
    document.getElementById("page-next").addEventListener("click", () => changePage(1));
    document.getElementById("volcano-apply").addEventListener("click", applyVolcanoSelection);
    document.getElementById("volcano-reset").addEventListener("click", resetVolcanoSelection);
    document.getElementById("forest-apply").addEventListener("click", applyForestSelection);
    document.getElementById("forest-reset").addEventListener("click", resetForestSelection);
    document.getElementById("heatmap-apply").addEventListener("click", applyHeatmapSelection);
    document.getElementById("heatmap-reset").addEventListener("click", resetHeatmapSelection);
    document.getElementById("volcano-gene-input").addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            applyVolcanoSelection();
        }
    });
    document.getElementById("forest-gene-input").addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            applyForestSelection();
        }
    });
    document.getElementById("heatmap-gene-input").addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            applyHeatmapSelection();
        }
    });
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

function showView(viewName) {
    state.view = viewName;
    document.body.dataset.view = viewName;
    document.getElementById("landing-view").classList.toggle("hidden", viewName !== "landing");
    document.getElementById("results-view").classList.toggle("hidden", viewName !== "results");
    updateRail();
    animateView(viewName);
}

function updateRail() {
    document.getElementById("nav-landing").classList.toggle("active", state.view === "landing");
    document.getElementById("nav-results").classList.toggle("active", state.view === "results");
    document.getElementById("nav-results").disabled = !state.result;
}

function navigateRail(targetView) {
    if (targetView === "results" && !state.result) {
        showToast("Run a query first.");
        return;
    }
    showView(targetView);
}

function renderDatasetOptions() {
    const select = document.getElementById("dataset-select");
    select.innerHTML = state.datasets
        .map((dataset) => `<option value="${escapeHtml(dataset.dataset_id)}">${escapeHtml(datasetBadgeLabel(dataset))}</option>`)
        .join("");
    document.getElementById("dataset-count").textContent = `${state.datasets.length} records`;
    updateQueryStateBadge();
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
    container.querySelectorAll('input[name="method"]').forEach((input) => input.addEventListener("change", onMethodToggle));
}

function renderDatasetCatalog() {
    const list = document.getElementById("dataset-catalog-list");
    const selected = document.getElementById("dataset-select").value;
    list.innerHTML = state.datasets.map((dataset, index) => {
        const isSelected = dataset.dataset_id === selected;
        const rawLabel = traitRawDatasetLabel(dataset);
        const rawChipLabel = traitRawChipLabel(dataset);
        return `
            <article class="dataset-card trait-dataset-card ${isSelected ? "active" : ""} organ-${escapeHtml(organGroup(dataset))}" style="--item-index:${index}">
                <button
                    class="catalog-pick trait-catalog-pick"
                    type="button"
                    data-dataset="${escapeHtml(dataset.dataset_id)}"
                    aria-pressed="${isSelected ? "true" : "false"}"
                    aria-label="Select ${escapeHtml(datasetBadgeLabel(dataset))}"
                    title="${escapeHtml(datasetBadgeLabel(dataset))} · ${escapeHtml(rawLabel)}"
                >
                    <div class="dataset-copy">
                        <div class="dataset-name" title="${escapeHtml(datasetBadgeLabel(dataset))}">${escapeHtml(traitCardName(dataset))}</div>
                    </div>
                    <div class="dataset-footer trait-card-footer-actions">
                        <span class="dataset-chip trait-source-chip" title="${escapeHtml(traitDatasetSourceFullLabel(dataset))}">${escapeHtml(traitDatasetSourceLabel(dataset))}</span>
                        <span class="dataset-chip trait-raw-chip" title="${escapeHtml(rawLabel)}">${escapeHtml(rawChipLabel)}</span>
                        <span class="meta-chip ${isSelected ? "is-selected" : "is-idle"}">${isSelected ? "✓ Selected" : "Select"}</span>
                    </div>
                </button>
            </article>
        `;
    }).join("");

    list.querySelectorAll(".catalog-pick").forEach((button) => {
        button.addEventListener("click", () => {
            document.getElementById("dataset-select").value = button.dataset.dataset;
            onDatasetChange();
        });
    });
}

function renderIvOptions() {
    const dataset = findDataset(document.getElementById("dataset-select").value);
    const select = document.getElementById("iv-strength-select");
    const options = dataset.iv_strength_options?.length ? dataset.iv_strength_options : ["-6", "-8"];
    const selected = options.includes(select.value) ? select.value : options[0];
    select.innerHTML = options.map((value) => `<option value="${escapeHtml(value)}">${escapeHtml(formatIvStrengthLabel(value))}</option>`).join("");
    select.value = selected;
}

function onDatasetChange() {
    state.query = null;
    state.result = null;
    renderIvOptions();
    renderDatasetCatalog();
    syncSidebarSnapshot();
    updateQueryStateBadge();
    updateRail();
}

function onIvStrengthChange() {
    state.query = null;
    state.result = null;
    syncSidebarSnapshot();
    updateQueryStateBadge();
    updateRail();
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
        all.find((node) => node.value === "ALL").checked = false;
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
    return {
        dataset_id: document.getElementById("dataset-select").value,
        iv_strength: document.getElementById("iv-strength-select").value,
        significance_mode: document.getElementById("significance-mode").value,
        significance_threshold: document.getElementById("significance-mode").value === "none"
            ? null
            : Number(document.getElementById("significance-threshold").value),
        methods: [...document.querySelectorAll('input[name="method"]:checked')].map((node) => node.value),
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
        showToast(`Trait MR query failed: ${error.message}`);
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
        `${datasetBadgeLabel(dataset)} · ${formatIvStrengthLabel(state.query.iv_strength)} · ${state.query.significance_mode} · ${state.result.row_count} rows`;
    document.getElementById("summary-row-count").textContent = String(state.result.row_count);
    document.getElementById("summary-methods").textContent = state.query.methods.join(", ");
    document.getElementById("summary-threshold").textContent = formatThresholdLabel();
    setDownloadLink("result-csv-download", state.result.csv_href, "trait_mr_results.csv");
    setDownloadLink("result-excel-download", state.result.excel_href, "trait_mr_results.xlsx");
    updateAiReportDownloadLink();
    refreshAiChatForCurrentContext();
    resetForestSelectionFromResults();
    renderTablePage();
}

function renderTablePage() {
    const rows = state.result?.rows || [];
    const totalPages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
    state.page = Math.min(Math.max(1, state.page), totalPages);
    const start = (state.page - 1) * PAGE_SIZE;
    const pageRows = rows.slice(start, start + PAGE_SIZE);
    const visibleStart = rows.length ? start + 1 : 0;
    const visibleEnd = start + pageRows.length;

    document.getElementById("results-table-body").innerHTML = pageRows.length
        ? pageRows.map((row) => `
            <tr>
                <td>${formatDirectionCell(row.direction)}</td>
                <td>${safe(row.feature)}</td>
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
                <td>${safe(row.nen_cancer_type)}</td>
            </tr>
        `).join("")
        : '<tr><td colspan="15">No rows matched the current filter.</td></tr>';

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
    syncSharedFeatureInputs();
    document.getElementById("volcano-gene-input").value = "";
    syncResultFigures();
}

function getDefaultForestGenes() {
    if (!state.result?.rows?.length) {
        return [];
    }
    const uniqueFeatures = [];
    const seen = new Set();
    for (const row of state.result.rows) {
        const feature = String(row.feature || "").trim();
        if (!feature) {
            continue;
        }
        const pval = parseNumeric(row.pval);
        const interval = resolveForestInterval(row);
        if (pval === null || pval >= 0.05 || !interval || !isDefaultForestInterval(interval)) {
            continue;
        }
        const normalized = feature.toUpperCase();
        if (seen.has(normalized)) {
            continue;
        }
        seen.add(normalized);
        uniqueFeatures.push(feature);
        if (uniqueFeatures.length >= FOREST_DEFAULT_LIMIT) {
            break;
        }
    }
    return uniqueFeatures;
}

function collectAvailableResultFeatures() {
    const featureMap = new Map();
    for (const row of state.result?.rows || []) {
        const feature = String(row.feature || "").trim();
        if (!feature) {
            continue;
        }
        featureMap.set(feature.toUpperCase(), feature);
    }
    return featureMap;
}

function parseFeatureInput(elementId) {
    const raw = document.getElementById(elementId).value.trim();
    if (!raw) {
        return [];
    }
    return [...new Set(raw.split(/[,\n;，]+/).map((token) => token.trim()).filter(Boolean))];
}

function resolveRequestedFeatures(requestedFeatures) {
    const available = collectAvailableResultFeatures();
    const present = [];
    const missing = [];
    const seen = new Set();
    for (const feature of requestedFeatures) {
        const normalized = String(feature).trim().toUpperCase();
        if (!normalized || seen.has(normalized)) {
            continue;
        }
        seen.add(normalized);
        if (available.has(normalized)) {
            present.push(available.get(normalized));
        } else {
            missing.push(String(feature).trim());
        }
    }
    return {present, missing};
}

function syncSharedFeatureInputs() {
    const value = state.forestSelection.mode === "custom" ? state.forestSelection.genes.join(", ") : "";
    document.getElementById("forest-gene-input").value = value;
    document.getElementById("heatmap-gene-input").value = value;
}

function applySharedFeatureSelection(sourceInputId) {
    const requestedFeatures = parseFeatureInput(sourceInputId);
    if (!requestedFeatures.length) {
        resetForestSelection();
        return;
    }
    const resolved = resolveRequestedFeatures(requestedFeatures);
    state.forestSelection.mode = "custom";
    state.forestSelection.genes = resolved.present;
    state.forestSelection.missing = resolved.missing;
    syncSharedFeatureInputs();
    refreshImageVersion();
    syncForestPlot();
    syncHeatmapPlot();
}

function applyForestSelection() {
    applySharedFeatureSelection("forest-gene-input");
}

function applyHeatmapSelection() {
    applySharedFeatureSelection("heatmap-gene-input");
}

function resetForestSelection() {
    if (!state.result) {
        return;
    }
    state.forestSelection.mode = "default";
    state.forestSelection.genes = [...state.forestSelection.defaultGenes];
    state.forestSelection.missing = [];
    syncSharedFeatureInputs();
    refreshImageVersion();
    syncForestPlot();
    syncHeatmapPlot();
}

function resetHeatmapSelection() {
    resetForestSelection();
}

function applyVolcanoSelection() {
    const requestedFeatures = parseFeatureInput("volcano-gene-input");
    if (!requestedFeatures.length) {
        resetVolcanoSelection();
        return;
    }
    const resolved = resolveRequestedFeatures(requestedFeatures);
    state.volcanoSelection.genes = resolved.present;
    state.volcanoSelection.missing = resolved.missing;
    document.getElementById("volcano-gene-input").value = resolved.present.join(", ");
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
    const features = isCustom ? state.forestSelection.genes : state.forestSelection.defaultGenes;
    const imageHref = buildPlotUrl("forest", "webp", {genes: features});
    const pngHref = buildPlotUrl("forest", "png", {genes: features});
    const pdfHref = buildPlotUrl("forest", "pdf", {genes: features});
    setImageLink("mr-forest-image", imageHref, state.imageVersion);
    setDownloadLink("forest-download-png", pngHref, "trait_mr_forest.png");
    setDownloadLink("forest-download-pdf", pdfHref, "trait_mr_forest.pdf");
    setPlotDownloadTargets("mr-forest-image", "forest-download-png", "forest-download-pdf", "trait_mr_forest", pdfHref);
    renderForestSelectionSummary(features);
}

function renderForestSelectionSummary(features) {
    const node = document.getElementById("forest-selection-summary");
    if (state.forestSelection.mode === "custom") {
        node.textContent = buildSharedSelectionSummary("Forest", features, state.forestSelection.missing);
        return;
    }
    node.textContent = `Default forest view: ${state.forestSelection.defaultGenes.length} ranked features from the filtered result set.`;
}

function syncHeatmapPlot() {
    const isCustom = state.forestSelection.mode === "custom";
    const features = isCustom ? state.forestSelection.genes : state.forestSelection.defaultGenes;
    const imageHref = buildPlotUrl("heatmap", "webp", {genes: features});
    const pngHref = buildPlotUrl("heatmap", "png", {genes: features});
    const pdfHref = buildPlotUrl("heatmap", "pdf", {genes: features});
    setImageLink("mr-heatmap-image", imageHref, state.imageVersion);
    setDownloadLink("heatmap-download-png", pngHref, "trait_mr_heatmap.png");
    setDownloadLink("heatmap-download-pdf", pdfHref, "trait_mr_heatmap.pdf");
    setPlotDownloadTargets("mr-heatmap-image", "heatmap-download-png", "heatmap-download-pdf", "trait_mr_heatmap", pdfHref);
    renderHeatmapSelectionSummary(features);
}

function renderHeatmapSelectionSummary(features) {
    const node = document.getElementById("heatmap-selection-summary");
    if (state.forestSelection.mode === "custom") {
        node.textContent = buildSharedSelectionSummary("Heatmap", features, state.forestSelection.missing);
        return;
    }
    node.textContent = `Default heatmap view: matched to the forest panel with ${state.forestSelection.defaultGenes.length} ranked features.`;
}

function syncVolcanoPlot() {
    const features = state.volcanoSelection.genes;
    const imageHref = buildPlotUrl("volcano", "webp", {highlightGenes: features});
    const pngHref = buildPlotUrl("volcano", "png", {highlightGenes: features});
    const pdfHref = buildPlotUrl("volcano", "pdf", {highlightGenes: features});
    setImageLink("mr-volcano-image", imageHref, state.imageVersion);
    setDownloadLink("volcano-download-png", pngHref, "trait_mr_volcano.png");
    setDownloadLink("volcano-download-pdf", pdfHref, "trait_mr_volcano.pdf");
    setPlotDownloadTargets("mr-volcano-image", "volcano-download-png", "volcano-download-pdf", "trait_mr_volcano", pdfHref);
    renderVolcanoSelectionSummary(features);
}

function renderVolcanoSelectionSummary(features) {
    const node = document.getElementById("volcano-selection-summary");
    if (!features.length) {
        node.textContent = "Default volcano view: the strongest positive and negative features are labeled automatically.";
        return;
    }
    node.textContent = buildSharedSelectionSummary("Volcano", features, state.volcanoSelection.missing);
}

function buildSharedSelectionSummary(label, features, missing) {
    const missingText = missing.length ? ` Missing from current results: ${missing.join(", ")}.` : "";
    return `${label} selection: ${features.length} requested feature${features.length === 1 ? "" : "s"} entered.${missingText}`;
}

function formatDirectionCell(value) {
    const direction = String(value || "").trim();
    if (!direction || !direction.includes("->")) {
        return safe(direction);
    }
    const [left, right] = direction.split("->", 2).map((part) => String(part || "").trim());
    return `
        <span class="direction-cell">
            <span class="direction-line">${escapeHtml(left)} -&gt;</span>
            <span class="direction-line">${escapeHtml(right)}</span>
        </span>
    `;
}

function buildPlotUrl(plotType, format, extra = {}) {
    const params = new URLSearchParams({
        dataset_id: state.query.dataset_id,
        iv_strength: state.query.iv_strength,
        significance_mode: state.query.significance_mode,
        methods: state.query.methods.join(","),
    });
    if (state.query.significance_threshold !== null && state.query.significance_threshold !== undefined) {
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
    return `/api/trait-mr/plots/${plotType}.${format}?${params.toString()}`;
}

function setImageLink(imageId, src, version) {
    const image = document.getElementById(imageId);
    const frame = image.closest("[data-media-frame]");
    const cacheBust = version || Date.now();
    const canonicalSrc = normalizePlotSource(src);
    if (image.dataset.plotSource === canonicalSrc && image.complete && image.naturalWidth > 0) {
        if (frame) {
            frame.classList.add("is-loaded");
            frame.classList.remove("is-loading");
        }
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
        assignImageSource(image, frame, cached.assetSrc, () => {
            forgetCachedPlotJob(src);
            loadAsyncImage(image, frame, src, cacheBust, requestKey);
        });
        return;
    }
    loadAsyncImage(image, frame, src, cacheBust, requestKey);
}

async function loadAsyncImage(image, frame, src, cacheBust, requestKey) {
    try {
        const job = await api.startPlotJob(src);
        while (true) {
            if (image.dataset.plotRequestKey !== requestKey) {
                return;
            }
            const status = await api.getPlotJob(job.job_id);
            if (status.status === "succeeded") {
                assignImageSource(image, frame, rememberPlotJob(src, job.job_id));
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
        assignImageSource(image, frame, fallback);
    }
}

function assignImageSource(image, frame, src, onError = null) {
    image.onload = () => {
        if (frame) {
            frame.classList.add("is-loaded");
            frame.classList.remove("is-loading");
        }
        syncLoadedImageDownloadLinks(image);
    };
    image.onerror = () => {
        if (frame) {
            frame.classList.remove("is-loading");
        }
        if (typeof onError === "function") {
            onError();
        }
    };
    image.src = src;
    image.dataset.fullsrc = src;
    if (image.complete && image.naturalWidth > 0) {
        image.onload();
    }
}


function updateAiReportDownloadLink() {
    if (!state.query) {
        return;
    }
    const params = new URLSearchParams({
        dataset_id: state.query.dataset_id,
        iv_strength: state.query.iv_strength,
        significance_mode: state.query.significance_mode,
        methods: state.query.methods.join(","),
    });
    if (state.query.significance_threshold !== null && state.query.significance_threshold !== undefined && state.query.significance_threshold !== "") {
        params.set("significance_threshold", String(state.query.significance_threshold));
    }
    setDownloadLink(
        "ai-report-download",
        `/api/trait-mr/export.md?${params.toString()}`,
        `NENIA_bidirectional_mr_${safeFilenameToken(state.query.dataset_id)}.md`,
    );
}

function buildAiChatParams() {
    if (!state.query) {
        return null;
    }
    const params = {
        dataset_id: state.query.dataset_id,
        iv_strength: state.query.iv_strength,
        significance_mode: state.query.significance_mode,
        methods: state.query.methods,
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
            module: "trait-mr",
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
            link.download = `NENIA_trait-mr_answer_${index + 1}.md`;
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

function setQueryBusy(busy) {
    document.getElementById("run-query").disabled = busy;
    document.getElementById("run-query").textContent = busy ? "Running..." : "Run MR Query";
    document.getElementById("query-state-badge").textContent = busy ? "Running" : buildIdleBadgeText();
}

function updateQueryStateBadge() {
    if (!state.loadingQuery) {
        document.getElementById("query-state-badge").textContent = buildIdleBadgeText();
    }
}

function buildIdleBadgeText() {
    const payload = collectQueryPayload();
    const dataset = findDataset(payload.dataset_id);
    const datasetShort = dataset.display_name ? dataset.display_name.slice(0, 18) : "Idle";
    return `${datasetShort} / ${formatIvStrengthLabel(payload.iv_strength)}`;
}

function syncSidebarSnapshot() {
    const dataset = findDataset(document.getElementById("dataset-select").value);
    document.getElementById("active-dataset-label").textContent = datasetBadgeLabel(dataset);
    document.getElementById("matched-rows").textContent = state.result ? String(state.result.row_count) : "0";
    document.getElementById("active-iv-label").textContent = formatIvStrengthLabel(document.getElementById("iv-strength-select").value);
}

function refreshImageVersion() {
    state.imageVersion = Date.now();
}

function formatThresholdLabel() {
    if (!state.query || state.query.significance_mode === "none") {
        return "none";
    }
    return `${state.query.significance_mode} < ${state.query.significance_threshold}`;
}

function findDataset(datasetId) {
    return state.datasets.find((dataset) => dataset.dataset_id === datasetId) || {
        dataset_id: datasetId || "",
        display_name: datasetId || "Dataset",
        default_organ: "",
        iv_strength_options: [],
    };
}

function datasetBadgeLabel(dataset) {
    return `${compactTraitDatasetLabel(dataset)} · ${traitDatasetTag(dataset)}`;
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

function compactTraitDatasetLabel(dataset) {
    const datasetId = dataset?.dataset_id || "";
    if (!datasetId) {
        return "Dataset";
    }
    const nen = nenTypeLabel(dataset) || "NEN";
    if (datasetId.startsWith("C3_")) {
        return `FinnGen ${nen}`;
    }
    return `GWAS ${nen}`;
}

function traitDatasetTag(dataset) {
    const datasetId = dataset?.dataset_id || "";
    if (datasetId.startsWith("C3_")) {
        return "C3";
    }
    const gcstMatch = datasetId.match(/GCST\d+/i);
    if (gcstMatch) {
        return gcstMatch[0].toUpperCase();
    }
    return datasetId.slice(0, 18);
}

function traitCardName(dataset) {
    return nenTypeLabel(dataset) || dataset?.display_name || "Dataset";
}

function traitDatasetSourceLabel(dataset) {
    if (dataset?.dataset_source) {
        return dataset.dataset_source === "GWAS Catalog" ? "GWAS" : dataset.dataset_source;
    }
    const id = dataset?.dataset_id || "";
    if (id.startsWith("C3_")) {
        return "FinnGen";
    }
    return id.startsWith("GCST") ? "GWAS" : "Trait MR";
}

function traitDatasetSourceFullLabel(dataset) {
    if (dataset?.dataset_source) {
        return dataset.dataset_source === "FinnGen" ? "FinnGen R12" : dataset.dataset_source;
    }
    const id = dataset?.dataset_id || "";
    if (id.startsWith("C3_")) {
        return "FinnGen R12";
    }
    return id.startsWith("GCST") ? "GWAS Catalog" : "Trait MR";
}

function traitSourcePairLabel(dataset) {
    const id = dataset?.dataset_id || "";
    if (id.startsWith("C3_")) {
        return "FinnGen → UKB";
    }
    if (id.startsWith("GCST")) {
        return "GWAS → FinnGen";
    }
    return "Trait MR";
}

function traitRouteChipLabel(dataset) {
    const id = dataset?.dataset_id || "";
    if (id.startsWith("C3_")) {
        return "F→U";
    }
    if (id.startsWith("GCST")) {
        return "G→F";
    }
    return "+";
}

function traitRawDatasetLabel(dataset) {
    const id = dataset?.dataset_id || "";
    if (!id) {
        return "Dataset";
    }
    const gcstMatch = id.match(/^(GCST\d+)/i);
    if (gcstMatch) {
        return gcstMatch[0].toUpperCase();
    }
    return id;
}

function traitRawChipLabel(dataset) {
    const id = dataset?.dataset_id || "";
    if (!id) {
        return "Dataset";
    }
    if (id.startsWith("C3_")) {
        return "C3";
    }
    const gcstMatch = id.match(/^(GCST\d+)/i);
    if (gcstMatch) {
        return gcstMatch[0].toUpperCase();
    }
    return id;
}


function traitDatasetProjectLabel(dataset) {
    const id = dataset?.dataset_id || "";
    if (id.startsWith("C3_")) {
        return id;
    }
    const match = id.match(/^(GCST\d+)/i);
    return match ? `Project ${match[1]}` : "Project";
}

function formatTraitDatasetProjectLabel(dataset) {
    const text = traitDatasetProjectLabel(dataset);
    if (!text.startsWith("C3_")) {
        return escapeHtml(text);
    }
    return splitFinnGenTraitId(text)
        .map((part) => `<span>${escapeHtml(part)}</span>`)
        .join("");
}

function splitFinnGenTraitId(value) {
    const text = String(value || "");
    if (!text.startsWith("C3_")) {
        return [text];
    }
    const parts = text.split("_");
    const neuroIndex = parts.findIndex((part) => part.startsWith("NEURO"));
    if (neuroIndex > 1) {
        return [
            parts.slice(0, neuroIndex).join("_"),
            parts.slice(neuroIndex).join("_"),
        ];
    }
    return [
        parts.slice(0, 2).join("_"),
        parts.slice(2).join("_"),
    ].filter(Boolean);
}

function organGroup(dataset) {
    const id = (dataset.dataset_id || "").toUpperCase();
    if (id.includes("MIX_CANCER")) return "pan-cancer";
    if (id.includes("LUNG")) return "lung";
    if (id.includes("PANCREAS")) return "pancreas";
    if (id.includes("STOMACH")) return "stomach";
    if (id.includes("SMALL_INTESTINE")) return "small-intestine";
    if (id.includes("RECTUM")) return "rectum";
    if (id.includes("COLORECTAL") || id.includes("COLON") || id.includes("RECT")) return "colorectal";
    return "other";
}

function formatIvStrengthLabel(value) {
    const text = String(value || "");
    if (text.startsWith("1e-")) {
        return `10^-${Number(text.slice(3))}`;
    }
    if (text.startsWith("-")) {
        return `10^${text}`;
    }
    return text;
}

function parseNumeric(value) {
    if (value === null || value === undefined || value === "") {
        return null;
    }
    const numeric = Number(value);
    return Number.isFinite(numeric) ? numeric : null;
}

function resolveForestInterval(row) {
    const left = parseNumeric(row.or_lci95);
    const center = parseNumeric(row.or);
    const right = parseNumeric(row.or_uci95);
    if (left === null || center === null || right === null) {
        return null;
    }
    if (left <= 0 || center <= 0 || right <= 0) {
        return null;
    }
    return {left, center, right};
}

function isDefaultForestInterval(interval) {
    return interval.left <= FOREST_DEFAULT_OR_MAX
        && interval.center <= FOREST_DEFAULT_OR_MAX
        && interval.right <= FOREST_DEFAULT_OR_MAX;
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

function animateView(viewName) {
    if (!shouldAnimate) {
        return;
    }
    const panel = document.getElementById(`${viewName}-view`);
    if (!panel || panel.classList.contains("hidden")) {
        return;
    }
    const nodes = panel.querySelectorAll(":scope > .workspace-hero, :scope > .summary-ribbon, :scope > .results-layout, :scope > .figure-intro-card, :scope > .results-figure-grid, :scope > .landing-layout");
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

document.addEventListener("DOMContentLoaded", init);
