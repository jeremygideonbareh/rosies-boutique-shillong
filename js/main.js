/**
 * Rosie's Boutique Shillong — Scroll Story, Lookbook, 3D Customizer & WhatsApp Enquiry
 */
import { BRAND_DATA, LOOKBOOK_ITEMS, REELS_ITEMS } from './catalog-data.js';
import { createAtelierScene, CRAFT_PLATES } from './scene.js';

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const smoothstep = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};

const isTouch = window.matchMedia('(pointer: coarse)').matches;
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (reducedMotion) {
  document.documentElement.classList.add('motion-off');
}

// ==========================================================================
// 1. Preloader (<= 1.2s guaranteed even on 4x CPU mobile via inline failsafe)
// ==========================================================================
function dismissPreloader() {
  if (typeof window.__dismissPreloader === 'function') {
    window.__dismissPreloader();
  }
}

// ==========================================================================
// 2. Enquiry Bag State & WhatsApp Builder
// ==========================================================================
const bag = [];
let stylingNoteText = '';
const customState = {
  colorName: 'Bordeaux Silk',
  colorHex: '#69172E',
  sashHex: '#D89AA9',
  silhouette: 'cropped',
  silhouetteLabel: 'Cropped Tweed & Midi',
  bag: 'mini',
  bagLabel: 'Structured Mini Bag',
  size: 'M',
};

const toastEl = document.getElementById('toast');
let toastTimer = null;

function showToast(msg) {
  if (!toastEl) return;
  toastEl.textContent = msg;
  toastEl.hidden = false;
  requestAnimationFrame(() => toastEl.classList.add('is-shown'));
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => {
    toastEl.classList.remove('is-shown');
    window.setTimeout(() => {
      toastEl.hidden = true;
    }, 240);
  }, 2400);
}

function updateBagUI() {
  const count = bag.length;
  const headerCount = document.getElementById('header-bag-count');
  const mobileCount = document.getElementById('mobile-bag-count');
  if (headerCount) headerCount.textContent = String(count);
  if (mobileCount) mobileCount.textContent = String(count);

  const itemsWrap = document.getElementById('tray-items');
  if (!itemsWrap) return;

  if (count === 0) {
    itemsWrap.innerHTML = `
      <div class="tray-empty">
        <p>Your enquiry bag is empty. Add pieces from the Showroom Lookbook or compose a custom 3D look.</p>
        <button type="button" class="btn btn--secondary" id="empty-browse-btn">Browse Lookbook</button>
      </div>
    `;
    const btn = document.getElementById('empty-browse-btn');
    if (btn) {
      btn.addEventListener('click', () => {
        closeTray();
        document.getElementById('collection')?.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
      });
    }
    return;
  }

  itemsWrap.innerHTML = bag
    .map(
      (item, idx) => `
      <div class="tray-item">
        <div class="tray-item__info">
          <p class="tray-item__name">${escapeHtml(item.title)}</p>
          <p class="tray-item__meta">${escapeHtml(item.meta)}</p>
        </div>
        <button type="button" class="tray-item__remove" data-remove-idx="${idx}" aria-label="Remove ${escapeHtml(item.title)}">Remove</button>
      </div>
    `
    )
    .join('');

  itemsWrap.querySelectorAll('[data-remove-idx]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const i = Number(btn.getAttribute('data-remove-idx'));
      if (!Number.isNaN(i)) {
        bag.splice(i, 1);
        updateBagUI();
        syncAddButtons();
      }
    });
  });
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function addToBag(id, title, meta) {
  const exists = bag.findIndex((b) => b.id === id);
  if (exists >= 0) {
    bag.splice(exists, 1);
    updateBagUI();
    syncAddButtons();
    showToast(`Removed “${title}”`);
    return false;
  }
  bag.push({ id, title, meta });
  updateBagUI();
  syncAddButtons();
  showToast(`Added “${title}” to enquiry`);
  return true;
}

function syncAddButtons() {
  const ids = new Set(bag.map((b) => b.id));
  document.querySelectorAll('[data-look-add]').forEach((btn) => {
    const id = btn.getAttribute('data-look-add');
    const added = ids.has(id);
    btn.classList.toggle('is-added', added);
    btn.textContent = added ? '✓' : '+';
    btn.setAttribute('aria-pressed', added ? 'true' : 'false');
  });
}

function buildWhatsAppUrl() {
  const sizeVal = document.getElementById('tray-size')?.value || customState.size;
  const areaVal = document.getElementById('tray-area')?.value || 'Rynjah Showroom Try-On / Pick-up';
  const dateVal = document.getElementById('tray-date')?.value || '';
  const trayNote = (document.getElementById('tray-note')?.value || stylingNoteText || '').trim();

  const lines = ['Hi Rosie’s Boutique Shillong, I’d like to enquire about:'];
  if (bag.length > 0) {
    bag.forEach((item, idx) => {
      lines.push(`${idx + 1}. ${item.title} (${item.meta})`);
    });
  } else {
    lines.push(`• Custom 3D Look: ${customState.colorName}, ${customState.silhouetteLabel}, ${customState.bagLabel}`);
  }
  lines.push(`Preferred Size: ${sizeVal}`);
  lines.push(`Area / Visit: ${areaVal}`);
  if (dateVal) lines.push(`Preferred Date: ${dateVal}`);
  if (trayNote) lines.push(`Note: ${trayNote}`);

  return `https://wa.me/${BRAND_DATA.whatsappIntl}?text=${encodeURIComponent(lines.join('\n'))}`;
}

// Tray open / close (with native inert focus trap on background landmarks)
const trayEl = document.getElementById('tray');
const trayBackdrop = document.getElementById('tray-backdrop');
const headerTrayBtn = document.getElementById('header-tray-btn');
const mobileTrayBtn = document.getElementById('mobile-tray-btn');
const mainEl = document.getElementById('main');
const siteHeaderEl = document.getElementById('site-header');
const footerEl = document.querySelector('.site-footer');
const mobileBarEl = document.getElementById('mobile-bar');
let lastFocusEl = null;
let lenisInstance = null;

function setBackgroundInert(flag) {
  [mainEl, siteHeaderEl, footerEl, mobileBarEl].forEach((el) => {
    if (el) el.inert = flag;
  });
}

function openTray() {
  if (!trayEl || !trayBackdrop) return;
  lastFocusEl = document.activeElement;
  const trayNoteInput = document.getElementById('tray-note');
  if (trayNoteInput && !trayNoteInput.value && stylingNoteText) {
    trayNoteInput.value = stylingNoteText;
  }
  updateBagUI();
  trayEl.hidden = false;
  trayBackdrop.hidden = false;
  setBackgroundInert(true);
  requestAnimationFrame(() => {
    trayEl.classList.add('is-open');
    trayBackdrop.classList.add('is-open');
  });
  headerTrayBtn?.setAttribute('aria-expanded', 'true');
  mobileTrayBtn?.setAttribute('aria-expanded', 'true');
  document.getElementById('tray-close-btn')?.focus();
}

function closeTray() {
  if (!trayEl || !trayBackdrop) return;
  trayEl.classList.remove('is-open');
  trayBackdrop.classList.remove('is-open');
  setBackgroundInert(false);
  headerTrayBtn?.setAttribute('aria-expanded', 'false');
  mobileTrayBtn?.setAttribute('aria-expanded', 'false');
  window.setTimeout(() => {
    trayEl.hidden = true;
    trayBackdrop.hidden = true;
    if (lastFocusEl && typeof lastFocusEl.focus === 'function') {
      lastFocusEl.focus();
    }
  }, 300);
}

headerTrayBtn?.addEventListener('click', openTray);
mobileTrayBtn?.addEventListener('click', openTray);
document.getElementById('tray-close-btn')?.addEventListener('click', closeTray);
trayBackdrop?.addEventListener('click', closeTray);
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && trayEl && !trayEl.hidden) {
    closeTray();
  }
});

document.getElementById('tray-send-wa')?.addEventListener('click', () => {
  const url = buildWhatsAppUrl();
  window.open(url, '_blank', 'noopener,noreferrer');
});

// ==========================================================================
// 3. Populate Real Instagram Lookbook (38 Real Photos) & 3 Real Reels
// ==========================================================================
const railTrack = document.getElementById('lookbook-rail');
const archiveGrid = document.getElementById('lookbook-grid');

function renderLookCard(item) {
  return `
    <article class="look-card" data-category="${escapeHtml(item.category)}">
      <div class="look-card__media">
        <img src="${item.src}" width="${item.width}" height="${item.height}" loading="lazy" decoding="async" alt="${escapeHtml(item.alt)}" />
        <button type="button" class="look-card__add" data-look-add="${item.id}" data-look-title="${escapeHtml(item.title)}" data-look-cat="${escapeHtml(item.category)}" aria-label="Add ${escapeHtml(item.title)} to enquiry bag" aria-pressed="false">+</button>
      </div>
      <div class="look-card__meta">
        <span class="look-card__cat">${escapeHtml(item.category)}</span>
        <h3 class="look-card__title">${escapeHtml(item.title)}</h3>
      </div>
    </article>
  `;
}

const signatureLooks = LOOKBOOK_ITEMS.slice(0, 12);
const archiveLooks = LOOKBOOK_ITEMS.slice(12); // Remaining 26 real photos (total 38!)

if (railTrack) {
  railTrack.innerHTML = signatureLooks.map(renderLookCard).join('');
}

const FILTER_MAP = {
  'Korean Tweed': new Set(['Korean Tweed', 'Tailored Sets', 'Evening Edit', 'Dresses & Coats']),
  Outerwear: new Set(['Outerwear', 'New Arrivals', 'Footwear & Coats']),
  'Skirts & Knits': new Set(['Skirts & Knits', 'Casualwear']),
  'Winter Street': new Set(['Winter Street', 'Menswear']),
  'Footwear & Bags': new Set(['Footwear & Bags', 'Footwear & Coats', 'Full Look', 'Accessories']),
};

function renderArchive(filter = 'All') {
  if (!archiveGrid) return;
  const list =
    filter === 'All'
      ? archiveLooks
      : LOOKBOOK_ITEMS.filter((item) => {
          const allowed = FILTER_MAP[filter];
          return allowed ? allowed.has(item.category) : item.category === filter;
        });

  archiveGrid.innerHTML = list.map(renderLookCard).join('');
  bindLookAddButtons(archiveGrid);
  syncAddButtons();
  if (window.ScrollTrigger) window.ScrollTrigger.refresh();
}

function bindLookAddButtons(root) {
  root.querySelectorAll('[data-look-add]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.getAttribute('data-look-add');
      const title = btn.getAttribute('data-look-title');
      const cat = btn.getAttribute('data-look-cat');
      addToBag(id, title, cat);
    });
  });
}

if (railTrack) bindLookAddButtons(railTrack);
renderArchive('All');

// Filter chips
const filterRow = document.getElementById('lookbook-filters');
filterRow?.addEventListener('click', (e) => {
  const chip = e.target.closest('.filter-chip');
  if (!chip) return;
  filterRow.querySelectorAll('.filter-chip').forEach((c) => {
    const active = c === chip;
    c.classList.toggle('is-active', active);
    c.setAttribute('aria-pressed', active ? 'true' : 'false');
  });
  renderArchive(chip.getAttribute('data-filter') || 'All');
});

// Statement category jump pills
document.querySelectorAll('[data-jump-cat]').forEach((pill) => {
  pill.addEventListener('click', () => {
    const cat = pill.getAttribute('data-jump-cat') || 'All';
    const targetChip = filterRow?.querySelector(`[data-filter="${cat}"]`);
    if (targetChip) targetChip.click();
    document.querySelector('.archive-block')?.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
  });
});

// Occasions quick-add buttons
document.querySelectorAll('[data-quick-add]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const label = btn.getAttribute('data-quick-add') || 'Curated Edit';
    addToBag(`edit-${label}`, label, 'Occasions Edit');
  });
});

// Rail arrow buttons (native scroll on <= 980px; Lenis-aware scroll on desktop)
document.getElementById('rail-prev')?.addEventListener('click', () => {
  if (window.innerWidth <= 980 && railTrack) {
    railTrack.scrollBy({ left: -290, behavior: reducedMotion ? 'auto' : 'smooth' });
  } else if (lenisInstance) {
    lenisInstance.scrollTo(window.scrollY - 480);
  } else {
    window.scrollBy({ top: -480, behavior: reducedMotion ? 'auto' : 'smooth' });
  }
});
document.getElementById('rail-next')?.addEventListener('click', () => {
  if (window.innerWidth <= 980 && railTrack) {
    railTrack.scrollBy({ left: 290, behavior: reducedMotion ? 'auto' : 'smooth' });
  } else if (lenisInstance) {
    lenisInstance.scrollTo(window.scrollY + 480);
  } else {
    window.scrollBy({ top: 480, behavior: reducedMotion ? 'auto' : 'smooth' });
  }
});

// Populate 3 Real Instagram Reels
const reelsGrid = document.getElementById('reels-grid');
if (reelsGrid) {
  reelsGrid.innerHTML = REELS_ITEMS.map(
    (reel) => `
    <article class="reel-card">
      <div class="reel-card__media">
        <video
          src="${reel.src}"
          poster="${reel.poster}"
          width="${reel.width}"
          height="${reel.height}"
          muted
          loop
          playsinline
          preload="none"
          aria-label="${escapeHtml(reel.title)} reel from Rosie's Boutique Shillong"
        ></video>
        <button type="button" class="reel-card__toggle" data-reel-toggle aria-pressed="false">Pause</button>
      </div>
      <div class="reel-card__foot">
        <h3 class="reel-card__title">${escapeHtml(reel.title)}</h3>
        <a class="link-btn" href="${reel.igUrl}" target="_blank" rel="noopener noreferrer">Open IG</a>
      </div>
    </article>
  `
  ).join('');

  const videos = Array.from(reelsGrid.querySelectorAll('video'));
  if (!reducedMotion && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const vid = entry.target;
          const btn = vid.parentElement?.querySelector('[data-reel-toggle]');
          if (vid.dataset.userPaused === '1') return;
          if (entry.isIntersecting) {
            vid.play().catch(() => {});
            if (btn) btn.textContent = 'Pause';
          } else {
            vid.pause();
            if (btn) btn.textContent = 'Play';
          }
        });
      },
      { threshold: 0.35 }
    );
    videos.forEach((v) => io.observe(v));
  } else {
    videos.forEach((v) => {
      const btn = v.parentElement?.querySelector('[data-reel-toggle]');
      if (btn) btn.textContent = 'Play';
    });
  }

  reelsGrid.querySelectorAll('[data-reel-toggle]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const vid = btn.parentElement?.querySelector('video');
      if (!vid) return;
      if (vid.paused) {
        vid.dataset.userPaused = '0';
        vid.play().catch(() => {});
        btn.textContent = 'Pause';
        btn.setAttribute('aria-pressed', 'false');
      } else {
        vid.dataset.userPaused = '1';
        vid.pause();
        btn.textContent = 'Play';
        btn.setAttribute('aria-pressed', 'true');
      }
    });
  });
}

// ==========================================================================
// 4. Styling Note Live Card Preview
// ==========================================================================
const noteInput = document.getElementById('styling-note-input');
const notePreview = document.getElementById('note-preview-text');
const noteCount = document.getElementById('note-char-count');
const defaultNotePreview = '“Please check availability in Size M and share closest shoulder measurements.”';

noteInput?.addEventListener('input', () => {
  stylingNoteText = noteInput.value.trim();
  if (noteCount) noteCount.textContent = `${noteInput.value.length} / 220`;
  if (notePreview) {
    notePreview.textContent = stylingNoteText ? `“${stylingNoteText}”` : defaultNotePreview;
  }
});

// ==========================================================================
// 5. Three.js 3D Atelier Stage & Live Customizer Controls
// ==========================================================================
const canvas = document.getElementById('atelier-canvas');
const customSlotEl = document.getElementById('custom-stage-slot');

const atelier = createAtelierScene({
  canvas,
  onReady: () => {
    dismissPreloader();
  },
});
atelier.state.customSlotEl = customSlotEl;

// Customizer interactive controls
function updateCustomSummary() {
  const el = document.getElementById('custom-summary-line');
  if (el) {
    el.textContent = `${customState.colorName} · ${customState.silhouetteLabel} · ${customState.bagLabel} · Size ${customState.size}`;
  }
}

document.getElementById('ctrl-colors')?.addEventListener('click', (e) => {
  const btn = e.target.closest('.color-swatch');
  if (!btn) return;
  document.querySelectorAll('#ctrl-colors .color-swatch').forEach((b) => {
    const on = b === btn;
    b.classList.toggle('is-active', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  customState.colorHex = btn.getAttribute('data-color') || '#69172E';
  customState.sashHex = btn.getAttribute('data-sash') || '#D89AA9';
  customState.colorName = btn.getAttribute('data-name') || 'Bordeaux Silk';
  const valEl = document.getElementById('val-color');
  if (valEl) valEl.textContent = customState.colorName;
  atelier.setDressColor(customState.colorHex, customState.sashHex);
  updateCustomSummary();
});

document.getElementById('ctrl-silhouettes')?.addEventListener('click', (e) => {
  const btn = e.target.closest('.choice-pill');
  if (!btn) return;
  document.querySelectorAll('#ctrl-silhouettes .choice-pill').forEach((b) => {
    const on = b === btn;
    b.classList.toggle('is-active', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  customState.silhouette = btn.getAttribute('data-silhouette') || 'cropped';
  customState.silhouetteLabel = btn.getAttribute('data-label') || 'Cropped Tweed & Midi';
  const valEl = document.getElementById('val-silhouette');
  if (valEl) valEl.textContent = customState.silhouetteLabel;
  atelier.setSilhouette(customState.silhouette);
  updateCustomSummary();
});

document.getElementById('ctrl-bags')?.addEventListener('click', (e) => {
  const btn = e.target.closest('.choice-pill');
  if (!btn) return;
  document.querySelectorAll('#ctrl-bags .choice-pill').forEach((b) => {
    const on = b === btn;
    b.classList.toggle('is-active', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  customState.bag = btn.getAttribute('data-bag') || 'mini';
  customState.bagLabel = btn.getAttribute('data-label') || 'Structured Mini Bag';
  const valEl = document.getElementById('val-bag');
  if (valEl) valEl.textContent = customState.bagLabel;
  atelier.setBag(customState.bag);
  updateCustomSummary();
});

document.getElementById('ctrl-sizes')?.addEventListener('click', (e) => {
  const btn = e.target.closest('.size-pill');
  if (!btn) return;
  document.querySelectorAll('#ctrl-sizes .size-pill').forEach((b) => {
    const on = b === btn;
    b.classList.toggle('is-active', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  customState.size = btn.getAttribute('data-size') || 'M';
  const valEl = document.getElementById('val-size');
  if (valEl) valEl.textContent = customState.size;
  const traySize = document.getElementById('tray-size');
  if (traySize) traySize.value = customState.size;
  updateCustomSummary();
});

document.getElementById('add-custom-btn')?.addEventListener('click', () => {
  const id = `custom-${customState.colorName}-${customState.silhouette}-${customState.bag}-${customState.size}`;
  const title = `Custom 3D Look (${customState.colorName})`;
  const meta = `${customState.silhouetteLabel} · ${customState.bagLabel} · Size ${customState.size}`;
  if (!bag.some((b) => b.id === id)) {
    bag.push({ id, title, meta });
    updateBagUI();
    showToast('Added Custom 3D Look to enquiry');
  } else {
    showToast('Custom Look already in your enquiry');
  }
  openTray();
});

// Pointer drag rotation inside Customizer preview frame (1:1 tracking with capture)
if (customSlotEl) {
  let dragging = false;
  let lastX = 0;
  customSlotEl.addEventListener('pointerdown', (e) => {
    dragging = true;
    lastX = e.clientX;
    customSlotEl.setPointerCapture(e.pointerId);
  });
  customSlotEl.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const dx = e.clientX - lastX;
    lastX = e.clientX;
    atelier.state.dragTargetYaw += dx * 0.011;
  });
  const endDrag = () => {
    dragging = false;
  };
  customSlotEl.addEventListener('pointerup', endDrag);
  customSlotEl.addEventListener('pointercancel', endDrag);
}

// ==========================================================================
// 6. Story HUD (Cached Badge Metrics, Clamped Orbit Badges, Beat 3 Leader)
// ==========================================================================
const storyHud = document.getElementById('story-hud');
const hudReveal = document.querySelector('[data-hud="reveal"]');
const hudPlate = document.querySelector('[data-hud="plate"]');
const hudBox = document.querySelector('[data-hud="box"]');
const orbitEls = Array.from(document.querySelectorAll('.orbit-badge'));

const leaderHalo = document.getElementById('leader-halo');
const leaderDash = document.getElementById('leader-dash');
const leaderDotRing = document.getElementById('leader-dot-ring');
const leaderDot = document.getElementById('leader-dot');
const plateChip = document.getElementById('plate-chip');
const plateChipNum = document.getElementById('plate-chip-num');
const plateChipLabel = document.getElementById('plate-chip-label');
const plateStep = document.getElementById('plate-step');
const plateTitle = document.getElementById('plate-title');
const plateCopy = document.getElementById('plate-copy');
const plateDots = Array.from(document.querySelectorAll('#plate-dots span'));

// Cache real element widths to avoid per-frame DOM reads and prevent slicing/clipping
let cachedOrbitSizes = [];
let cachedChipSize = { w: 170, h: 36 };
let lastPlateIdx = -1;

function measureHudMetrics() {
  cachedOrbitSizes = orbitEls.map((el) => ({
    w: el.offsetWidth || 132,
    h: el.offsetHeight || 34,
  }));
  if (plateChip) {
    cachedChipSize = {
      w: plateChip.offsetWidth || 170,
      h: plateChip.offsetHeight || 36,
    };
  }
}

measureHudMetrics();
window.addEventListener('resize', measureHudMetrics, { passive: true });
document.fonts?.ready?.then(measureHudMetrics);

const storyRailFill = document.getElementById('story-rail-fill');
const storyRailLabel = document.getElementById('story-rail-label');

function updateStoryHud({ storyP, isMobile }) {
  if (reducedMotion || !storyHud) return;

  const vw = window.innerWidth;
  const vh = window.innerHeight;
  // Strictly hide Story HUD when outside #story or whenever Customizer is active (ZERO stale HUD leakage!)
  const hudVisible = atelier.state.storyActive && storyP > 0.005 && storyP < 0.96 && !atelier.state.customActive;
  storyHud.classList.toggle('is-visible', hudVisible);
  storyHud.style.opacity = hudVisible ? '1' : '0';
  if (!hudVisible) {
    if (hudReveal) hudReveal.style.opacity = '0';
    if (hudPlate) hudPlate.style.opacity = '0';
    if (hudBox) hudBox.style.opacity = '0';
    return;
  }

  // Update desktop vertical story progress rail so user clearly traces the scroll path
  if (storyRailFill) {
    storyRailFill.style.transform = `scaleY(${clamp(storyP, 0, 1).toFixed(3)})`;
  }
  if (storyRailLabel) {
    const chapter = storyP < 0.22 ? '01 · Unveil' : storyP < 0.68 ? '02 · Craft' : '03 · Keepsake';
    if (storyRailLabel.textContent !== chapter) storyRailLabel.textContent = chapter;
  }

  // Beat 2: The Fitting / Reveal (0.00..0.22)
  const revealOp = smoothstep(0.01, 0.05, storyP) * (1 - smoothstep(0.18, 0.225, storyP));
  if (hudReveal) {
    hudReveal.style.opacity = revealOp.toFixed(3);
  }

  if (revealOp > 0.01) {
    // 4 perimeter orbit slots strictly tucked into outer corners clear of dress silhouette
    const padX = isMobile ? 14 : 52;
    const topSafe = isMobile ? 174 : 182;
    const botSafe = isMobile ? vh - 96 : vh - 76;
    const driftY = (storyP - 0.1) * (isMobile ? 22 : 32);
    const slots = [
      { x: padX, y: topSafe + 18 + driftY },
      { x: vw - padX, y: topSafe + 18 - driftY, right: true },
      { x: padX, y: botSafe - 46 - driftY },
      { x: vw - padX, y: botSafe - 46 + driftY, right: true },
    ];

    for (let i = 0; i < orbitEls.length; i++) {
      const el = orbitEls[i];
      const sz = cachedOrbitSizes[i] || { w: 130, h: 34 };
      const sl = slots[i];
      const rawX = sl.right ? sl.x - sz.w : sl.x;
      const x = clamp(rawX, padX, vw - sz.w - padX);
      const y = clamp(sl.y, topSafe, botSafe - sz.h);
      el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`;
    }
  }

  // Beat 3: The Atelier Plate (0.22..0.68) — 6 Equalized Craft Plates
  const plateOp = smoothstep(0.22, 0.26, storyP) * (1 - smoothstep(0.65, 0.695, storyP));
  if (hudPlate) {
    hudPlate.style.opacity = plateOp.toFixed(3);
  }

  if (plateOp > 0.01) {
    const pExplode = clamp((storyP - 0.22) / (0.68 - 0.22), 0, 1);
    const stepT = clamp((pExplode - 0.04) / 0.91, 0, 0.999);
    const idx = Math.floor(stepT * CRAFT_PLATES.length);

    if (idx !== lastPlateIdx) {
      lastPlateIdx = idx;
      const plate = CRAFT_PLATES[idx];
      if (plateChipNum) plateChipNum.textContent = plate.num;
      if (plateChipLabel) plateChipLabel.textContent = plate.label;
      if (plateStep) plateStep.textContent = `${plate.num} / 06`;
      if (plateTitle) plateTitle.textContent = plate.title;
      if (plateCopy) plateCopy.textContent = plate.copy;
      plateDots.forEach((d, di) => d.classList.toggle('is-active', di === idx));
      if (plateChip) {
        cachedChipSize.w = plateChip.offsetWidth || cachedChipSize.w;
        cachedChipSize.h = plateChip.offsetHeight || cachedChipSize.h;
      }
    }

    // Project active 3D mesh anchor to screen & place active chip cleanly in outer margin (never covering bodice!)
    const anchor = atelier.getPlateScreenAnchor(idx);
    const ax = clamp(anchor.x, 24, vw - 24);
    const ay = clamp(anchor.y, 92, vh - 210);

    // Deterministic outer margin placement per plate:
    // On mobile, anchor cleanly in open upper studio headroom above mannequin shoulders (ZERO overlap on bow/bag/sash!)
    const placeRight = idx === 0 || idx === 1 || idx === 3;
    let chipX;
    let chipY;
    if (isMobile) {
      chipX = placeRight ? vw - cachedChipSize.w - 14 : 14;
      chipY = 82;
    } else {
      chipX = placeRight
        ? clamp(Math.max(vw * 0.64, ax + 96), vw * 0.58, vw - cachedChipSize.w - 64)
        : clamp(Math.min(vw * 0.36 - cachedChipSize.w, ax - 96 - cachedChipSize.w), 48, vw * 0.42 - cachedChipSize.w);
      chipY = clamp(ay - 28, 96, vh - 220);
    }

    if (plateChip) {
      plateChip.style.transform = `translate3d(${chipX.toFixed(1)}px, ${chipY.toFixed(1)}px, 0)`;
    }

    const lineStartX = isMobile
      ? chipX + cachedChipSize.w * 0.5
      : chipX + (chipX + cachedChipSize.w * 0.5 < ax ? cachedChipSize.w : 0);
    const lineStartY = isMobile ? chipY + cachedChipSize.h : chipY + cachedChipSize.h * 0.5;

    if (leaderHalo && leaderDash && leaderDotRing && leaderDot) {
      leaderHalo.setAttribute('x1', lineStartX.toFixed(1));
      leaderHalo.setAttribute('y1', lineStartY.toFixed(1));
      leaderHalo.setAttribute('x2', ax.toFixed(1));
      leaderHalo.setAttribute('y2', ay.toFixed(1));

      leaderDash.setAttribute('x1', lineStartX.toFixed(1));
      leaderDash.setAttribute('y1', lineStartY.toFixed(1));
      leaderDash.setAttribute('x2', ax.toFixed(1));
      leaderDash.setAttribute('y2', ay.toFixed(1));

      leaderDotRing.setAttribute('cx', ax.toFixed(1));
      leaderDotRing.setAttribute('cy', ay.toFixed(1));
      leaderDot.setAttribute('cx', ax.toFixed(1));
      leaderDot.setAttribute('cy', ay.toFixed(1));
    }
  }

  // Beat 4: Packed for You (0.68..0.95)
  const boxOp = smoothstep(0.69, 0.74, storyP) * (1 - smoothstep(0.90, 0.955, storyP));
  if (hudBox) {
    hudBox.style.opacity = boxOp.toFixed(3);
  }
}

atelier.setOnFrame(updateStoryHud);

// ==========================================================================
// 7. GSAP ScrollTrigger Choreography & Desktop-Only Lenis
// ==========================================================================
function initScrollChoreography() {
  const gsap = window.gsap;
  const ScrollTrigger = window.ScrollTrigger;
  const MotionPathPlugin = window.MotionPathPlugin;

  if (!gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger, MotionPathPlugin);
  ScrollTrigger.config({ ignoreMobileResize: true });

  // Desktop-only Lenis smooth wheel (strictly disabled on touch/mobile & reduced motion!)
  if (!isTouch && !reducedMotion && typeof window.Lenis === 'function') {
    lenisInstance = new window.Lenis({
      duration: 1.05,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
      smoothTouch: false,
    });
    lenisInstance.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => {
      lenisInstance.raf(time * 1000);
    });
    gsap.ticker.lagSmoothing(0);
  }

  const heroBackdrop = document.getElementById('hero-backdrop');
  const heroCopy = document.getElementById('hero-copy');
  const heroActions = document.getElementById('hero-actions');
  const heroCue = document.getElementById('hero-scroll-cue');

  // Beat 1: Hero scroll fade (copy fades cleanly over first 30% so buttons never cross 3D sculpture)
  ScrollTrigger.create({
    trigger: '#hero',
    start: 'top top',
    end: 'bottom top',
    scrub: true,
    onUpdate: (self) => {
      const p = self.progress;
      atelier.state.heroProgress = p;

      // Crossfade Hero complementary studio backdrop into warm porcelain ground
      if (heroBackdrop) {
        const bgOp = 1 - smoothstep(0.24, 0.95, p);
        heroBackdrop.style.opacity = bgOp.toFixed(3);
      }

      // Reveal sticky mobile bar & frosted header strictly AFTER scrolling past Hero
      document.body.classList.toggle('past-hero', p > 0.62);

      if (!reducedMotion) {
        // Fast clean dissolve over first 18% of Hero so buttons NEVER pass over 3D pedestal
        const fade = 1 - smoothstep(0.0, 0.16, p);
        const shift = p * -10;
        if (heroCopy) {
          heroCopy.style.opacity = fade.toFixed(3);
          heroCopy.style.transform = `translate3d(0, ${shift.toFixed(1)}px, 0)`;
        }
        if (heroActions) {
          heroActions.style.opacity = fade.toFixed(3);
          heroActions.style.transform = `translate3d(0, ${(shift * 0.4).toFixed(1)}px, 0)`;
          heroActions.style.pointerEvents = fade > 0.15 ? 'auto' : 'none';
        }
        if (heroCue) {
          heroCue.style.opacity = (1 - smoothstep(0.0, 0.12, p)).toFixed(3);
        }
      }
    },
  });

  if (!reducedMotion) {
    // Beats 2–4: Unified Zero-Gap Sticky Story Runway
    ScrollTrigger.create({
      trigger: '#story',
      start: 'top top',
      end: 'bottom bottom',
      scrub: true,
      onUpdate: (self) => {
        atelier.state.storyProgress = self.progress;
        atelier.state.storyActive = self.isActive;
      },
      onLeave: () => {
        atelier.state.storyProgress = 1;
        atelier.state.storyActive = false;
      },
      onLeaveBack: () => {
        atelier.state.storyProgress = 0;
        atelier.state.storyActive = false;
      },
    });

    // Section 5: Word-by-word scrubbed editorial manifesto
    const statementEl = document.querySelector('[data-scrub-words]');
    if (statementEl) {
      const words = statementEl.textContent.trim().split(/\s+/);
      statementEl.innerHTML = words.map((w) => `<span class="scrub-word">${escapeHtml(w)}</span>`).join(' ');
      const wordSpans = Array.from(statementEl.querySelectorAll('.scrub-word'));
      ScrollTrigger.create({
        trigger: '#statement',
        start: 'top 76%',
        end: 'bottom 58%',
        scrub: true,
        onUpdate: (self) => {
          const litCount = Math.round(self.progress * wordSpans.length);
          for (let i = 0; i < wordSpans.length; i++) {
            wordSpans[i].classList.toggle('is-lit', i < litCount);
          }
        },
      });
    }

    // Section 6: Desktop-only Pinned Horizontal Signature Gallery (> 980px)
    const mm = gsap.matchMedia();
    mm.add('(min-width: 981px)', () => {
      const wrap = document.getElementById('lookbook-rail-wrap');
      const track = document.getElementById('lookbook-rail');
      if (!wrap || !track) return;
      const getDist = () => Math.max(0, track.scrollWidth - window.innerWidth + 48);
      const tween = gsap.to(track, {
        x: () => -getDist(),
        ease: 'none',
        scrollTrigger: {
          trigger: wrap,
          start: 'top 84px',
          end: () => `+=${Math.round(getDist() * 0.85)}`,
          pin: true,
          scrub: 0.8,
          invalidateOnRefresh: true,
        },
      });
      return () => tween.kill();
    });

    // Section 11: 3-Step How to Order MotionPath pearl bead
    const pearl = document.getElementById('order-pearl');
    const motionPath = document.getElementById('order-motion-path');
    if (pearl && motionPath && window.innerWidth > 820) {
      gsap.to(pearl, {
        motionPath: {
          path: motionPath,
          align: motionPath,
          alignOrigin: [0.5, 0.5],
        },
        ease: 'none',
        scrollTrigger: {
          trigger: '#how-to-order',
          start: 'top 72%',
          end: 'bottom 52%',
          scrub: 0.7,
        },
      });
    }
  }

  // Section 7: Live 3D Customizer exact 0px handoff to #occasions right at 64px header bottom edge
  ScrollTrigger.create({
    trigger: '#custom',
    start: 'top 76%',
    end: 'bottom 64px',
    onToggle: (self) => {
      atelier.state.customActive = self.isActive;
      if (self.isActive && storyHud) {
        storyHud.classList.remove('is-visible');
        storyHud.style.opacity = '0';
      }
    },
    onUpdate: (self) => {
      atelier.state.customProgress = self.progress;
    },
  });

  ScrollTrigger.create({
    trigger: '#occasions',
    start: 'top 64px',
    onEnter: () => {
      atelier.state.customActive = false;
    },
    onLeaveBack: () => {
      atelier.state.customActive = true;
    },
  });

  ScrollTrigger.refresh();
}

window.addEventListener('load', () => {
  initScrollChoreography();
  updateBagUI();
});
