(function () {
  const card = document.querySelector('.atlas-composition-card');
  if (!card) return;

  const organs = [
    { key: 'lung', label: 'Lung', cells: 75344, samples: 35, color: 'var(--atlas-lung)' },
    { key: 'pancreas', label: 'Pancreas', cells: 46739, samples: 26, color: 'var(--atlas-pancreas)' },
    { key: 'small_intestine', label: 'Small intestine', cells: 32869, samples: 22, color: 'var(--atlas-small-intestine)' },
    { key: 'stomach', label: 'Stomach', cells: 16478, samples: 5, color: 'var(--atlas-stomach)' },
  ];
  const totals = { cells: 171430, samples: 88 };
  const totalText = { cells: '171,430', samples: '88' };
  const totalLabel = { cells: 'cells · final atlas', samples: 'samples · final atlas' };

  const organList = card.querySelector('[data-atlas-organ-list]');
  const centerTotal = card.querySelector('[data-atlas-total]');
  const centerLabel = card.querySelector('[data-atlas-total-label]');
  const buttons = Array.from(card.querySelectorAll('[data-atlas-metric-button]'));
  const arcs = Object.fromEntries(Array.from(card.querySelectorAll('.atlas-arc')).map((arc) => [arc.dataset.organ, arc]));

  function fmt(n) {
    return n.toLocaleString('en-US');
  }

  function pct(value, total) {
    return (value / total) * 100;
  }

  function render(metric) {
    card.dataset.metric = metric;
    centerTotal.textContent = totalText[metric];
    centerLabel.textContent = totalLabel[metric];
    buttons.forEach((button) => {
      const active = button.dataset.atlasMetricButton === metric;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    let offset = 0;
    const total = totals[metric];
    organs.forEach((organ) => {
      const share = pct(organ[metric], total);
      const arc = arcs[organ.key];
      if (arc) {
        const visibleShare = Math.max(share - 1.3, 2.5);
        arc.style.strokeDasharray = `${visibleShare} ${100 - visibleShare}`;
        arc.style.strokeDashoffset = `${-offset}`;
      }
      offset += share;
    });

    const maxMetric = Math.max(...organs.map((organ) => organ[metric]));
    organList.innerHTML = organs.map((organ) => {
      const share = pct(organ[metric], total);
      const bar = (organ[metric] / maxMetric) * 100;
      return `
        <article class="atlas-organ-row atlas-organ-row-${organ.key.replace('_', '-')}">
          <span class="atlas-organ-dot" aria-hidden="true"></span>
          <div class="atlas-organ-copy">
            <strong>${organ.label}</strong>
            <small>${fmt(organ.cells)} cells · ${fmt(organ.samples)} samples</small>
          </div>
          <span class="atlas-organ-share">${fmt(organ[metric])} ${metric}</span>
          <div class="atlas-organ-bar" aria-hidden="true"><i style="width: ${bar.toFixed(1)}%;"></i></div>
        </article>
      `;
    }).join('');
  }

  buttons.forEach((button) => {
    button.addEventListener('click', () => render(button.dataset.atlasMetricButton));
  });



  function initDownloadModal() {
    const modal = document.querySelector('[data-download-modal]');
    if (!modal) return;

    const resources = {
      'single-cell-final-qs': {
        title: 'Download final QS?',
        href: '/api/downloads/single-cell-final-qs',
        filename: 'NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.qs',
        action: 'Confirm QS download',
      },
      'single-cell-final-h5ad': {
        title: 'Download final H5AD?',
        href: '/api/downloads/single-cell-final-h5ad',
        filename: 'NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.h5ad',
        action: 'Confirm H5AD download',
      },
    };

    const dialog = modal.querySelector('.download-modal');
    const title = modal.querySelector('[data-download-modal-title]');
    const confirm = modal.querySelector('[data-download-modal-confirm]');
    const triggers = Array.from(document.querySelectorAll('[data-download-modal-trigger]'));
    const closeButtons = Array.from(modal.querySelectorAll('[data-download-modal-close]'));
    let lastTrigger = null;

    function openModal(resourceId, trigger) {
      const resource = resources[resourceId];
      if (!resource || !confirm) return;
      lastTrigger = trigger || null;
      title.textContent = resource.title;
      confirm.textContent = resource.action;
      confirm.href = resource.href;
      confirm.download = resource.filename;
      modal.hidden = false;
      document.body.classList.add('download-modal-open');
      requestAnimationFrame(() => dialog.focus());
    }

    function closeModal() {
      modal.hidden = true;
      document.body.classList.remove('download-modal-open');
      if (lastTrigger) lastTrigger.focus();
    }

    triggers.forEach((trigger) => {
      trigger.addEventListener('click', (event) => {
        event.preventDefault();
        openModal(trigger.dataset.downloadModalTrigger, trigger);
      });
    });

    closeButtons.forEach((button) => button.addEventListener('click', closeModal));

    modal.addEventListener('click', (event) => {
      if (event.target === modal) closeModal();
    });

    document.addEventListener('keydown', (event) => {
      if (!modal.hidden && event.key === 'Escape') closeModal();
    });

    if (confirm) {
      confirm.addEventListener('click', () => {
        window.setTimeout(closeModal, 120);
      });
    }
  }

  initDownloadModal();

  render('cells');
})();
