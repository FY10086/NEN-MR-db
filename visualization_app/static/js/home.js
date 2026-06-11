const showcaseItems = {
    eqtl: {
        image: "/static/images/home/eqtl-workflow.webp",
        alt: "eQTL and single-cell workflow preview",
    },
    browse: {
        image: "/static/images/home/browse-workflow.webp",
        alt: "Gene browse workflow preview",
    },
    "trait-mr": {
        image: "/static/images/home/trait-mr-workflow.webp",
        alt: "Bidirectional MR workflow preview",
    },
};

function initHomeShowcase() {
    const tabs = [...document.querySelectorAll("[data-home-showcase-tab]")];
    const image = document.querySelector("[data-home-showcase-image]");

    if (!tabs.length || !image) {
        return;
    }

    tabs.forEach((tab) => {
        tab.addEventListener("click", () => {
            const item = showcaseItems[tab.dataset.homeShowcaseTab];
            if (!item) {
                return;
            }
            tabs.forEach((node) => {
                const isActive = node === tab;
                node.classList.toggle("is-active", isActive);
                node.setAttribute("aria-selected", String(isActive));
            });
            image.src = item.image;
            image.alt = item.alt;
        });
    });
}

initHomeShowcase();
