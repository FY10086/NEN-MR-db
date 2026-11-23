const THEME_STORAGE_KEY = "nen-theme";
const DEFAULT_THEME = "light";

function readStoredTheme() {
    try {
        const stored = window.localStorage.getItem(THEME_STORAGE_KEY);
        return stored === "dark" || stored === "light" ? stored : DEFAULT_THEME;
    } catch (error) {
        return DEFAULT_THEME;
    }
}

function persistTheme(theme) {
    try {
        window.localStorage.setItem(THEME_STORAGE_KEY, theme);
    } catch (error) {
        return;
    }
}

function getStoredTheme() {
    const stored = readStoredTheme();
    return stored === "dark" || stored === "light" ? stored : DEFAULT_THEME;
}

function applyTheme(theme) {
    const resolved = theme === "dark" ? "dark" : "light";
    document.documentElement.dataset.theme = resolved;
    persistTheme(resolved);
    syncThemeButtons(resolved);
    syncThemeFigures(resolved);
}

function syncThemeButtons(theme) {
    const isLight = theme === "light";
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
        button.textContent = isLight ? "Dark" : "Light";
        button.setAttribute("aria-label", isLight ? "Switch to dark theme" : "Switch to light theme");
        button.setAttribute("aria-pressed", String(!isLight));
        button.dataset.nextTheme = isLight ? "dark" : "light";
    });
}

function syncThemeFigures(theme) {
    const isLight = theme === "light";
    document.querySelectorAll("[data-theme-figure]").forEach((image) => {
        const nextSrc = isLight ? image.dataset.lightSrc : image.dataset.darkSrc;
        if (nextSrc) {
            image.src = nextSrc;
        }
    });
}

function initThemeToggle() {
    const theme = getStoredTheme();
    document.documentElement.dataset.theme = theme;
    syncThemeButtons(theme);
    syncThemeFigures(theme);
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
        button.addEventListener("click", () => {
            const nextTheme = button.dataset.nextTheme === "dark" ? "dark" : "light";
            applyTheme(nextTheme);
        });
    });
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initThemeToggle);
} else {
    initThemeToggle();
}
