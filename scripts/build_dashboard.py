#!/usr/bin/env python3
"""Compile memory/state.json into a calm, minimalist HTML study OS.

Design system: Warm Editorial Graphite & Archival Paper (05_ia_final.md + 07_design_final.md).
Works in BOTH modes:
- Live mode (http://127.0.0.1:8787 or Tailscale): checkboxes & audits persist directly to
  memory/state.json via API with an offline mutation queue fallback, and local lecture
  reports/transcripts open via /artifact/<id>/<origIdx>.
- Standalone file:/// mode: embeds state snapshot inline with localStorage overlay fallback.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "memory" / "state.json"
EXAMPLE_STATE_PATH = ROOT / "memory" / "state.example.json"
OUT_HTML = ROOT / "dashboard" / "index.html"

HTML_TEMPLATE = r"""<!doctype html>
<html lang="ru" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Куратор учёбы</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<script>
(() => {
  try {
    const m = localStorage.getItem('curator_theme_mode') || 'auto';
    const light = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
    document.documentElement.dataset.theme = m === 'dark' ? 'dark' : m === 'light' ? 'light' : (light ? 'light' : 'dark');
  } catch {}
})();
</script>
<style>
/* === 1. PRIMITIVE PALETTE (Warm Editorial Graphite & Archival Paper, OKLCH H~84°) === */
:root {
  --stone-950: #121210;
  --stone-900: #191816;
  --stone-850: #21201D;
  --stone-800: #292723;
  --stone-750: #2B2925;
  --stone-700: #38352F;
  --stone-600: #5E5A52;
  --stone-500: #7E796F;
  --stone-400: #989287;
  --stone-300: #B8B2A7;

  --paper-050: #FCFBF8;
  --paper-100: #F6F4EF;
  --paper-150: #ECE9E1;
  --paper-200: #E2DED4;
  --paper-250: #DFDBD0;
  --paper-300: #CFCAC0;

  --ink-900:   #1C1B18;
  --ink-800:   #2C2A26;
  --ink-700:   #4A4740;
  --ink-600:   #5E5951;
  --ink-500:   #757066;
  --ink-400:   #8C867C;

  --slate-300: #98B4D0;
  --slate-400: #7597B8;
  --slate-700: #355A7D;
  --slate-800: #264563;

  --crimson-300: #E8928C;
  --crimson-400: #D4655F;
  --crimson-700: #B83832;
  --crimson-800: #942823;

  --ochre-300:   #DBA963;
  --ochre-400:   #C49044;
  --ochre-700:   #8F6218;
  --ochre-800:   #754F11;

  --sage-300:    #88C2A0;
  --sage-450:    #5DA17C;
  --sage-700:    #286646;
  --sage-800:    #1F573B;

  --font-sans: 'Golos Text', 'Segoe UI Variable Text', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', 'Cascadia Mono', 'Consolas', ui-monospace, monospace;

  --text-title:   1.1875rem;
  --text-section: 0.9375rem;
  --text-body:    0.875rem;
  --text-meta:    0.75rem;

  --space-1:   4px;
  --space-1-5: 6px;
  --space-2:   8px;
  --space-3:   12px;
  --space-4:   16px;
  --space-5:   20px;
  --space-6:   24px;
  --space-7:   28px;
  --space-8:   32px;

  --radius-xs: 4px;
  --radius-sm: 6px;
  --radius-md: 9px;
  --radius-lg: 12px;
  --radius-xl: 14px;

  --ease-out-quart: cubic-bezier(0.25, 1, 0.5, 1);
}

/* === 2. SEMANTIC TOKENS — DARK DEFAULT (WCAG AA >= 4.82:1 text, >= 3.44:1 UI) === */
:root,
[data-theme="dark"] {
  color-scheme: dark;
  --color-bg-canvas:          var(--stone-950);
  --color-bg-surface:         var(--stone-900);
  --color-bg-subtle:          var(--stone-850);
  --color-bg-active:          var(--stone-800);

  --color-border-hairline:    var(--stone-750);
  --color-border-default:     var(--stone-700);
  --color-border-strong:      var(--stone-500);

  --color-text-primary:       var(--paper-150);
  --color-text-secondary:     var(--stone-300);
  --color-text-muted:         var(--stone-400);
  --color-text-disabled:      var(--stone-600);

  --color-ink-solid:          var(--paper-150);
  --color-ink-solid-hover:    var(--paper-050);
  --color-ink-on-solid:       var(--stone-950);

  --color-accent-text:        var(--slate-300);
  --color-accent-marker:      var(--slate-400);

  --color-critical-text:      var(--crimson-300);
  --color-critical-dot:       var(--crimson-400);

  --color-warn-text:          var(--ochre-300);
  --color-warn-dot:           var(--ochre-400);

  --color-ok-solid:           var(--sage-450);
  --color-ok-on-solid:        var(--stone-950);
  --color-ok-text:            var(--sage-300);

  --color-backdrop:           rgba(10, 9, 8, 0.58);
  --shadow-overlay:           0 1px 2px rgba(0, 0, 0, 0.44), 0 12px 28px -4px rgba(0, 0, 0, 0.56);
}

/* === 3. SEMANTIC TOKENS — LIGHT ARCHIVAL PAPER (WCAG AA >= 5.17:1 text, >= 3.66:1 UI) === */
[data-theme="light"] {
  color-scheme: light;
  --color-bg-canvas:          var(--paper-100);
  --color-bg-surface:         var(--paper-050);
  --color-bg-subtle:          var(--paper-150);
  --color-bg-active:          var(--paper-200);

  --color-border-hairline:    var(--paper-250);
  --color-border-default:     var(--paper-300);
  --color-border-strong:      var(--ink-500);

  --color-text-primary:       var(--ink-900);
  --color-text-secondary:     var(--ink-700);
  --color-text-muted:         var(--ink-600);
  --color-text-disabled:      var(--ink-400);

  --color-ink-solid:          var(--ink-900);
  --color-ink-solid-hover:    var(--ink-800);
  --color-ink-on-solid:       var(--paper-050);

  --color-accent-text:        var(--slate-800);
  --color-accent-marker:      var(--slate-700);

  --color-critical-text:      var(--crimson-800);
  --color-critical-dot:       var(--crimson-700);

  --color-warn-text:          var(--ochre-800);
  --color-warn-dot:           var(--ochre-700);

  --color-ok-solid:           var(--sage-700);
  --color-ok-on-solid:        var(--paper-050);
  --color-ok-text:            var(--sage-800);

  --color-backdrop:           rgba(24, 22, 19, 0.36);
  --shadow-overlay:           0 1px 2px rgba(24, 22, 19, 0.08), 0 12px 28px -6px rgba(24, 22, 19, 0.14);
}

@media (prefers-contrast: more) {
  :root, [data-theme="dark"] {
    --color-text-muted:      #B8B2A7;
    --color-border-hairline: #4A463E;
    --color-border-default:  #5C574E;
  }
  [data-theme="light"] {
    --color-text-muted:      #45413A;
    --color-border-hairline: #B5AFA2;
    --color-border-default:  #9E988B;
  }
}

/* === 4. BASE & ACCESSIBILITY === */
*, *::before, *::after { box-sizing: border-box; }
html {
  font-family: var(--font-sans);
  font-size: 16px;
  background-color: var(--color-bg-canvas);
  color: var(--color-text-primary);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  scroll-padding-block-start: 56px;
}
body { margin: 0; min-height: 100dvh; line-height: 1.5; }
button { font: inherit; color: inherit; cursor: pointer; background: transparent; border: 0; padding: 0; }
a { color: var(--color-accent-text); text-decoration: none; }
a:hover { text-decoration: underline; }
button, a, summary, input, select, [role="checkbox"] { -webkit-tap-highlight-color: transparent; }
:focus-visible { outline: 2px solid var(--color-accent-marker); outline-offset: 2px; }

.tnum, time, .time-gutter, .nav-count, .deadline-label { font-variant-numeric: tabular-nums; }
.sr-only {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0;
}

button, .chip-link, .day-pill {
  transition: background-color 140ms var(--ease-out-quart),
              border-color 140ms var(--ease-out-quart),
              color 140ms var(--ease-out-quart),
              transform 120ms var(--ease-out-quart);
}
button:active:not(:disabled), .chip-link:active, .day-pill:active { transform: scale(0.98); }
.check-btn:active .check-box { transform: scale(0.95); }

@media (hover: hover) {
  .hover-subtle:hover { background-color: var(--color-bg-subtle); }
  .btn-primary:hover  { background-color: var(--color-ink-solid-hover); }
  .chip-link:hover    { background-color: var(--color-bg-subtle); color: var(--color-text-primary); border-color: var(--color-border-strong); text-decoration: none; }
  .day-pill:hover:not([aria-pressed="true"]) { background-color: var(--color-bg-subtle); color: var(--color-text-primary); }
  .nav-tab:hover:not([aria-current="page"]) { color: var(--color-text-primary); }
  .util-btn:hover { background-color: var(--color-bg-subtle); color: var(--color-text-primary); }
  .popover-link:hover { background-color: var(--color-bg-subtle); text-decoration: none; color: var(--color-text-primary); }
  .inline-link:hover { color: var(--color-text-primary); text-decoration: underline; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
  button:active, .chip-link:active, .day-pill:active, .check-btn:active .check-box { transform: none !important; }
}

/* === 5. SHARED SHELL TRACK & STICKY HEADER === */
.shell-track {
  max-width: 960px;
  margin-inline: auto;
  padding-inline: var(--space-6);
}
.shell-header {
  position: sticky;
  top: 0;
  z-index: 40;
  background-color: var(--color-bg-surface);
  border-block-end: 1px solid var(--color-border-hairline);
}
.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  min-height: 48px;
}
.nav-tabs {
  display: flex;
  align-items: stretch;
  gap: var(--space-1);
}
.nav-tab {
  position: relative;
  min-height: 48px;
  padding-inline: 10px;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: var(--text-body);
  font-weight: 500;
  color: var(--color-text-muted);
  white-space: nowrap;
}
.nav-tab[aria-current="page"] {
  color: var(--color-text-primary);
  font-weight: 600;
}
.nav-tab[aria-current="page"]::after {
  content: '';
  position: absolute;
  inset-inline: 6px;
  bottom: -1px;
  height: 2px;
  background-color: var(--color-text-primary);
}
.nav-count {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  font-weight: 400;
  color: var(--color-text-secondary);
}
.nav-count.is-critical { color: var(--color-critical-text); font-weight: 500; }
.signal-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
  display: inline-block;
}
.signal-dot.critical { background-color: var(--color-critical-dot); }
.signal-dot.warning  { background-color: var(--color-warn-dot); }
.signal-dot.info     { background-color: var(--color-accent-marker); }
.signal-dot.ok       { background-color: var(--color-ok-solid); }
.signal-dot.muted    { width: 4px; height: 4px; background-color: var(--color-text-muted); }
.signal-dot.hollow   { background-color: transparent; border: 1.5px solid var(--color-border-strong); }

.header-utils {
  display: flex;
  align-items: center;
  gap: var(--space-1);
}
.util-wrap { position: relative; }
.util-btn {
  min-height: 36px;
  padding-inline: 8px;
  border-radius: var(--radius-sm);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-text-secondary);
  white-space: nowrap;
}
.util-btn.sync-offline {
  border: 1px solid var(--color-border-default);
  background-color: var(--color-bg-subtle);
  color: var(--color-warn-text);
}
.util-icon-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-sm);
  display: inline-grid;
  place-items: center;
  color: var(--color-text-secondary);
}
.kbd-hint {
  font-family: var(--font-mono);
  font-size: 11px;
  padding: 1px 5px;
  border: 1px solid var(--color-border-default);
  border-radius: var(--radius-xs);
  color: var(--color-text-muted);
}
.popover {
  position: absolute;
  top: calc(100% + 6px);
  inset-inline-end: 0;
  min-width: 224px;
  max-width: min(320px, calc(100vw - 24px));
  padding: 6px;
  background-color: var(--color-bg-surface);
  border: 1px solid var(--color-border-default);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-overlay);
  overscroll-behavior: contain;
  z-index: 50;
}
.popover[hidden] { display: none; }
.popover-link {
  min-height: 36px;
  padding-inline: 10px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: var(--text-body);
  color: var(--color-text-secondary);
}
.sync-meta-list {
  padding: 6px 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
}
.sync-meta-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}
.sync-meta-row span:last-child { font-family: var(--font-mono); color: var(--color-text-primary); }

/* === 6. MAIN CANVAS & VIEWS === */
.shell-main {
  padding-block: var(--space-4) 72px;
}
.view { display: none; margin-inline-start: 0; }
.view.active { display: block; }
#view-today,
#view-horizon,
#view-subjects,
#view-lectures { max-width: 960px; }

.empty-note {
  padding-block: var(--space-6);
  font-size: var(--text-body);
  color: var(--color-text-muted);
}

/* === 7. SHARED CONTROLS === */
.segmented {
  display: inline-flex;
  gap: 3px;
  padding: 3px;
  background-color: var(--color-bg-subtle);
  border: 1px solid var(--color-border-hairline);
  border-radius: var(--radius-md);
}
.seg-btn {
  min-height: 34px;
  padding-inline: 11px;
  border-radius: var(--radius-sm);
  border: 1px solid transparent;
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-text-secondary);
  white-space: nowrap;
}
.seg-btn[aria-pressed="true"] {
  background-color: var(--color-bg-surface);
  border-color: var(--color-border-default);
  color: var(--color-text-primary);
  font-weight: 600;
}

.btn-primary {
  background-color: var(--color-ink-solid);
  color: var(--color-ink-on-solid);
  border: 0;
  border-radius: var(--radius-sm);
  min-height: 36px;
  padding-inline: 12px;
  font-size: var(--text-meta);
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}
.btn-ghost {
  border: 1px solid var(--color-border-default);
  color: var(--color-accent-text);
  border-radius: var(--radius-sm);
  min-height: 36px;
  padding-inline: 10px;
  font-size: var(--text-meta);
  font-weight: 500;
  white-space: nowrap;
}
.btn-inline {
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-accent-text);
  padding-block: 4px;
}
.chip-link {
  min-height: 32px;
  padding-inline: 10px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border-default);
  background-color: transparent;
  color: var(--color-text-secondary);
  font-size: var(--text-meta);
  font-weight: 500;
  white-space: nowrap;
  flex-shrink: 0;
}
.inline-link {
  color: var(--color-text-secondary);
  font-size: var(--text-meta);
  font-weight: 500;
  white-space: nowrap;
  flex-shrink: 0;
}

/* Zero-hack 44x44px tactile checkbox */
.check-btn {
  width: 44px;
  height: 44px;
  padding: 0;
  border: 0;
  background: transparent;
  display: inline-grid;
  place-items: center;
  flex-shrink: 0;
}
.check-box {
  width: 18px;
  height: 18px;
  border-radius: var(--radius-sm);
  border: 1.5px solid var(--color-border-strong);
  display: inline-grid;
  place-items: center;
  transition: background-color 140ms var(--ease-out-quart), border-color 140ms var(--ease-out-quart), transform 120ms var(--ease-out-quart);
}
.check-btn[aria-checked="true"] .check-box {
  background-color: var(--color-ok-solid);
  border-color: var(--color-ok-solid);
  color: var(--color-ok-on-solid);
}
.check-btn svg { display: none; }
.check-btn[aria-checked="true"] svg { display: block; }

.pin-slot {
  width: 44px;
  height: 44px;
  display: inline-grid;
  place-items: center;
  color: var(--color-text-muted);
  flex-shrink: 0;
}
.milestone-slot {
  width: 44px;
  min-height: 44px;
  display: inline-grid;
  place-items: center;
  flex-shrink: 0;
}
.milestone-tag {
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: var(--color-text-secondary);
  background-color: var(--color-bg-subtle);
  border: 1px solid var(--color-border-default);
  border-radius: var(--radius-xs);
  padding: 1px 4px;
  white-space: nowrap;
}

.section-heading {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--space-3);
  padding-block-end: var(--space-2);
  border-block-end: 1px solid var(--color-border-hairline);
  margin: 0 0 var(--space-1);
}
.section-heading h2 {
  margin: 0;
  font-size: var(--text-section);
  font-weight: 600;
  letter-spacing: -0.01em;
  text-wrap: balance;
  display: inline-flex;
  align-items: baseline;
  gap: 8px;
}
.section-count {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  font-weight: 400;
  color: var(--color-text-muted);
}

/* Deep-link arrival flash */
.deep-link-highlight {
  background-color: var(--color-bg-active) !important;
  transition: background-color 900ms var(--ease-out-quart);
}

/* === 8. VIEW 1: СЕГОДНЯ === */
.day-strip-bar {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-block-end: 14px;
}
.day-strip {
  display: flex;
  gap: 6px;
  overflow-x: auto;
  scrollbar-width: none;
  padding-block: 2px;
  padding-inline-end: 24px;
  flex: 1;
  min-width: 0;
  -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 24px), transparent);
  mask-image: linear-gradient(to right, #000 calc(100% - 24px), transparent);
}
.day-strip::-webkit-scrollbar { display: none; }
.day-pill {
  min-height: 40px;
  padding-inline: 10px;
  border-radius: var(--radius-sm);
  border: 1px solid transparent;
  background: transparent;
  color: var(--color-text-secondary);
  font-size: var(--text-meta);
  font-weight: 500;
  white-space: nowrap;
  flex-shrink: 0;
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.day-pill[aria-pressed="true"] {
  background-color: var(--color-bg-active);
  border: 1.5px solid var(--color-border-strong);
  color: var(--color-text-primary);
  font-weight: 600;
}
.day-pill.is-today::after {
  content: '';
  position: absolute;
  bottom: 3px;
  left: 50%;
  transform: translateX(-50%);
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background-color: var(--color-accent-marker);
}
.day-check { color: var(--color-ok-text); font-weight: 600; }

.today-subhead {
  margin-block-end: var(--space-5);
}
.today-subhead-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px 16px;
  flex-wrap: wrap;
}
.today-title-wrap {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 4px 10px;
  min-width: 0;
}
.today-title-wrap h1 {
  margin: 0;
  font-size: var(--text-title);
  font-weight: 600;
  line-height: 1.25;
  letter-spacing: -0.015em;
  text-wrap: balance;
}
.today-meta-inline {
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
}
.progress-hairline {
  width: 100%;
  height: 2px;
  background-color: var(--color-border-hairline);
  margin-block-start: 10px;
  overflow: hidden;
}
.progress-hairline-fill {
  height: 100%;
  background-color: var(--color-accent-marker);
  transition: width 220ms var(--ease-out-quart);
}

/* Zone A: Unread Top Audits */
.unread-audits {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  margin-block-end: var(--space-6);
}
.audit-slip {
  position: relative;
  background-color: var(--color-bg-surface);
  border: 1px solid var(--color-border-default);
  border-radius: var(--radius-lg);
  padding: 12px 14px 12px 17px;
  overflow: hidden;
}
.audit-slip::before {
  content: '';
  position: absolute;
  inset-block: 0;
  inset-inline-start: 0;
  width: 3px;
  background-color: var(--color-accent-marker);
}
.audit-slip.sev-critical::before { background-color: var(--color-critical-dot); }
.audit-slip.sev-warning::before  { background-color: var(--color-warn-dot); }
.audit-meta-line {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  font-size: var(--text-meta);
  color: var(--color-text-muted);
  margin-block-end: 4px;
}
.audit-sev { font-weight: 600; }
.audit-sev.critical { color: var(--color-critical-text); }
.audit-sev.warning  { color: var(--color-warn-text); }
.audit-sev.info     { color: var(--color-accent-text); }
.audit-slip-title {
  margin: 0 0 8px;
  font-size: var(--text-section);
  font-weight: 600;
  line-height: 1.35;
  color: var(--color-text-primary);
  text-wrap: balance;
}
.audit-bullets {
  margin: 0;
  padding-inline-start: 16px;
  font-size: var(--text-body);
  line-height: 1.48;
  color: var(--color-text-secondary);
  max-width: 66ch;
  text-wrap: pretty;
}
.audit-bullets li { margin-block: 5px; }
.audit-bullets li.clamped-extra { display: none; }
.audit-slip.is-expanded .audit-bullets li.clamped-extra { display: list-item; }
.audit-item-links {
  display: inline-flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-inline-start: 6px;
}
.audit-item-link {
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-accent-text);
  white-space: nowrap;
}
.audit-item-link:hover { text-decoration: underline; }
.audit-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  margin-block-start: 10px;
}
.audit-actions-right {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-inline-start: auto;
}

/* Zone B: Carry-Over Strip */
.carryover-band {
  background-color: var(--color-bg-subtle);
  border: 1px solid var(--color-border-hairline);
  border-radius: var(--radius-lg);
  padding: 8px 12px;
  margin-block-end: var(--space-5);
}
.carryover-head {
  font-size: var(--text-meta);
  font-weight: 600;
  color: var(--color-warn-text);
  margin-block-end: 4px;
}
.carryover-row {
  display: flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  border-block-start: 1px solid var(--color-border-hairline);
}
.carryover-row:first-of-type { border-block-start: 0; }
.carryover-date {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-warn-text);
  flex-shrink: 0;
}
.rest-carryover-details summary {
  min-height: 40px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  list-style: none;
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-text-secondary);
}
.rest-carryover-details summary::-webkit-details-marker { display: none; }

/* Zone C: Swiss Timetable Spine */
.rest-note {
  padding-block: 14px 18px;
  font-size: var(--text-body);
  color: var(--color-text-secondary);
  border-block-end: 1px solid var(--color-border-hairline);
}
.timetable-row {
  display: grid;
  grid-template-columns: 92px 44px minmax(0, 1fr);
  column-gap: var(--space-2);
  align-items: start;
  min-height: 44px;
  padding-block: 6px;
  padding-inline: 6px;
  border-block-end: 1px solid var(--color-border-hairline);
}
.timetable-row.is-now {
  background-color: var(--color-bg-subtle);
  box-shadow: inset 2px 0 0 var(--color-accent-marker);
}
.timetable-row.is-next {
  box-shadow: inset 1.5px 0 0 var(--color-border-strong);
}
.time-gutter {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  white-space: nowrap;
  display: flex;
  flex-direction: column;
  line-height: 1.35;
  padding-block-start: 12px;
}
.time-gutter .time-sub {
  color: var(--color-text-muted);
}
.time-gutter .time-end-mobile { display: none; }
.row-content {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding-block-start: 11px;
}
.row-main {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  min-width: 0;
}
.row-title-block {
  min-width: 0;
  flex: 1;
}
.row-title {
  font-size: var(--text-body);
  font-weight: 500;
  color: var(--color-text-primary);
  overflow-wrap: anywhere;
}
.timetable-row.is-done .row-title,
.task-row.is-done .row-title,
.lec-row.is-done .row-title {
  color: var(--color-text-muted);
  text-decoration: line-through;
  text-decoration-thickness: 1px;
}
.timetable-row.is-exempt .row-title,
.timetable-row.is-exempt .time-gutter {
  color: var(--color-text-muted);
  font-weight: 400;
}
.cue-label {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  font-weight: 500;
  margin-inline-end: 6px;
}
.cue-label.now  { color: var(--color-accent-text); }
.cue-label.next { color: var(--color-text-secondary); }
.row-trailing {
  display: inline-flex;
  align-items: baseline;
  gap: 8px;
  flex-shrink: 0;
  font-size: var(--text-meta);
  color: var(--color-text-muted);
}
.row-notes-toggle {
  font-size: var(--text-meta);
  color: var(--color-text-muted);
  padding-block: 2px;
  text-align: start;
}
.row-notes-body {
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  line-height: 1.5;
  max-width: 66ch;
  padding-block: 4px 6px;
  text-wrap: pretty;
}
.row-notes-body[hidden] { display: none; }

/* Dynamic Lunch Breathing Rule */
.lunch-rule {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-block: 14px;
  padding-inline: 6px;
  border-block-end: 1px solid var(--color-border-hairline);
}
.lunch-label {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-text-muted);
  white-space: nowrap;
}
.lunch-dash {
  flex: 1;
  height: 0;
  border-block-start: 1px dashed var(--color-border-default);
}

/* Zone D: Read Audits Archive Below Tasks */
.read-audits {
  margin-block-start: var(--space-8);
}
.read-audits-label {
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-text-muted);
  margin-block-end: 6px;
}
.read-audit-row {
  border-block-start: 1px solid var(--color-border-hairline);
}
.read-audit-row summary {
  min-height: 40px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  list-style: none;
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
}
.read-audit-row summary::-webkit-details-marker { display: none; }
.read-audit-check { color: var(--color-ok-text); font-weight: 600; flex-shrink: 0; }
.read-audit-ts { font-family: var(--font-mono); color: var(--color-text-muted); flex-shrink: 0; }
.read-audit-title { min-width: 0; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.read-audit-chev { color: var(--color-text-muted); flex-shrink: 0; transition: transform 140ms var(--ease-out-quart); }
.read-audit-row[open] .read-audit-chev { transform: rotate(180deg); }
.read-audit-body {
  padding: 6px 0 14px 22px;
  max-width: 66ch;
  font-size: var(--text-body);
  color: var(--color-text-secondary);
}
.read-audit-foot {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-block-start: 10px;
}

/* === 9. VIEW 2: ГОРИЗОНТ === */
.windows-strip {
  margin-block-end: var(--space-7);
}
.window-row {
  display: grid;
  grid-template-columns: 92px minmax(0, 1fr);
  column-gap: 12px;
  min-height: 40px;
  padding-block: 7px;
  border-block-end: 1px solid var(--color-border-hairline);
  align-items: baseline;
}
.window-span {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  white-space: nowrap;
}
.window-span .span-end-mobile { display: inline; }
.horizon-switch-wrap {
  margin-block-end: var(--space-6);
}
.task-bucket {
  margin-block-end: var(--space-8);
}
.task-row {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) auto;
  column-gap: var(--space-2);
  align-items: start;
  min-height: 44px;
  padding-block: 5px;
  border-block-end: 1px solid var(--color-border-hairline);
}
.task-body {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding-block-start: 11px;
}
.task-meta-inline {
  font-size: var(--text-meta);
  color: var(--color-text-muted);
  white-space: nowrap;
}
.task-right {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  padding-block-start: 12px;
}
.task-right.is-critical { color: var(--color-critical-text); font-weight: 500; }
.link-slot {
  width: 16px;
  display: inline-flex;
  justify-content: center;
  flex-shrink: 0;
}
.collapsed-bucket {
  margin-block-start: var(--space-7);
}
.collapsed-bucket summary {
  min-height: 40px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  list-style: none;
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-text-muted);
  border-block-end: 1px solid var(--color-border-hairline);
}
.collapsed-bucket summary::-webkit-details-marker { display: none; }
.agenda-date-head {
  font-size: var(--text-section);
  font-weight: 600;
  margin: var(--space-6) 0 var(--space-1);
  padding-block-end: var(--space-1-5);
  border-block-end: 1px solid var(--color-border-hairline);
}

/* === 10. VIEW 3: ПРЕДМЕТЫ === */
.filter-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 6px;
  margin-block-end: var(--space-6);
}
.filter-btn {
  min-height: 36px;
  padding-inline: 10px;
  border-radius: var(--radius-sm);
  border: 1px solid transparent;
  font-size: var(--text-meta);
  font-weight: 500;
  color: var(--color-text-secondary);
}
.filter-btn[aria-pressed="true"] {
  background-color: var(--color-bg-active);
  border-color: var(--color-border-strong);
  color: var(--color-text-primary);
  font-weight: 600;
}
.subj-group {
  margin-block-end: var(--space-7);
}
.subj-group-title {
  font-size: var(--text-meta);
  font-weight: 600;
  color: var(--color-text-muted);
  padding-block-end: 6px;
  border-block-end: 1px solid var(--color-border-hairline);
}
.subj-row-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  border-block-end: 1px solid var(--color-border-hairline);
}
.subj-trigger {
  flex: 1;
  min-width: 0;
  min-height: 44px;
  padding-inline: 6px;
  display: flex;
  align-items: center;
  gap: 10px;
  text-align: start;
}
.subj-dot-slot {
  width: 10px;
  display: inline-grid;
  place-items: center;
  flex-shrink: 0;
}
.subj-line {
  min-width: 0;
  flex: 1;
  display: flex;
  align-items: baseline;
  gap: 6px;
  overflow: hidden;
}
.subj-crit-prefix {
  font-size: var(--text-meta);
  font-weight: 600;
  color: var(--color-critical-text);
  flex-shrink: 0;
}
.subj-name {
  font-size: var(--text-body);
  font-weight: 500;
  color: var(--color-text-primary);
  white-space: nowrap;
  flex-shrink: 0;
}
.subj-status {
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.subj-chev {
  color: var(--color-text-muted);
  flex-shrink: 0;
  transition: transform 140ms var(--ease-out-quart);
}
.subj-trigger[aria-expanded="true"] .subj-chev { transform: rotate(180deg); }

.subj-quick-link {
  min-width: 102px;
  justify-content: center;
}
.subj-dossier {
  margin-inline-start: 14px;
  padding: 12px 0 18px 16px;
  border-inline-start: 2px solid var(--color-border-default);
  border-block-end: 1px solid var(--color-border-hairline);
}
.subj-dossier[hidden] { display: none; }
.dossier-meta {
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  margin-block-end: 10px;
}
.dossier-now {
  margin: 0 0 12px;
  padding-inline-start: 16px;
  font-size: var(--text-body);
  color: var(--color-text-primary);
  max-width: 66ch;
}
.dossier-now li { margin-block: 4px; }
.dossier-links {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-block-end: 14px;
}
.assign-ledger { margin-block-end: 10px; }
.assign-row {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(0, 1.2fr) 76px auto;
  gap: 10px;
  padding-block: 7px;
  border-block-start: 1px solid var(--color-border-hairline);
  font-size: var(--text-meta);
  align-items: baseline;
}
.assign-title { font-weight: 500; color: var(--color-text-primary); overflow-wrap: anywhere; }
.assign-notes { color: var(--color-text-secondary); overflow-wrap: anywhere; }
.assign-date  { font-family: var(--font-mono); color: var(--color-text-muted); white-space: nowrap; }
.assign-state { font-weight: 500; white-space: nowrap; color: var(--color-text-secondary); }
.assign-state.todo { color: var(--color-critical-text); }
.assign-state.graded, .assign-state.exempt { color: var(--color-ok-text); }
.dossier-sub details {
  border-block-start: 1px solid var(--color-border-hairline);
}
.dossier-sub summary {
  min-height: 36px;
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  list-style: none;
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
}
.dossier-sub summary::-webkit-details-marker { display: none; }
.dossier-sub ul {
  margin: 0 0 10px;
  padding-inline-start: 16px;
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  max-width: 66ch;
}
.dossier-sub li { margin-block: 3px; }

/* === 11. VIEW 4: ЛЕКЦИИ === */
.lec-section { margin-block-end: var(--space-8); }
.lec-row {
  display: grid;
  grid-template-columns: 76px 44px minmax(0, 1fr);
  column-gap: 8px;
  align-items: start;
  padding-block: 10px;
  border-block-end: 1px solid var(--color-border-hairline);
}
.lec-row.is-archive {
  grid-template-columns: 76px minmax(0, 1fr);
  column-gap: 12px;
  padding-block: 8px;
}
.lec-gutter {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  padding-block-start: 12px;
  line-height: 1.35;
}
.lec-row.is-archive .lec-gutter { padding-block-start: 2px; }
.lec-dur { color: var(--color-text-muted); display: block; }
.lec-body { min-width: 0; padding-block-start: 11px; }
.lec-row.is-archive .lec-body { padding-block-start: 0; }
.lec-partial { color: var(--color-warn-text); font-size: var(--text-meta); font-weight: 500; white-space: nowrap; }
.lec-summary {
  margin: 4px 0 0;
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
  cursor: pointer;
}
.lec-summary.is-expanded {
  display: block;
  -webkit-line-clamp: unset;
  max-width: 66ch;
  text-wrap: pretty;
}
.lec-links {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-block-start: 8px;
}
.lec-links .chip-link { min-height: 30px; padding-inline: 9px; }
.archive-head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding-block-end: var(--space-2);
  border-block-end: 1px solid var(--color-border-hairline);
  margin-block-end: var(--space-1);
}
.archive-head-row h2 { margin: 0; font-size: var(--text-section); font-weight: 600; display: inline-flex; gap: 8px; align-items: baseline; }
.archive-select-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
}
.archive-select-wrap svg {
  position: absolute;
  inset-inline-end: 9px;
  pointer-events: none;
  color: var(--color-text-muted);
}
.archive-select {
  appearance: none;
  -webkit-appearance: none;
  min-height: 34px;
  padding-inline: 10px 28px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border-default);
  background-color: var(--color-bg-surface);
  color: var(--color-text-primary);
  font-family: var(--font-sans);
  font-size: var(--text-meta);
  cursor: pointer;
}

/* === 12. GLOBAL SEARCH <dialog> & TOAST === */
dialog#searchDialog {
  width: min(560px, calc(100vw - 24px));
  max-height: min(520px, calc(100dvh - 32px));
  margin: 8vh auto auto;
  padding: 0;
  background-color: var(--color-bg-surface);
  color: var(--color-text-primary);
  border: 1px solid var(--color-border-default);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-overlay);
  overflow: hidden;
}
dialog#searchDialog[open] {
  display: flex;
  flex-direction: column;
}
dialog#searchDialog::backdrop { background: var(--color-backdrop); }
.search-input-bar {
  display: flex;
  align-items: center;
  border-block-end: 1px solid var(--color-border-hairline);
  padding-inline: 14px 8px;
}
.search-input-bar:focus-within { border-block-end-color: var(--color-accent-marker); }
#searchDialogInput {
  height: 48px;
  width: 100%;
  border: 0;
  background: transparent;
  color: var(--color-text-primary);
  font-family: var(--font-sans);
  font-size: 1rem;
  outline: none;
}
#searchDialogInput::placeholder { color: var(--color-text-muted); }
.search-results {
  padding: 8px;
  overflow-y: auto;
  overscroll-behavior: contain;
  flex: 1;
}
.search-hit {
  width: 100%;
  min-height: 42px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  text-align: start;
}
.search-hit[aria-selected="true"] {
  background-color: var(--color-bg-subtle);
  box-shadow: inset 2px 0 0 var(--color-accent-marker);
}
.search-hit-main { min-width: 0; flex: 1; }
.search-hit-kind {
  font-family: var(--font-mono);
  font-size: var(--text-meta);
  color: var(--color-text-muted);
}
.search-hit-title {
  font-size: var(--text-body);
  color: var(--color-text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.search-hit-go {
  font-size: var(--text-meta);
  color: var(--color-text-secondary);
  white-space: nowrap;
  flex-shrink: 0;
}
.search-foot {
  padding: 7px 14px;
  border-block-start: 1px solid var(--color-border-hairline);
  font-size: var(--text-meta);
  color: var(--color-text-muted);
  display: flex;
  justify-content: space-between;
  gap: 8px;
}

.bridge-toast {
  position: fixed;
  bottom: 16px;
  inset-inline-end: 16px;
  max-width: 420px;
  z-index: 45;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 12px;
  background-color: var(--color-bg-surface);
  border: 1px solid var(--color-border-strong);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-overlay);
}
.bridge-toast[hidden] { display: none; }
.bridge-toast-msg { font-size: var(--text-body); color: var(--color-text-primary); min-width: 0; }
.bridge-toast-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
.bridge-toast .btn-primary { min-height: 34px; }
.toast-close {
  width: 34px; height: 34px; border-radius: var(--radius-sm);
  display: inline-grid; place-items: center; color: var(--color-text-muted);
}

/* === 13. RESPONSIVE BREAKPOINTS (360px -> 3440px) === */
@media (max-width: 859px) {
  .kbd-hint { display: none; }
}
@media (max-width: 719px) {
  html { scroll-padding-block-start: 92px; }
  .header-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 0;
    min-height: 84px;
  }
  .header-utils {
    order: -1;
    min-height: 40px;
    justify-content: space-between;
    border-block-end: 1px solid var(--color-border-hairline);
  }
  .header-utils-right {
    display: inline-flex;
    align-items: center;
    gap: 2px;
  }
  .util-btn { min-height: 40px; padding-inline: 7px; }
  .nav-tabs {
    min-height: 44px;
    justify-content: space-between;
    gap: 2px;
  }
  .nav-tab {
    min-height: 44px;
    padding-inline: 6px;
    font-size: 0.875rem;
  }
  .popover { inset-inline-end: 0; }
  #syncMenu { inset-inline-start: 0; inset-inline-end: auto; }
}
@media (max-width: 639px) {
  .shell-track { padding-inline: var(--space-4); }
  .timetable-row {
    grid-template-columns: 56px 44px minmax(0, 1fr);
    column-gap: var(--space-1);
    align-items: start;
    padding-block: 6px;
    padding-inline: 2px;
  }
  .time-gutter { padding-block-start: 10px; }
  .time-gutter .time-range-desktop { display: none; }
  .time-gutter .time-end-mobile { display: block; color: var(--color-text-muted); }
  .row-content { padding-block-start: 9px; }
  .row-main { flex-direction: column; gap: 3px; }
  .window-row { grid-template-columns: 56px minmax(0, 1fr); column-gap: 10px; }
  .window-span .span-end-mobile { display: block; color: var(--color-text-muted); }
  .task-row {
    grid-template-columns: 44px minmax(0, 1fr);
    align-items: start;
    padding-block: 7px;
  }
  .task-body { padding-block-start: 8px; }
  .task-right { grid-column: 2; margin-block-start: 3px; }
  .assign-row { grid-template-columns: 1fr auto; gap: 3px 10px; }
  .assign-notes { grid-column: 1; }
  .assign-date { grid-column: 2; text-align: end; }
  .lec-row { grid-template-columns: 56px 44px minmax(0, 1fr); }
  .lec-row.is-archive { grid-template-columns: 56px minmax(0, 1fr); }
  .archive-select { font-size: 1rem; }
  .bridge-toast { inset-inline: 12px; max-width: none; }
}
@media (max-width: 399px) {
  .nav-tab { font-size: 0.8125rem; padding-inline: 4px; gap: 3px; }
  .subj-status { display: none; }
}
</style>
</head>
<body>
<header class="shell-header">
  <div class="shell-track">
    <div class="header-bar">
      <nav class="nav-tabs" id="mainNav" aria-label="Разделы куратора">
        <button type="button" class="nav-tab" data-view="today" aria-current="page">
          <span>Сегодня</span>
          <span class="nav-count" id="badgeTodayCount"></span>
          <span class="signal-dot" id="badgeTodayDot" hidden></span>
        </button>
        <button type="button" class="nav-tab" data-view="horizon">
          <span>Горизонт</span>
          <span class="nav-count" id="badgeHorizonCount"></span>
        </button>
        <button type="button" class="nav-tab" data-view="subjects">
          <span>Предметы</span>
        </button>
        <button type="button" class="nav-tab" data-view="lectures">
          <span>Лекции</span>
          <span class="nav-count" id="badgeLecCount"></span>
        </button>
      </nav>

      <div class="header-utils">
        <div class="util-wrap">
          <button type="button" class="util-btn" id="syncBtn" aria-expanded="false" aria-controls="syncMenu">
            <span class="signal-dot hollow" id="syncDot" aria-hidden="true"></span>
            <span class="tnum" id="syncLabel">Локально</span>
          </button>
          <div class="popover" id="syncMenu" hidden></div>
        </div>

        <div class="header-utils-right" style="display:inline-flex;align-items:center;gap:2px">
          <button type="button" class="util-btn" id="searchOpenBtn" aria-label="Глобальный поиск">
            <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg>
            <span>Поиск</span>
            <kbd class="kbd-hint">Ctrl K</kbd>
          </button>

          <div class="util-wrap">
            <button type="button" class="util-btn" id="portalsBtn" aria-expanded="false" aria-controls="portalsMenu">
              <span>Порталы ▾</span>
            </button>
            <div class="popover" id="portalsMenu" hidden></div>
          </div>

          <button type="button" class="util-btn" id="themeToggle" aria-label="Тема: авто (как в системе)" title="Тема: авто (как в системе)">
            <svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="8" cy="8" r="5.5"/><path d="M8 2.5v11a5.5 5.5 0 0 1 0-11z" fill="currentColor" stroke="none"/></svg>
            <span id="themeModeLabel">Авто</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</header>

<main class="shell-main">
  <div class="shell-track">
    <section class="view active" id="view-today" aria-label="План на день"></section>
    <section class="view" id="view-horizon" aria-label="Задачи, пары и семестровые окна"></section>
    <section class="view" id="view-subjects" aria-label="Предметы и треки"></section>
    <section class="view" id="view-lectures" aria-label="Лекции и архив"></section>
  </div>
</main>

<dialog id="searchDialog" aria-label="Глобальный поиск">
  <div class="search-input-bar">
    <input id="searchDialogInput" type="search" placeholder="Поиск по плану, задачам, предметам, лекциям, аудитам..." autocomplete="off">
    <button type="button" class="toast-close" id="searchCloseBtn" aria-label="Закрыть поиск">✕</button>
  </div>
  <div class="search-results" id="searchResults" role="listbox"></div>
  <div class="search-foot">
    <span>↑↓ выбор · Enter перейти · Esc закрыть</span>
    <span class="tnum" id="searchCountLabel"></span>
  </div>
</dialog>

<div class="bridge-toast" id="taskBridgeToast" role="status" aria-live="polite" hidden>
  <span class="bridge-toast-msg" id="toastMsg"></span>
  <div class="bridge-toast-actions" id="toastActions"></div>
</div>

<script>
const EMBEDDED_STATE = __EMBEDDED_STATE_JSON__;
const IS_HTTP = location.protocol === 'http:' || location.protocol === 'https:';
const LS_PFX = (EMBEDDED_STATE && EMBEDDED_STATE.meta && EMBEDDED_STATE.meta.storage_prefix) || 'curator';
const LS_LOCAL = `${LS_PFX}_local_overrides_v1`;
const LS_QUEUE = `${LS_PFX}_pending_ops_v1`;
const LS_READ_TODAY = `${LS_PFX}_read_today_v1`;

let STATE = normalizeState(JSON.parse(JSON.stringify(EMBEDDED_STATE)));
let currentView = 'today';
let selectedPlanDate = '';
let trackFilter = 'all';
let horizonMode = 'tasks';
let subjFilter = 'all';
let archiveSubjFilter = 'all';
let expandedSubjects = new Set();
let expandedNotes = new Set();
let expandedAudits = new Set();
let expandedSummaries = new Set();
let searchHits = [];
let searchSelectedIdx = 0;
let lastFocusBeforeSearch = null;
let syncState = IS_HTTP ? 'connecting' : 'local';
let toastTimer = null;

const CHECK_SVG = '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.2 6.4L4.8 9L9.8 3.2"/></svg>';
const PIN_SVG = '<svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="10" height="9" rx="1.5"/><path d="M5.5 2.5v2.5M10.5 2.5v2.5M3 7h10"/></svg>';
const CHEV_SVG = '<svg class="subj-chev" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 6.2L8 9.8l3.5-3.6"/></svg>';

function normalizeState(st) {
  (st.lectures || []).forEach(l => {
    l.links = (l.links || []).map((lk, idx) => ({ ...lk, origIdx: typeof lk.origIdx === 'number' ? lk.origIdx : idx }));
  });
  return st;
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

function localDateISO(d = new Date()) {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function stateTzOffset() {
  const tz = STATE.meta?.timezone;
  if (tz) {
    try {
      const parts = new Intl.DateTimeFormat('en-US', { timeZone: tz, timeZoneName: 'longOffset' }).formatToParts(new Date());
      const tzVal = parts.find(p => p.type === 'timeZoneName')?.value || '';
      const m = tzVal.match(/GMT([+-]\d{2}:\d{2})/);
      if (m) return m[1];
      if (tzVal === 'GMT') return '+00:00';
    } catch {}
  }
  const m2 = String(STATE.meta?.updated_at || '').match(/([+-]\d{2}:\d{2})$/);
  if (m2) return m2[1];
  const off = -new Date().getTimezoneOffset();
  const sign = off >= 0 ? '+' : '-';
  const hh = String(Math.floor(Math.abs(off) / 60)).padStart(2, '0');
  const mm = String(Math.abs(off) % 60).padStart(2, '0');
  return `${sign}${hh}:${mm}`;
}

function draftHref(relPath) {
  const clean = String(relPath || '').replace(/^\/+/, '');
  return IS_HTTP ? `/draft/${encodeURI(clean)}` : `../drafts/${encodeURI(clean)}`;
}

function addDaysISO(iso, delta) {
  const d = new Date(iso + 'T12:00:00' + stateTzOffset());
  d.setDate(d.getDate() + delta);
  return localDateISO(d);
}

function fmtDDMM(iso) {
  if (!iso) return '';
  const m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? `${m[3]}.${m[2]}` : '';
}

function fmtMins(m) {
  const n = Math.max(0, Math.round(Number(m) || 0));
  if (!n) return '';
  if (n < 60) return `${n} мин`;
  const h = Math.floor(n / 60);
  const r = n % 60;
  return r ? `${h} ч ${r} мин` : `${h} ч`;
}

function fmtHM(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (isNaN(d)) return '';
  return d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
}

function fmtDateTimeShort(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (isNaN(d)) return '—';
  return d.toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
}

function subjMap() {
  const m = {};
  (STATE.subjects || []).forEach(s => { m[s.id] = s; });
  return m;
}

function isPersonalTrack(track) {
  return track === 'personal' || track === 'english';
}

function isWatchRelevant(l) {
  if (typeof l.watch_relevant === 'boolean') return l.watch_relevant;
  const wl = STATE.meta?.lecture_watchlist_subjects || [];
  return wl.includes(l.subject_id);
}

function isWindowDeadline(d) {
  if (!d || !d.all_day || !d.start || !d.end) return false;
  const diff = Date.parse(d.end.slice(0, 10) + 'T12:00:00Z') - Date.parse(d.start.slice(0, 10) + 'T12:00:00Z');
  return diff > 86400000;
}

function stripBrackets(s) {
  return String(s || '').replace(/^\[[^\]]+\]\s*/, '').trim();
}

function extractFirstUrl(text) {
  const m = String(text || '').match(/https?:\/\/[^\s)<>"]+/i);
  return m ? m[0].replace(/[.,;]+$/, '') : '';
}

function linkifyHtml(text) {
  const escaped = esc(text);
  return escaped.replace(/(https?:\/\/[^\s<]+)/gi, u => `<a href="${u}" target="_blank" rel="noopener">${u} ↗</a>`);
}

function shortHostLabel(url, fallbackLabel) {
  if (!url) return fallbackLabel || 'Открыть ↗';
  try {
    const h = new URL(url).hostname.replace(/^www\./, '').toLowerCase();
    const customHosts = (STATE && STATE.meta && STATE.meta.host_labels) || {};
    for (const [needle, lbl] of Object.entries(customHosts)) {
      if (needle && h.includes(String(needle).toLowerCase())) return String(lbl);
    }
    if (h.includes('meet.jit.si')) return 'Jitsi ↗';
    if (h.includes('meet.google')) return 'Meet ↗';
    if (h.includes('zoom.us')) return 'Zoom ↗';
    if (h.includes('salutejazz')) return 'SaluteJazz ↗';
    if (h.includes('vk.ru') || h.includes('vk.com')) return 'Чат VK ↗';
    if (h.includes('t.me')) return 'Telegram ↗';
    if (h.includes('forms.gle')) return 'Форма ↗';
    if (h.includes('youtube.com') || h.includes('youtu.be')) return 'YouTube ↗';
    if (h.includes('github.com')) return 'GitHub ↗';
    if (h.includes('gitverse')) return 'GitVerse ↗';
    if (h.includes('drive.google')) return 'Диск ↗';
    if (h.includes('docs.google')) return 'Документ ↗';
    if (h.includes('colab.research')) return 'Colab ↗';
    if (h.includes('mail.google')) return 'Gmail ↗';
    if (h.includes('notion.so') || h.includes('notion.site')) return 'Notion ↗';
    if (h.includes('linear.app')) return 'Linear ↗';
    if (h.includes('atlassian.net')) return 'Jira ↗';
    const base = h.split('.')[0];
    return (base.charAt(0).toUpperCase() + base.slice(1)).slice(0, 10) + ' ↗';
  } catch {
    return 'Открыть ↗';
  }
}

function lectureHref(lec, lk) {
  if (lk.kind === 'external' || (lk.url && /^https?:\/\//i.test(lk.url))) return lk.url;
  if (IS_HTTP) return `/artifact/${encodeURIComponent(lec.id)}/${lk.origIdx}`;
  return encodeURI('file:///' + String(lk.path || '').replace(/\\/g, '/'));
}

/* === LOCALSTORAGE & OFFLINE MUTATION QUEUE === */
function readJSONLS(key, fallback) {
  try { return JSON.parse(localStorage.getItem(key) || '') || fallback; } catch { return fallback; }
}
function writeJSONLS(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); } catch {}
}

function getReadTodaySet(todayIso) {
  const map = readJSONLS(LS_READ_TODAY, {});
  return new Set(Array.isArray(map[todayIso]) ? map[todayIso] : []);
}
function markReadTodayLS(todayIso, auditId, isRead) {
  const map = readJSONLS(LS_READ_TODAY, {});
  const arr = new Set(Array.isArray(map[todayIso]) ? map[todayIso] : []);
  if (isRead) arr.add(auditId); else arr.delete(auditId);
  map[todayIso] = [...arr];
  writeJSONLS(LS_READ_TODAY, map);
}

function applyLocalOverrides() {
  if (IS_HTTP) return;
  const ov = readJSONLS(LS_LOCAL, {});
  if (ov.watched) (STATE.lectures || []).forEach(l => { if (l.id in ov.watched) l.watched = ov.watched[l.id]; });
  if (ov.tasks) (STATE.tasks || []).forEach(t => { if (t.id in ov.tasks) t.done = ov.tasks[t.id]; });
  if (ov.audits) (STATE.audits || []).forEach(a => { if (a.id in ov.audits) a.read = ov.audits[a.id]; });
  if (ov.planItems) (STATE.daily_plan || []).forEach(d => (d.items || []).forEach(it => { if (it.id in ov.planItems) it.done = ov.planItems[it.id]; }));
}

function applyPendingQueueToState() {
  const q = readJSONLS(LS_QUEUE, []);
  if (!Array.isArray(q) || !q.length) return;
  q.forEach(op => {
    const p = op.payload || {};
    if (op.endpoint === '/api/toggle-plan-item') {
      (STATE.daily_plan || []).forEach(d => (d.items || []).forEach(it => { if (it.id === p.id) it.done = !!p.done; }));
    } else if (op.endpoint === '/api/toggle-task') {
      const t = (STATE.tasks || []).find(x => x.id === p.id);
      if (t) t.done = !!p.done;
    } else if (op.endpoint === '/api/toggle-lecture') {
      const l = (STATE.lectures || []).find(x => x.id === p.id);
      if (l) l.watched = !!p.watched;
    } else if (op.endpoint === '/api/toggle-audit') {
      const a = (STATE.audits || []).find(x => x.id === p.id);
      if (a) a.read = !!p.read;
    }
  });
}

async function flushPendingQueue() {
  if (!IS_HTTP) return;
  const q = readJSONLS(LS_QUEUE, []);
  if (!Array.isArray(q) || !q.length) return;
  const remaining = [];
  for (let i = 0; i < q.length; i++) {
    try {
      const r = await fetch(q[i].endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(q[i].payload),
      });
      if (!r.ok) throw new Error('HTTP ' + r.status);
    } catch {
      remaining.push(...q.slice(i));
      break;
    }
  }
  writeJSONLS(LS_QUEUE, remaining);
  syncState = remaining.length ? 'offline' : 'live';
  renderSyncChrome();
}

async function persistMutation(endpoint, payload, localBucket, localKey, localVal) {
  if (!IS_HTTP) {
    const ov = readJSONLS(LS_LOCAL, {});
    ov[localBucket] = ov[localBucket] || {};
    ov[localBucket][localKey] = localVal;
    writeJSONLS(LS_LOCAL, ov);
    return true;
  }
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 4500);
    const r = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: ctrl.signal,
    });
    clearTimeout(timer);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    if (syncState !== 'live') {
      syncState = 'live';
      await flushPendingQueue();
    }
    return true;
  } catch {
    const q = readJSONLS(LS_QUEUE, []);
    q.push({ endpoint, payload, ts: Date.now() });
    writeJSONLS(LS_QUEUE, q);
    syncState = 'offline';
    renderSyncChrome();
    showToast('Сервер недоступен — сохранено локально в очередь');
    return false;
  }
}

/* === TASK URGENCY & HORIZON MATCHING === */
function taskDiffHours(t) {
  const raw = t.deadline || t.due;
  if (!raw) return 99999;
  const iso = raw.length === 10 ? raw + 'T23:59:00' + stateTzOffset() : raw;
  const ms = Date.parse(iso);
  if (isNaN(ms)) return 99999;
  return (ms - Date.now()) / 3600000;
}

function isUrgentTask(t) {
  if (t.done) return false;
  if (t.priority === 'critical') return true;
  return taskDiffHours(t) <= 72;
}

function isCriticalCrimson(t) {
  if (t.done) return false;
  if (t.priority === 'critical') return true;
  return taskDiffHours(t) <= 48;
}

function deadlineMatchesTask(d) {
  const dDate = String(d.start || '').slice(0, 10);
  const dTokens = stripBrackets(d.title).toLowerCase().split(/[^a-zа-яё0-9]+/i).filter(w => w.length >= 4);
  return (STATE.tasks || []).find(t => {
    if (d.subject_id && t.subject_id !== d.subject_id) return false;
    const rawDl = t.deadline || t.due;
    if (rawDl && String(rawDl).slice(0, 10) === dDate) return true;
    const tLow = (t.title + ' ' + (t.notes || '')).toLowerCase();
    return dTokens.some(tok => tLow.includes(tok));
  }) || null;
}

function fmtDeadlineLabel(iso) {
  if (!iso) return 'Без срока';
  const d = new Date(iso.length === 10 ? iso + 'T23:59:00' + stateTzOffset() : iso);
  if (isNaN(d)) return '';
  const todayIso = localDateISO();
  const targetIso = iso.slice(0, 10);
  const ddmm = fmtDDMM(targetIso);
  const diffH = (d.getTime() - Date.now()) / 3600000;
  if (diffH < 0 && targetIso < todayIso) return `Просрочено · ${ddmm}`;
  if (targetIso === todayIso) return `Сегодня · ${ddmm}`;
  if (targetIso === addDaysISO(todayIso, 1)) return `Завтра · ${ddmm}`;
  if (diffH <= 72) return `Через ${Math.max(1, Math.ceil(diffH / 24))} дн. · ${ddmm}`;
  return `До ${ddmm}`;
}

/* === HEADER & SYNC CHROME === */
function renderSyncChrome() {
  const btn = document.getElementById('syncBtn');
  const dot = document.getElementById('syncDot');
  const lbl = document.getElementById('syncLabel');
  const menu = document.getElementById('syncMenu');
  const qLen = readJSONLS(LS_QUEUE, []).length;

  btn.classList.toggle('sync-offline', syncState === 'offline');
  if (syncState === 'live') {
    dot.className = 'signal-dot ok';
    lbl.textContent = `Live · ${fmtHM(STATE.meta?.updated_at)}`;
  } else if (syncState === 'offline') {
    dot.className = 'signal-dot warning';
    lbl.textContent = `Офлайн${qLen ? ` (${qLen})` : ''}`;
  } else {
    dot.className = 'signal-dot hollow';
    lbl.textContent = 'Локально';
  }

  const m = STATE.meta || {};
  if (m.app_title) document.title = m.app_title;
  const syncRows = [];
  if (m.group || m.semester) syncRows.push(['Профиль', [m.group, m.semester].filter(Boolean).join(' · ')]);
  syncRows.push(['Состояние', fmtDateTimeShort(m.updated_at)]);
  Object.keys(m).filter(k => /^last_.+_sync$/.test(k)).forEach(k => {
    const label = k.replace(/^last_/, '').replace(/_sync$/, '');
    syncRows.push([label.charAt(0).toUpperCase() + label.slice(1), fmtDateTimeShort(m[k])]);
  });
  menu.innerHTML = `
    <div class="sync-meta-list">
      ${syncRows.map(([k, v]) => `<div class="sync-meta-row"><span>${esc(k)}</span><span>${esc(v)}</span></div>`).join('')}
      ${qLen ? `<div class="sync-meta-row"><span style="color:var(--color-warn-text)">В очереди</span><span>${qLen} изм.</span></div>` : ''}
    </div>`;

  const portalsEl = document.getElementById('portalsMenu');
  if (portalsEl) {
    const portals = Array.isArray(m.portals) && m.portals.length
      ? m.portals
      : [{ label: 'Google Календарь', url: 'https://calendar.google.com' }];
    portalsEl.innerHTML = portals.map(p =>
      `<a class="popover-link" href="${esc(p.url)}" target="_blank" rel="noopener"><span>${esc(p.label)}</span><span>↗</span></a>`
    ).join('');
  }
}

function renderNavBadges() {
  const todayIso = localDateISO();
  const plans = STATE.daily_plan || [];
  const todayObj = plans.find(p => p.date === todayIso) || plans.find(p => p.date >= todayIso) || plans[0];
  const openToday = todayObj && !todayObj.rest_day ? (todayObj.items || []).filter(x => !x.done).length : 0;
  const unreadAudits = (STATE.audits || []).filter(a => !a.read && a.date <= todayIso);

  const bToday = document.getElementById('badgeTodayCount');
  bToday.textContent = openToday > 0 ? String(openToday) : '';

  const dotToday = document.getElementById('badgeTodayDot');
  if (unreadAudits.length) {
    const sev = unreadAudits.some(a => a.severity === 'critical') ? 'critical'
      : unreadAudits.some(a => a.severity === 'warning') ? 'warning' : 'info';
    dotToday.className = 'signal-dot ' + sev;
    dotToday.hidden = false;
    dotToday.setAttribute('aria-label', `Новых сводок: ${unreadAudits.length}`);
  } else {
    dotToday.hidden = true;
  }

  const urgentTasks = (STATE.tasks || []).filter(isUrgentTask);
  const hasCrimson = urgentTasks.some(isCriticalCrimson);
  const bHor = document.getElementById('badgeHorizonCount');
  bHor.textContent = urgentTasks.length ? String(urgentTasks.length) : '';
  bHor.className = 'nav-count' + (hasCrimson ? ' is-critical' : '');

  const unwatchedML = (STATE.lectures || []).filter(l => isWatchRelevant(l) && !l.watched).length;
  document.getElementById('badgeLecCount').textContent = unwatchedML ? String(unwatchedML) : '';
}

/* === VIEW 1: СЕГОДНЯ === */
function getAuditItems(a) {
  if (Array.isArray(a.items) && a.items.length) {
    return a.items.map(it => ({
      text: String(it.text || '').trim(),
      links: Array.isArray(it.links) ? it.links.filter(l => l && l.url) : [],
    })).filter(it => it.text);
  }
  const raw = String(a.body || '').trim();
  if (!raw) return [];
  return raw.split(/\n+/).map(l => ({
    text: l.replace(/^[•\-–—*]\s*/, '').trim(),
    links: [],
  })).filter(it => it.text);
}

function renderAuditItemsListHtml(items, clampTwo) {
  return items.map((it, i) => {
    const linksHtml = it.links.length
      ? ` <span class="audit-item-links">${it.links.map(lk => `<a class="audit-item-link" href="${esc(lk.url)}" target="_blank" rel="noopener">${esc(lk.label || shortHostLabel(lk.url).replace(/\s*↗$/, ''))} ↗</a>`).join('')}</span>`
      : '';
    return `<li class="${clampTwo && i >= 2 ? 'clamped-extra' : ''}">${esc(it.text)}${linksHtml}</li>`;
  }).join('');
}

function renderUnreadAuditHtml(a) {
  const items = getAuditItems(a);
  const isExpanded = expandedAudits.has(a.id);
  const sevMap = { critical: ['critical', 'Критично'], warning: ['warning', 'Важно'], info: ['info', 'Сводка'] };
  const [sevCls, sevText] = sevMap[a.severity] || sevMap.info;
  const extraCount = Math.max(0, items.length - 2);
  const hasInlineLinks = items.some(it => it.links.length > 0);
  const fallbackLink = !hasInlineLinks && a.action_url
    ? `<a class="inline-link" href="${esc(a.action_url)}" target="_blank" rel="noopener">${esc(shortHostLabel(a.action_url))}</a>`
    : '';
  return `
    <article class="audit-slip sev-${sevCls} ${isExpanded ? 'is-expanded' : ''}" id="audit-${esc(a.id)}" data-audit-id="${esc(a.id)}">
      <div class="audit-meta-line">
        <span class="audit-sev ${sevCls}">${sevText}</span>
        <span>·</span>
        <span class="tnum">${esc(a.slot || '')}</span>
        <span>·</span>
        <time class="tnum">${esc(fmtDateTimeShort(a.created_at))}</time>
      </div>
      <h2 class="audit-slip-title">${esc(a.title)}</h2>
      <ul class="audit-bullets">
        ${renderAuditItemsListHtml(items, true)}
      </ul>
      <div class="audit-actions">
        ${extraCount ? `<button type="button" class="btn-inline" onclick="toggleAuditExpand('${esc(a.id)}')">${isExpanded ? 'Свернуть ▴' : `Ещё ${extraCount} п. ▾`}</button>` : '<span></span>'}
        <div class="audit-actions-right">
          ${fallbackLink}
          <button type="button" class="btn-primary" onclick="toggleAudit('${esc(a.id)}')">✓ Прочитано</button>
        </div>
      </div>
    </article>`;
}

function buildDayTimeline(day, sm) {
  const todayIso = localDateISO();
  const isToday = day.date === todayIso;
  const nowMs = Date.now();
  const entries = [];

  (day.items || []).forEach(it => {
    const isPers = isPersonalTrack(it.track);
    if (!day.rest_day && trackFilter === 'primary' && isPers) return;
    if (!day.rest_day && trackFilter === 'personal' && !isPers) return;
    const tzOff = stateTzOffset();
    entries.push({
      kind: 'plan',
      id: it.id,
      start: it.start || `${day.date}T00:00:00${tzOff}`,
      end: it.end || it.start || `${day.date}T00:00:00${tzOff}`,
      item: it,
      subj: sm[it.subject_id],
    });
  });

  if (!day.rest_day) {
    (STATE.schedule || []).filter(ev => ev.date === day.date).forEach(ev => {
      const isPers = ev.kind === 'personal';
      if (trackFilter === 'primary' && isPers) return;
      if (trackFilter === 'personal' && !isPers) return;
      entries.push({
        kind: 'schedule',
        id: ev.sync_key,
        start: ev.start,
        end: ev.end || ev.start,
        ev,
        subj: sm[ev.subject_id],
      });
    });
  }

  entries.sort((a, b) => a.start.localeCompare(b.start) || a.end.localeCompare(b.end));

  // Dynamic Lunch Rule using STATE.meta.lunch_window
  const tzOff = stateTzOffset();
  const lwRaw = String(STATE.meta?.lunch_window || '14:00-15:00').replace('–', '-');
  const [lwA, lwB] = lwRaw.includes('-') ? lwRaw.split('-', 2).map(x => x.trim()) : ['14:00', '15:00'];
  const lStart = `${day.date}T${lwA}:00${tzOff}`;
  const lEnd = `${day.date}T${lwB}:00${tzOff}`;
  const overlapsLunch = entries.find(e => e.start < lEnd && e.end > lStart);
  const lunchSortKey = overlapsLunch ? `${day.date}T13:30:00${tzOff}` : lStart;
  const lunchLabel = day.rest_day
    ? `${lwA}–${lwB} · Обед`
    : overlapsLunch
      ? `13:30–14:30 · Ранний обед (пара в ${overlapsLunch.start.slice(11, 16)})`
      : `${lwA}–${lwB} · Обед — без задач`;

  entries.push({ kind: 'lunch', id: `lunch-${day.date}`, start: lunchSortKey, end: lunchSortKey, label: lunchLabel });
  entries.sort((a, b) => a.start.localeCompare(b.start) || (a.kind === 'lunch' ? -1 : 1));

  // Live Сейчас / Далее cue (only on todayIso when not rest_day)
  let nowIdx = -1;
  let nextIdx = -1;
  if (isToday && !day.rest_day) {
    entries.forEach((e, idx) => {
      if (e.kind === 'lunch') return;
      if (e.kind === 'plan' && e.item.done) return;
      if (e.kind === 'schedule' && /освобождён/i.test((e.ev.title || '') + ' ' + (e.ev.notes || ''))) return;
      const sMs = Date.parse(e.start);
      const eMs = Date.parse(e.end);
      if (nowIdx === -1 && sMs <= nowMs && nowMs < eMs) nowIdx = idx;
      else if (nextIdx === -1 && sMs > nowMs) nextIdx = idx;
    });
  }

  return { entries, nowIdx, nextIdx };
}

function itemMinutes(x) {
  const explicit = Number(x?.minutes) || Number(x?.duration_min);
  if (explicit > 0) return explicit;
  if (x?.start && x?.end) {
    const diff = Math.round((Date.parse(x.end) - Date.parse(x.start)) / 60000);
    if (Number.isFinite(diff) && diff > 0) return diff;
  }
  return 0;
}

async function openLocalBtn(btnEl) {
  const rawPath = btnEl?.getAttribute('data-local-path') || '';
  if (!rawPath) return;
  if (IS_HTTP) {
    try {
      const r = await fetch('/api/open-local', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: rawPath }),
      });
      if (r.ok) {
        showToast('Открыто в файловом менеджере');
        return;
      }
    } catch {}
  }
  try {
    await navigator.clipboard.writeText(rawPath);
    showToast(`Путь скопирован: ${rawPath}`);
  } catch {
    showToast(rawPath);
  }
}

function renderToday(autoScrollStrip = false) {
  const mount = document.getElementById('view-today');
  const plans = STATE.daily_plan || [];
  const sm = subjMap();
  const todayIso = localDateISO();
  const yesterdayIso = addDaysISO(todayIso, -1);

  if (!plans.length) {
    mount.innerHTML = '<div class="empty-note">Ежедневный план ещё не сформирован.</div>';
    return;
  }

  if (!selectedPlanDate || !plans.some(p => p.date === selectedPlanDate)) {
    const def = plans.find(p => p.date === todayIso) || plans.find(p => p.date >= todayIso) || plans[0];
    selectedPlanDate = def.date;
  }

  const day = plans.find(p => p.date === selectedPlanDate) || plans[0];
  if (day.rest_day && trackFilter !== 'all') trackFilter = 'all';

  // 14-day switcher
  const dayPillsHtml = plans.map(p => {
    const dObj = new Date(p.date + 'T12:00:00' + stateTzOffset());
    const wk = dObj.toLocaleDateString('ru-RU', { weekday: 'short' });
    const wkCap = wk.charAt(0).toUpperCase() + wk.slice(1).replace(/\.$/, '');
    const dd = p.date.slice(8, 10);
    const items = p.items || [];
    const allDone = !p.rest_day && items.length > 0 && items.every(x => x.done);
    const isSel = p.date === selectedPlanDate;
    const isTod = p.date === todayIso;
    const suffix = p.rest_day ? ' · Отдых' : allDone ? ' <span class="day-check" aria-label="закрыто">✓</span>' : '';
    return `<button type="button" class="day-pill ${isTod ? 'is-today' : ''}" data-date="${esc(p.date)}" aria-pressed="${isSel ? 'true' : 'false'}" onclick="selectPlanDay('${esc(p.date)}')">${esc(wkCap)} ${esc(dd)}${suffix}</button>`;
  }).join('');

  const items = day.items || [];
  const doneCount = items.filter(x => x.done).length;
  const openCount = items.length - doneCount;
  const pct = items.length ? Math.round((doneCount / items.length) * 100) : 0;
  const remMins = items.filter(x => !x.done).reduce((a, x) => a + itemMinutes(x), 0);
  const isMT = /\bдень мт\b/i.test(day.theme || '') && !/без мт/i.test(day.theme || '');

  // Zone A: Unread audits
  const unreadAudits = (STATE.audits || [])
    .filter(a => !a.read && (day.date === todayIso ? a.date <= todayIso : a.date === day.date))
    .sort((a, b) => (b.created_at || '').localeCompare(a.created_at || ''));

  // Zone B: Carry-over on todayIso
  const carryover = [];
  if (day.date === todayIso) {
    plans.filter(p => p.date < todayIso).forEach(p => {
      (p.items || [])
        .filter(x => !x.done && !x.skipped && !x.rolled_over && x.slot_kind !== 'piano' && x.slot_kind !== 'practice' && x.slot_kind !== 'habit' && x.slot_kind !== 'rest')
        .forEach(x => carryover.push({ ...x, _fromDate: p.date }));
    });
  }
  let carryHtml = '';
  if (carryover.length) {
    const rows = carryover.map(it => `
      <div class="carryover-row" id="plan-row-${esc(it.id)}">
        <button type="button" class="check-btn" role="checkbox" aria-checked="false" aria-label="Отметить выполненным: ${esc(it.title)}" onclick="togglePlanItem('${esc(it.id)}', this)">
          <span class="check-box">${CHECK_SVG}</span>
        </button>
        <span class="carryover-date">[${esc(fmtDDMM(it._fromDate))}]</span>
        <span class="row-title" style="flex:1;min-width:0">${esc(it.title)}</span>
        ${it.url ? `<a class="inline-link" href="${esc(it.url)}" target="_blank" rel="noopener">↗</a>` : ''}
      </div>`).join('');
    carryHtml = day.rest_day
      ? `<div class="carryover-band"><details class="rest-carryover-details"><summary>Отложено на понедельник (${carryover.length}) ▾</summary>${rows}</details></div>`
      : `<div class="carryover-band"><div class="carryover-head">Незакрытые шаги прошлых дней (${carryover.length})</div>${rows}</div>`;
  }

  // Zone C: Chronological Swiss Timetable Spine
  const { entries, nowIdx, nextIdx } = buildDayTimeline(day, sm);
  const timelineHtml = entries.map((e, idx) => {
    if (e.kind === 'lunch') {
      return `<div class="lunch-rule"><span class="lunch-label">${esc(e.label)}</span><span class="lunch-dash" aria-hidden="true"></span></div>`;
    }
    const isNow = idx === nowIdx;
    const isNext = idx === nextIdx && nowIdx === -1;
    const cueHtml = isNow ? '<span class="cue-label now">Сейчас</span>' : isNext ? '<span class="cue-label next">Далее</span>' : '';

    if (e.kind === 'plan') {
      const it = e.item;
      const stHM = it.start ? it.start.slice(11, 16) : '';
      const enHM = it.end ? it.end.slice(11, 16) : '';
      const mins = itemMinutes(it);
      const dur = mins ? `${mins}м` : '';
      const notesOpen = expandedNotes.has(it.id);
      const isRestSlot = it.slot_kind === 'rest';
      const subjName = isRestSlot ? 'Отдых' : (e.subj?.short_title || it.subject_id || '');
      const extraLinksHtml = (Array.isArray(it.links) ? it.links : []).map(lk => {
        if (!lk) return '';
        if (lk.path) {
          return `<button type="button" class="chip-link" data-local-path="${esc(lk.path)}" onclick="openLocalBtn(this)">📁 ${esc(lk.label || 'Папка')}</button>`;
        }
        if (lk.url) {
          return `<a class="inline-link" href="${esc(lk.url)}" target="_blank" rel="noopener">${esc(lk.label || shortHostLabel(lk.url).replace(/\s*↗$/, ''))} ↗</a>`;
        }
        return '';
      }).join('');
      const mainUrlLabel = it.url_label || (it.url ? shortHostLabel(it.url).replace(/\s*↗$/, '') : 'Открыть');
      return `
        <div class="timetable-row hover-subtle ${(!isRestSlot && it.done) ? 'is-done' : ''} ${isNow ? 'is-now' : isNext ? 'is-next' : ''}" id="plan-row-${esc(it.id)}">
          <div class="time-gutter">
            <span class="time-range-desktop">${esc(stHM)}${enHM ? `–${esc(enHM)}` : ''}</span>
            <span class="time-sub time-range-desktop">${esc(dur)}</span>
            <span class="time-end-mobile" style="color:var(--color-text-secondary)">${esc(stHM)}</span>
            <span class="time-end-mobile">${esc(enHM)}</span>
          </div>
          ${isRestSlot
            ? `<div class="pin-slot" aria-hidden="true"><span class="signal-dot warning" style="opacity:.65"></span></div>`
            : `<button type="button" class="check-btn" role="checkbox" aria-checked="${it.done ? 'true' : 'false'}" aria-label="Отметить шаг выполненным: ${esc(it.title)}" onclick="togglePlanItem('${esc(it.id)}', this)"><span class="check-box">${CHECK_SVG}</span></button>`}
          <div class="row-content">
            <div class="row-main">
              <div class="row-title-block">
                ${cueHtml}<span class="row-title">${esc(it.title)}</span>
              </div>
              <div class="row-trailing">
                <span>${esc(subjName)}</span>
                ${it.local_path ? `<button type="button" class="chip-link" data-local-path="${esc(it.local_path)}" onclick="openLocalBtn(this)">📁 ${esc(it.local_label || 'Папка')}</button>` : ''}
                ${it.draft ? `<a class="chip-link" href="${esc(draftHref(it.draft))}" target="_blank" rel="noopener">${esc(it.draft_label || 'Черновик')} ↗</a>` : ''}
                ${it.url ? `<a class="inline-link" href="${esc(it.url)}" target="_blank" rel="noopener">${esc(mainUrlLabel)} ↗</a>` : ''}
                ${extraLinksHtml}
              </div>
            </div>
            ${it.notes ? `
              <div>
                <button type="button" class="row-notes-toggle" aria-expanded="${notesOpen ? 'true' : 'false'}" onclick="toggleInlineNotes('${esc(it.id)}')">${notesOpen ? 'Скрыть детали ▴' : 'Детали ▾'}</button>
                <div class="row-notes-body" ${notesOpen ? '' : 'hidden'}>${linkifyHtml(it.notes)}</div>
              </div>` : ''}
          </div>
        </div>`;
    } else {
      const ev = e.ev;
      const stHM = ev.start ? ev.start.slice(11, 16) : '';
      const enHM = ev.end ? ev.end.slice(11, 16) : '';
      const isExempt = /освобождён/i.test((ev.title || '') + ' ' + (ev.notes || ''));
      const locIsUrl = /^https?:\/\//i.test(ev.location || '');
      const fallbackUrl = !locIsUrl && /^https?:\/\//i.test(e.subj?.room_or_link || '') ? e.subj.room_or_link : '';
      const notesOpen = expandedNotes.has(ev.sync_key);
      const trailingParts = [];
      if (isExempt) trailingParts.push('Опционально · освобождён');
      else if (ev.auto_record) trailingParts.push('Автозапись');
      else if (!locIsUrl && ev.location) trailingParts.push(ev.location);
      return `
        <div class="timetable-row hover-subtle ${isExempt ? 'is-exempt' : ''} ${isNow ? 'is-now' : isNext ? 'is-next' : ''}" id="sched-row-${esc(ev.sync_key)}">
          <div class="time-gutter">
            <span class="time-range-desktop">${esc(stHM)}–${esc(enHM)}</span>
            <span class="time-sub time-range-desktop">${ev.kind === 'online' ? 'онлайн' : ev.kind === 'personal' ? 'личное' : 'очно'}</span>
            <span class="time-end-mobile" style="color:var(--color-text-secondary)">${esc(stHM)}</span>
            <span class="time-end-mobile">${esc(enHM)}</span>
          </div>
          <div class="pin-slot" aria-label="Фиксированное занятие">${PIN_SVG}</div>
          <div class="row-content">
            <div class="row-main">
              <div class="row-title-block">
                ${cueHtml}<span class="row-title">${esc(ev.title)}</span>
              </div>
              <div class="row-trailing">
                ${trailingParts.length ? `<span>${esc(trailingParts.join(' · '))}</span>` : ''}
                ${locIsUrl ? `<a class="inline-link" href="${esc(ev.location)}" target="_blank" rel="noopener">Войти ↗</a>` : ''}
                ${fallbackUrl ? `<a class="inline-link" href="${esc(fallbackUrl)}" target="_blank" rel="noopener">Чат / Комната ↗</a>` : ''}
              </div>
            </div>
            ${ev.notes ? `
              <div>
                <button type="button" class="row-notes-toggle" aria-expanded="${notesOpen ? 'true' : 'false'}" onclick="toggleInlineNotes('${esc(ev.sync_key)}')">${notesOpen ? 'Скрыть заметку ▴' : 'Заметка ▾'}</button>
                <div class="row-notes-body" ${notesOpen ? '' : 'hidden'}>${linkifyHtml(ev.notes)}</div>
              </div>` : ''}
          </div>
        </div>`;
    }
  }).join('');

  // Zone D: Read audits below tasks (day.date + on todayIso also yesterdayIso & read-today IDs)
  const readTodayIds = day.date === todayIso ? getReadTodaySet(todayIso) : new Set();
  const readAudits = (STATE.audits || [])
    .filter(a => a.read && (
      a.date === day.date ||
      (day.date === todayIso && (a.date === yesterdayIso || readTodayIds.has(a.id)))
    ))
    .sort((a, b) => (b.created_at || '').localeCompare(a.created_at || ''));

  const readAuditsHtml = readAudits.length ? `
    <section class="read-audits" aria-label="Прочитанные сводки">
      <div class="read-audits-label">Архив сводок дня (${readAudits.length})</div>
      ${readAudits.map(a => {
        const items = getAuditItems(a);
        const hasInlineLinks = items.some(it => it.links.length > 0);
        const fallbackLink = !hasInlineLinks && a.action_url
          ? `<a class="inline-link" href="${esc(a.action_url)}" target="_blank" rel="noopener">${esc(shortHostLabel(a.action_url))}</a>`
          : '';
        const tsTag = `[${fmtDDMM(a.date)} · ${fmtHM(a.created_at) || a.slot || ''}]`;
        return `
          <details class="read-audit-row" id="audit-${esc(a.id)}">
            <summary>
              <span class="read-audit-check" aria-hidden="true">✓</span>
              <span class="read-audit-ts">${esc(tsTag)}</span>
              <span class="read-audit-title">${esc(a.title)}</span>
              <span class="read-audit-chev" aria-hidden="true">▾</span>
            </summary>
            <div class="read-audit-body">
              <ul class="audit-bullets">${renderAuditItemsListHtml(items, false)}</ul>
              <div class="read-audit-foot">
                ${fallbackLink}
                <button type="button" class="btn-inline" onclick="toggleAudit('${esc(a.id)}')">Вернуть наверх</button>
              </div>
            </div>
          </details>`;
      }).join('')}
    </section>` : '';

  const subMetaParts = [];
  if (isMT) subMetaParts.push('День МТ');
  if (!day.rest_day) {
    subMetaParts.push(
      openCount === 0
        ? (items.length ? 'День закрыт ✓' : 'Нет задач')
        : (remMins ? `Осталось ~${fmtMins(remMins)}` : `Осталось шагов: ${openCount}`)
    );
  }

  mount.innerHTML = `
    <div class="day-strip-bar">
      <div class="day-strip" id="dayStrip" role="group" aria-label="Выбор дня">${dayPillsHtml}</div>
      ${day.date !== todayIso ? `<button type="button" class="btn-ghost" onclick="selectPlanDay('${esc(todayIso)}', true)">→ Сегодня</button>` : ''}
    </div>

    <div class="today-subhead">
      <div class="today-subhead-row">
        <div class="today-title-wrap">
          <h1>${esc(day.label)}</h1>
          ${subMetaParts.length ? `<span class="today-meta-inline tnum">· ${esc(subMetaParts.join(' · '))}</span>` : ''}
        </div>
        ${!day.rest_day ? `
          <div class="segmented" role="group" aria-label="Фильтр трека">
            <button type="button" class="seg-btn" aria-pressed="${trackFilter === 'all' ? 'true' : 'false'}" onclick="setTrackFilter('all')">Все</button>
            <button type="button" class="seg-btn" aria-pressed="${trackFilter === 'primary' ? 'true' : 'false'}" onclick="setTrackFilter('primary')">${esc(STATE.meta?.primary_track_label || 'Дела')}</button>
            <button type="button" class="seg-btn" aria-pressed="${trackFilter === 'personal' ? 'true' : 'false'}" onclick="setTrackFilter('personal')">Личное</button>
          </div>` : ''}
      </div>
      ${!day.rest_day && items.length ? `<div class="progress-hairline" aria-hidden="true"><div class="progress-hairline-fill" style="width:${pct}%"></div></div>` : ''}
    </div>

    ${unreadAudits.length ? `<div class="unread-audits" id="unreadAuditsZone">${unreadAudits.map(renderUnreadAuditHtml).join('')}</div>` : ''}
    ${carryHtml}
    ${day.rest_day ? '<div class="rest-note">Воскресенье · день восстановления — без учебных и рабочих задач</div>' : ''}
    <div id="timetableSpine">${timelineHtml}</div>
    ${readAuditsHtml}
  `;

  if (autoScrollStrip) {
    const activePill = mount.querySelector('.day-pill[aria-pressed="true"]');
    if (activePill) activePill.scrollIntoView({ inline: 'center', block: 'nearest' });
  }
}

/* === VIEW 2: ГОРИЗОНТ === */
function renderHorizon() {
  const mount = document.getElementById('view-horizon');
  const sm = subjMap();
  const todayIso = localDateISO();

  // Top strip: multi-day semester windows (end - start > 1d)
  const windows = (STATE.calendar_deadlines || [])
    .filter(d => isWindowDeadline(d) && String(d.end || '').slice(0, 10) > todayIso)
    .sort((a, b) => a.start.localeCompare(b.start));

  const windowsHtml = windows.length ? `
    <section class="windows-strip" aria-label="Семестровые окна">
      <div class="section-heading"><h2>Семестровые окна <span class="section-count">${windows.length}</span></h2></div>
      ${windows.map(w => {
        const stDD = fmtDDMM(w.start);
        const enDD = fmtDDMM(addDaysISO(w.end.slice(0, 10), -1));
        const subjName = sm[w.subject_id]?.short_title || '';
        const notesOpen = expandedNotes.has(w.sync_key);
        return `
          <div class="window-row" id="dl-${esc(w.sync_key)}">
            <div class="window-span tnum">${esc(stDD)}<span class="span-end-mobile">–${esc(enDD)}</span></div>
            <div style="min-width:0">
              <div class="row-title">${esc(stripBrackets(w.title))}${subjName ? ` <span class="task-meta-inline">· ${esc(subjName)}</span>` : ''}</div>
              ${w.description ? `
                <button type="button" class="row-notes-toggle" aria-expanded="${notesOpen ? 'true' : 'false'}" onclick="toggleInlineNotes('${esc(w.sync_key)}')">${notesOpen ? 'Скрыть описание ▴' : 'Описание ▾'}</button>
                <div class="row-notes-body" ${notesOpen ? '' : 'hidden'}>${linkifyHtml(w.description)}</div>` : ''}
            </div>
          </div>`;
      }).join('')}
    </section>` : '';

  let modeHtml = '';
  if (horizonMode === 'tasks') {
    // Combine tasks + unmatched 1-day point calendar_deadlines
    const openEntries = [];
    (STATE.tasks || []).filter(t => !t.done).forEach(t => {
      openEntries.push({
        isMilestone: false,
        id: t.id,
        title: t.title,
        subject_id: t.subject_id,
        deadline: t.deadline || t.due || '',
        priority: t.priority,
        can_curator_draft: t.can_curator_draft,
        draft: t.draft || '',
        draft_label: t.draft_label || '',
        local_path: t.local_path || '',
        local_label: t.local_label || '',
        notes: t.notes || '',
        url: t.url || '',
        diffH: taskDiffHours(t),
        crimson: isCriticalCrimson(t),
        urgent: isUrgentTask(t),
      });
    });

    (STATE.calendar_deadlines || []).filter(d => !isWindowDeadline(d)).forEach(d => {
      const endIso = String(d.end || d.start || '').slice(0, 10);
      if (endIso < todayIso) return;
      if (deadlineMatchesTask(d)) return;
      const dlIso = d.all_day ? (d.start.slice(0, 10) + 'T23:59:00' + stateTzOffset()) : d.start;
      const diffH = (Date.parse(dlIso) - Date.now()) / 3600000;
      openEntries.push({
        isMilestone: true,
        id: d.sync_key,
        title: stripBrackets(d.title),
        subject_id: d.subject_id,
        deadline: dlIso,
        priority: diffH <= 48 ? 'critical' : 'medium',
        notes: d.description || '',
        url: extractFirstUrl(d.description),
        diffH,
        crimson: diffH <= 48,
        urgent: diffH <= 72,
      });
    });

    openEntries.sort((a, b) => a.diffH - b.diffH);

    const bUrgent = openEntries.filter(x => x.urgent);
    const bWeek = openEntries.filter(x => !x.urgent && x.diffH <= 168);
    const bLater = openEntries.filter(x => !x.urgent && x.diffH > 168);

    const renderTaskRow = x => {
      const subjName = sm[x.subject_id]?.short_title || x.subject_id || '';
      const isDelegated = /\[Делегировано куратору\]/i.test(x.title);
      const cleanTitle = x.title.replace(/^\[Делегировано куратору\]\s*/i, '');
      const metaBits = [subjName];
      if (isDelegated) metaBits.push('делегировано куратору');
      else if (x.can_curator_draft) metaBits.push('черновик куратора');
      const notesOpen = expandedNotes.has(x.id);
      const dlLabel = fmtDeadlineLabel(x.deadline);
      return `
        <div class="task-row hover-subtle" id="task-row-${esc(x.id)}">
          ${x.isMilestone
            ? `<div class="milestone-slot"><span class="milestone-tag">Рубеж</span></div>`
            : `<button type="button" class="check-btn" role="checkbox" aria-checked="false" aria-label="Отметить задачу выполненной: ${esc(cleanTitle)}" onclick="toggleTask('${esc(x.id)}', this)"><span class="check-box">${CHECK_SVG}</span></button>`}
          <div class="task-body">
            <div>
              <span class="row-title">${esc(cleanTitle)}</span>
              <span class="task-meta-inline"> · ${esc(metaBits.filter(Boolean).join(' · '))}</span>
            </div>
            ${x.notes ? `
              <div>
                <button type="button" class="row-notes-toggle" aria-expanded="${notesOpen ? 'true' : 'false'}" onclick="toggleInlineNotes('${esc(x.id)}')">${notesOpen ? 'Скрыть детали ▴' : 'Детали ▾'}</button>
                <div class="row-notes-body" ${notesOpen ? '' : 'hidden'}>${linkifyHtml(x.notes)}</div>
              </div>` : ''}
          </div>
          <div class="task-right ${x.crimson ? 'is-critical' : ''}">
            ${x.local_path ? `<button type="button" class="chip-link" data-local-path="${esc(x.local_path)}" onclick="openLocalBtn(this)">📁 ${esc(x.local_label || 'Папка')}</button>` : ''}
            ${x.draft ? `<a class="chip-link" href="${esc(draftHref(x.draft))}" target="_blank" rel="noopener">${esc(x.draft_label || 'Черновик')} ↗</a>` : ''}
            ${x.crimson ? '<span class="signal-dot critical" aria-hidden="true"></span>' : ''}
            <span class="deadline-label">${esc(dlLabel)}</span>
            <span class="link-slot">${x.url ? `<a class="inline-link" href="${esc(x.url)}" target="_blank" rel="noopener" aria-label="Открыть ссылку">↗</a>` : ''}</span>
          </div>
        </div>`;
    };

    const renderBucket = (title, list) => list.length ? `
      <section class="task-bucket">
        <div class="section-heading"><h2>${esc(title)} <span class="section-count">${list.length}</span></h2></div>
        ${list.map(renderTaskRow).join('')}
      </section>` : '';

    const closedTasks = (STATE.tasks || []).filter(t => t.done);
    const closedHtml = closedTasks.length ? `
      <details class="collapsed-bucket" id="closedTasksDetails">
        <summary>Закрытые (${closedTasks.length}) ▾</summary>
        ${closedTasks.map(t => `
          <div class="task-row is-done" id="task-row-${esc(t.id)}">
            <button type="button" class="check-btn" role="checkbox" aria-checked="true" aria-label="Вернуть задачу в работу: ${esc(t.title)}" onclick="toggleTask('${esc(t.id)}', this)"><span class="check-box">${CHECK_SVG}</span></button>
            <div class="task-body">
              <div><span class="row-title">${esc(t.title)}</span> <span class="task-meta-inline">· ${esc(sm[t.subject_id]?.short_title || '')}</span></div>
              ${t.notes ? `<div class="task-meta-inline">${esc(t.notes)}</div>` : ''}
            </div>
            <div class="task-right">${esc(fmtDDMM(t.deadline || t.due))}</div>
          </div>`).join('')}
      </details>` : '';

    modeHtml = renderBucket('Горит · ≤ 3 дн.', bUrgent) + renderBucket('На неделе · 4–7 дн.', bWeek) + renderBucket('Дальше', bLater) + closedHtml;
    if (!openEntries.length && !closedTasks.length) modeHtml = '<div class="empty-note">Открытых задач нет.</div>';
  } else {
    // Mode 2: Пары и рубежи (multi-week schedule + non-window calendar_deadlines >= todayIso)
    const combined = [];
    (STATE.schedule || []).filter(ev => ev.date >= todayIso).forEach(ev => {
      combined.push({ kind: 'schedule', date: ev.date, start: ev.start, end: ev.end, ev, subj: sm[ev.subject_id] });
    });
    (STATE.calendar_deadlines || []).filter(d => !isWindowDeadline(d) && String(d.start || '').slice(0, 10) >= todayIso).forEach(d => {
      combined.push({
        kind: 'deadline',
        date: d.start.slice(0, 10),
        start: d.all_day ? d.start.slice(0, 10) + 'T00:00:00' + stateTzOffset() : d.start,
        end: d.end || d.start,
        d,
        matchedTask: deadlineMatchesTask(d),
        subj: sm[d.subject_id],
      });
    });
    combined.sort((a, b) => a.start.localeCompare(b.start));

    const byDate = {};
    combined.forEach(x => { (byDate[x.date] ||= []).push(x); });
    const dates = Object.keys(byDate).sort();

    modeHtml = dates.length ? dates.map(dt => {
      const dObj = new Date(dt + 'T12:00:00' + stateTzOffset());
      const head = dObj.toLocaleDateString('ru-RU', { weekday: 'long', day: 'numeric', month: 'long' });
      const headCap = head.charAt(0).toUpperCase() + head.slice(1);
      return `
        <div class="agenda-date-head">${esc(headCap)}</div>
        ${byDate[dt].map(x => {
          if (x.kind === 'schedule') {
            const ev = x.ev;
            const stHM = ev.start.slice(11, 16);
            const enHM = ev.end ? ev.end.slice(11, 16) : '';
            const locIsUrl = /^https?:\/\//i.test(ev.location || '');
            const fbUrl = !locIsUrl && /^https?:\/\//i.test(x.subj?.room_or_link || '') ? x.subj.room_or_link : '';
            const kindLbl = ev.kind === 'online' ? 'онлайн' : ev.kind === 'personal' ? 'личное' : 'очно';
            const notesOpen = expandedNotes.has('ag-' + ev.sync_key);
            return `
              <div class="timetable-row hover-subtle" id="ag-sched-${esc(ev.sync_key)}">
                <div class="time-gutter">
                  <span class="time-range-desktop">${esc(stHM)}–${esc(enHM)}</span>
                  <span class="time-sub time-range-desktop">${kindLbl}</span>
                  <span class="time-end-mobile" style="color:var(--color-text-secondary)">${esc(stHM)}</span>
                  <span class="time-end-mobile">${esc(enHM)}</span>
                </div>
                <div class="pin-slot">${PIN_SVG}</div>
                <div class="row-content">
                  <div class="row-main">
                    <div class="row-title-block"><span class="row-title">${esc(ev.title)}</span></div>
                    <div class="row-trailing">
                      ${ev.auto_record ? '<span>Автозапись</span>' : (!locIsUrl && ev.location ? `<span>${esc(ev.location)}</span>` : '')}
                      ${locIsUrl ? `<a class="inline-link" href="${esc(ev.location)}" target="_blank" rel="noopener">Войти ↗</a>` : ''}
                      ${fbUrl ? `<a class="inline-link" href="${esc(fbUrl)}" target="_blank" rel="noopener">Чат / Комната ↗</a>` : ''}
                    </div>
                  </div>
                  ${ev.notes ? `
                    <div>
                      <button type="button" class="row-notes-toggle" aria-expanded="${notesOpen ? 'true' : 'false'}" onclick="toggleInlineNotes('ag-${esc(ev.sync_key)}')">${notesOpen ? 'Скрыть заметку ▴' : 'Заметка ▾'}</button>
                      <div class="row-notes-body" ${notesOpen ? '' : 'hidden'}>${linkifyHtml(ev.notes)}</div>
                    </div>` : ''}
                </div>
              </div>`;
          } else {
            const d = x.d;
            const tm = d.all_day ? 'Весь день' : d.start.slice(11, 16);
            const url = extractFirstUrl(d.description);
            return `
              <div class="timetable-row hover-subtle" id="ag-dl-${esc(d.sync_key)}">
                <div class="time-gutter">
                  <span class="time-range-desktop">${esc(tm)}</span>
                  <span class="time-sub time-range-desktop">рубеж</span>
                  <span class="time-end-mobile" style="color:var(--color-text-secondary)">${esc(d.all_day ? 'День' : tm)}</span>
                </div>
                <div class="milestone-slot"><span class="milestone-tag">Рубеж</span></div>
                <div class="row-content">
                  <div class="row-main">
                    <div class="row-title-block"><span class="row-title">${esc(stripBrackets(d.title))}</span></div>
                    <div class="row-trailing">
                      ${x.matchedTask
                        ? `<button type="button" class="btn-inline" onclick="jumpToTask('${esc(x.matchedTask.id)}')">→ Задача</button>`
                        : (url ? `<a class="inline-link" href="${esc(url)}" target="_blank" rel="noopener">Открыть ↗</a>` : '')}
                    </div>
                  </div>
                </div>
              </div>`;
          }
        }).join('')}`;
    }).join('') : '<div class="empty-note">Ближайших пар и рубежей нет.</div>';
  }

  mount.innerHTML = `
    ${windowsHtml}
    <div class="horizon-switch-wrap">
      <div class="segmented" role="group" aria-label="Режим Горизонта">
        <button type="button" class="seg-btn" aria-pressed="${horizonMode === 'tasks' ? 'true' : 'false'}" onclick="setHorizonMode('tasks')">Задачи</button>
        <button type="button" class="seg-btn" aria-pressed="${horizonMode === 'agenda' ? 'true' : 'false'}" onclick="setHorizonMode('agenda')">Пары и рубежи</button>
      </div>
    </div>
    ${modeHtml}
  `;
}

/* === VIEW 3: ПРЕДМЕТЫ === */
function renderSubjects() {
  const mount = document.getElementById('view-subjects');
  const all = STATE.subjects || [];
  const alertCount = all.filter(s => s.status_tone === 'critical' || s.status_tone === 'warn').length;

  const filters = [
    ['all', 'Все'],
    ['alert', `Внимание (${alertCount})`],
    ['core', 'Профильные'],
    ['personal', 'Личное'],
    ['secondary', 'Инженерные'],
    ['burnable', 'Проходные'],
  ];

  const toneOrder = { critical: 0, warn: 1, info: 2, ok: 3 };
  const prioGroups = [
    ['core', 'Профильные'],
    ['personal', 'Личное и развитие'],
    ['secondary', 'Инженерные'],
    ['burnable', 'Проходные / минимум'],
  ];

  const assignStateMap = {
    graded: ['graded', 'Оценено'],
    submitted: ['submitted', 'Сдано'],
    exempt: ['exempt', 'Освобождён'],
    in_progress: ['in_progress', 'В работе'],
    draft_ready: ['draft_ready', 'Черновик'],
    todo: ['todo', 'Сделать'],
  };

  const renderSubjectRow = s => {
    const isExp = expandedSubjects.has(s.id);
    const tone = s.status_tone || 'info';
    const dotCls = tone === 'critical' ? 'critical' : tone === 'warn' ? 'warning' : tone === 'ok' ? 'muted' : 'hollow';
    const primaryUrl = /^https?:\/\//i.test(s.room_or_link || '') ? s.room_or_link : (s.links?.[0]?.url || '');
    const quickLabel = primaryUrl ? shortHostLabel(primaryUrl) : '';

    const assignsHtml = (s.assignments || []).length ? `
      <div class="assign-ledger">
        ${(s.assignments || []).map(a => {
          const [stCls, stDef] = assignStateMap[a.status] || ['', a.status || ''];
          const stText = a.grade || stDef;
          return `
            <div class="assign-row">
              <div class="assign-title">${esc(a.title)}</div>
              <div class="assign-notes">${esc(a.notes || '')}</div>
              <div class="assign-date">${esc(a.deadline ? fmtDDMM(a.deadline) : '')}</div>
              <div class="assign-state ${stCls}">${esc(stText)}</div>
            </div>`;
        }).join('')}
      </div>` : '';

    const nextUnk = [...(s.upcoming || []), ...(s.unknowns || [])];
    return `
      <div id="subj-${esc(s.id)}">
        <div class="subj-row-bar">
          <button type="button" class="subj-trigger hover-subtle" aria-expanded="${isExp ? 'true' : 'false'}" aria-controls="subj-panel-${esc(s.id)}" onclick="toggleSubject('${esc(s.id)}')">
            <span class="subj-dot-slot"><span class="signal-dot ${dotCls}" aria-hidden="true"></span></span>
            <span class="subj-line">
              ${tone === 'critical' ? '<span class="subj-crit-prefix">Критично:</span>' : ''}
              <span class="subj-name">${esc(s.short_title)}</span>
              <span class="subj-status">· ${esc(s.status_badge)}</span>
            </span>
            ${CHEV_SVG}
          </button>
          ${primaryUrl ? `<a class="subj-quick-link chip-link" href="${esc(primaryUrl)}" target="_blank" rel="noopener">${esc(quickLabel)}</a>` : ''}
        </div>
        <div class="subj-dossier" id="subj-panel-${esc(s.id)}" ${isExp ? '' : 'hidden'}>
          <div class="dossier-meta">${esc([s.title, s.teacher, s.format, s.contacts].filter(Boolean).join(' · '))}</div>
          ${(s.now || []).length ? `<ul class="dossier-now">${s.now.map(x => `<li>${linkifyHtml(x)}</li>`).join('')}</ul>` : ''}
          ${(s.links || []).length ? `<div class="dossier-links">${s.links.map(l => `<a class="chip-link" href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.label)} ↗</a>`).join('')}</div>` : ''}
          ${assignsHtml}
          <div class="dossier-sub">
            ${(s.grading_rules || []).length ? `<details class="subj-det-rules"><summary>Формула оценки и БРС (${s.grading_rules.length}) ▾</summary><ul>${s.grading_rules.map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}
            ${nextUnk.length ? `<details class="subj-det-unk"><summary>Дальше и неизвестные (${nextUnk.length}) ▾</summary><ul>${nextUnk.map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}
            ${(s.done || []).length ? `<details class="subj-det-done"><summary>Закрыто (${s.done.length}) ▾</summary><ul>${s.done.map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}
          </div>
        </div>
      </div>`;
  };

  let bodyHtml = '';
  if (subjFilter === 'all') {
    bodyHtml = prioGroups.map(([pKey, pLabel]) => {
      const grp = all.filter(s => s.priority === pKey).sort((a, b) => (toneOrder[a.status_tone] ?? 9) - (toneOrder[b.status_tone] ?? 9));
      if (!grp.length) return '';
      return `<section class="subj-group"><div class="subj-group-title">${esc(pLabel)}</div>${grp.map(renderSubjectRow).join('')}</section>`;
    }).join('');
  } else {
    const filtered = (subjFilter === 'alert'
      ? all.filter(s => s.status_tone === 'critical' || s.status_tone === 'warn')
      : all.filter(s => s.priority === subjFilter)
    ).sort((a, b) => (toneOrder[a.status_tone] ?? 9) - (toneOrder[b.status_tone] ?? 9));
    bodyHtml = filtered.length ? filtered.map(renderSubjectRow).join('') : '<div class="empty-note">По этому фильтру предметов нет.</div>';
  }

  mount.innerHTML = `
    <div class="filter-strip" role="group" aria-label="Фильтр предметов">
      ${filters.map(([k, lbl]) => `<button type="button" class="filter-btn" aria-pressed="${subjFilter === k ? 'true' : 'false'}" onclick="setSubjFilter('${k}')">${esc(lbl)}</button>`).join('')}
    </div>
    ${bodyHtml}
  `;
}

/* === VIEW 4: ЛЕКЦИИ === */
function renderLectures() {
  const mount = document.getElementById('view-lectures');
  const sm = subjMap();
  const all = STATE.lectures || [];
  const relevant = all.filter(isWatchRelevant).sort((a, b) => (b.date || '').localeCompare(a.date || ''));
  const unwatched = relevant.filter(l => !l.watched);
  const watched = relevant.filter(l => l.watched);
  const archive = all.filter(l => !isWatchRelevant(l)).sort((a, b) => (b.date || '').localeCompare(a.date || ''));

  const wlArr = STATE.meta?.lecture_watchlist_subjects || []; const wlLabel = wlArr.length ? wlArr.map(x => x.toUpperCase()).join(', ') : 'белый список';

  const renderWatchRow = l => {
    const isExp = expandedSummaries.has(l.id);
    const dur = Number(l.duration_min) > 0 ? `${l.duration_min} мин` : '';
    return `
      <div class="lec-row hover-subtle ${l.watched ? 'is-done' : ''}" id="lec-${esc(l.id)}">
        <div class="lec-gutter">
          <span>${esc(fmtDDMM(l.date))}</span>
          ${dur ? `<span class="lec-dur">${esc(dur)}</span>` : ''}
        </div>
        <button type="button" class="check-btn" role="checkbox" aria-checked="${l.watched ? 'true' : 'false'}" aria-label="Отметить лекцию просмотренной: ${esc(l.title)}" onclick="toggleLecture('${esc(l.id)}', this)">
          <span class="check-box">${CHECK_SVG}</span>
        </button>
        <div class="lec-body">
          <div>
            <span class="row-title">${esc(l.title)}</span>
            ${l.quality === 'partial' ? ' <span class="lec-partial">· Слайды / часть звука</span>' : ''}
          </div>
          ${l.summary ? `<p class="lec-summary ${isExp ? 'is-expanded' : ''}" onclick="toggleSummary('${esc(l.id)}')" title="Нажмите, чтобы развернуть">${esc(l.summary)}</p>` : ''}
          ${(l.links || []).length ? `<div class="lec-links">${l.links.map(lk => `<a class="chip-link" href="${esc(lectureHref(l, lk))}" target="_blank" rel="noopener">${esc(lk.label)} ↗</a>`).join('')}</div>` : ''}
        </div>
      </div>`;
  };

  const archSubjIds = [...new Set(archive.map(l => l.subject_id))];
  if (archiveSubjFilter !== 'all' && !archSubjIds.includes(archiveSubjFilter)) archiveSubjFilter = 'all';
  const filteredArchive = archiveSubjFilter === 'all' ? archive : archive.filter(l => l.subject_id === archiveSubjFilter);

  mount.innerHTML = `
    <section class="lec-section">
      <div class="section-heading"><h2>К просмотру · ${esc(wlLabel)} <span class="section-count">${unwatched.length}</span></h2></div>
      ${unwatched.length ? unwatched.map(renderWatchRow).join('') : '<div class="empty-note">Все лекции из списка просмотрены.</div>'}
      ${watched.length ? `
        <details class="collapsed-bucket" id="watchedLecsDetails" style="margin-block-start:16px">
          <summary>Просмотренные (${watched.length}) ▾</summary>
          ${watched.map(renderWatchRow).join('')}
        </details>` : ''}
    </section>

    <section class="lec-section">
      <div class="archive-head-row">
        <h2>Автоархив остальных пар <span class="section-count">${archive.length}</span></h2>
        <div class="archive-select-wrap">
          <select class="archive-select" aria-label="Фильтр архива по предмету" onchange="setArchiveSubj(this.value)">
            <option value="all" ${archiveSubjFilter === 'all' ? 'selected' : ''}>Все предметы (${archive.length})</option>
            ${archSubjIds.map(id => `<option value="${esc(id)}" ${archiveSubjFilter === id ? 'selected' : ''}>${esc(sm[id]?.short_title || id)}</option>`).join('')}
          </select>
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 6.2L8 9.8l3.5-3.6"/></svg>
        </div>
      </div>
      ${filteredArchive.map(l => {
        const isExp = expandedSummaries.has(l.id);
        return `
          <div class="lec-row is-archive hover-subtle" id="lec-${esc(l.id)}">
            <div class="lec-gutter">${esc(fmtDDMM(l.date))}</div>
            <div class="lec-body">
              <div>
                <span class="task-meta-inline">${esc(sm[l.subject_id]?.short_title || l.subject_id)} · </span>
                <span class="row-title">${esc(l.title)}</span>
                ${l.quality === 'partial' ? ' <span class="lec-partial">· Слайды / часть звука</span>' : ''}
              </div>
              ${l.summary ? `<p class="lec-summary ${isExp ? 'is-expanded' : ''}" onclick="toggleSummary('${esc(l.id)}')" title="Нажмите, чтобы развернуть">${esc(l.summary)}</p>` : ''}
              ${(l.links || []).length ? `<div class="lec-links">${l.links.map(lk => `<a class="chip-link" href="${esc(lectureHref(l, lk))}" target="_blank" rel="noopener">${esc(lk.label)} ↗</a>`).join('')}</div>` : ''}
            </div>
          </div>`;
      }).join('')}
    </section>
  `;
}

/* === INTERACTIONS & MUTATIONS === */
function switchView(v) {
  currentView = v;
  document.querySelectorAll('.view').forEach(el => el.classList.toggle('active', el.id === 'view-' + v));
  document.querySelectorAll('#mainNav .nav-tab').forEach(b => {
    if (b.dataset.view === v) b.setAttribute('aria-current', 'page');
    else b.removeAttribute('aria-current');
  });
  closeAllPopovers();
}

function selectPlanDay(dateStr, scrollStrip = false) {
  selectedPlanDate = dateStr;
  renderToday(scrollStrip);
}
function setTrackFilter(f) { trackFilter = f; renderToday(false); }
function setHorizonMode(m) { horizonMode = m; renderHorizon(); }
function setSubjFilter(f) { subjFilter = f; renderSubjects(); }
function setArchiveSubj(id) { archiveSubjFilter = id; renderLectures(); }

function toggleSubject(id) {
  if (expandedSubjects.has(id)) expandedSubjects.delete(id);
  else expandedSubjects.add(id);
  renderSubjects();
}
function toggleInlineNotes(id) {
  if (expandedNotes.has(id)) expandedNotes.delete(id);
  else expandedNotes.add(id);
  if (currentView === 'today') renderToday(false);
  else if (currentView === 'horizon') renderHorizon();
}
function toggleAuditExpand(id) {
  if (expandedAudits.has(id)) expandedAudits.delete(id);
  else expandedAudits.add(id);
  renderToday(false);
}
function toggleSummary(id) {
  if (expandedSummaries.has(id)) expandedSummaries.delete(id);
  else expandedSummaries.add(id);
  renderLectures();
}

function findMatchingOpenTaskForPlan(item) {
  if (!item || !item.subject_id) return null;
  const tokens = (item.title + ' ' + (item.notes || '')).toLowerCase().split(/[^a-zа-яё0-9]+/i).filter(w => w.length >= 4);
  return (STATE.tasks || []).find(t => {
    if (t.done || t.subject_id !== item.subject_id) return false;
    if (taskDiffHours(t) <= 36) return true;
    if (item.url && t.url && item.url === t.url) return true;
    const tLow = (t.title + ' ' + (t.notes || '')).toLowerCase();
    return tokens.filter(tok => tLow.includes(tok)).length >= 2;
  }) || null;
}

async function togglePlanItem(id, btnEl) {
  let target = null;
  for (const day of (STATE.daily_plan || [])) {
    const found = (day.items || []).find(x => x.id === id);
    if (found) { target = found; break; }
  }
  if (!target) return;
  target.done = !target.done;

  // Focus-preserving DOM patch first, then refresh counters
  if (btnEl) {
    btnEl.setAttribute('aria-checked', target.done ? 'true' : 'false');
    const row = btnEl.closest('.timetable-row, .carryover-row');
    if (row) row.classList.toggle('is-done', target.done);
  }
  renderNavBadges();
  renderToday(false);
  const refocused = document.querySelector(`#plan-row-${CSS.escape(id)} .check-btn`);
  if (refocused && btnEl) refocused.focus({ preventScroll: true });

  await persistMutation('/api/toggle-plan-item', { id, done: target.done }, 'planItems', id, target.done);

  if (target.done) {
    const linked = findMatchingOpenTaskForPlan(target);
    if (linked) {
      const shortT = linked.title.length > 44 ? linked.title.slice(0, 43) + '…' : linked.title;
      showToast(`Шаг закрыт. Закрыть задачу «${shortT}» в Горизонте?`, {
        label: 'Закрыть',
        onClick: () => toggleTask(linked.id, null),
      });
    }
  }
}

async function toggleTask(id, btnEl) {
  const t = (STATE.tasks || []).find(x => x.id === id);
  if (!t) return;
  t.done = !t.done;
  renderNavBadges();
  renderHorizon();
  if (btnEl) {
    const refocused = document.querySelector(`#task-row-${CSS.escape(id)} .check-btn`);
    if (refocused) refocused.focus({ preventScroll: true });
  }
  await persistMutation('/api/toggle-task', { id, done: t.done }, 'tasks', id, t.done);
  if (t.done) showToast('Задача закрыта');
}

async function toggleLecture(id, btnEl) {
  const l = (STATE.lectures || []).find(x => x.id === id);
  if (!l) return;
  l.watched = !l.watched;
  renderNavBadges();
  renderLectures();
  if (btnEl) {
    const refocused = document.querySelector(`#lec-${CSS.escape(id)} .check-btn`);
    if (refocused) refocused.focus({ preventScroll: true });
  }
  await persistMutation('/api/toggle-lecture', { id, watched: l.watched }, 'watched', id, l.watched);
}

async function toggleAudit(id) {
  const a = (STATE.audits || []).find(x => x.id === id);
  if (!a) return;
  const el = document.getElementById('audit-' + id);
  const deltaH = el ? el.getBoundingClientRect().height + 8 : 0;
  const elTopAbs = el ? (el.getBoundingClientRect().top + window.scrollY) : 0;
  const wasUnread = !a.read;

  a.read = !a.read;
  markReadTodayLS(localDateISO(), id, a.read);
  renderNavBadges();
  renderToday(false);

  if (wasUnread && deltaH > 0 && window.scrollY > elTopAbs) {
    window.scrollBy(0, -deltaH);
  }
  await persistMutation('/api/toggle-audit', { id, read: a.read }, 'audits', id, a.read);
  showToast(a.read ? 'Сводка перенесена в архив под задачами дня' : 'Сводка возвращена наверх');
}

function jumpToTask(taskId) {
  horizonMode = 'tasks';
  switchView('horizon');
  renderHorizon();
  const t = (STATE.tasks || []).find(x => x.id === taskId);
  if (t && t.done) {
    const det = document.getElementById('closedTasksDetails');
    if (det) det.open = true;
  }
  focusAndFlash('task-row-' + taskId);
}

function focusAndFlash(elId) {
  setTimeout(() => {
    const el = document.getElementById(elId);
    if (!el) return;
    el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    el.classList.add('deep-link-highlight');
    setTimeout(() => el.classList.remove('deep-link-highlight'), 950);
  }, 40);
}

/* === TOAST === */
function showToast(msg, action = null) {
  const box = document.getElementById('taskBridgeToast');
  document.getElementById('toastMsg').textContent = msg;
  const acts = document.getElementById('toastActions');
  acts.innerHTML = '';
  if (action) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn-primary';
    btn.textContent = action.label;
    btn.addEventListener('click', () => { hideToast(); action.onClick(); });
    acts.appendChild(btn);
  }
  const cls = document.createElement('button');
  cls.type = 'button';
  cls.className = 'toast-close';
  cls.setAttribute('aria-label', 'Закрыть уведомление');
  cls.textContent = '×';
  cls.addEventListener('click', hideToast);
  acts.appendChild(cls);

  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(hideToast, action ? 7000 : 2800);
}
function hideToast() {
  document.getElementById('taskBridgeToast').hidden = true;
  clearTimeout(toastTimer);
}

/* === GLOBAL FIELD-TARGETED SEARCH (<dialog>) === */
function urlTokens(url) {
  if (!url) return '';
  return String(url).replace(/^https?:\/\/(www\.)?/i, '').replace(/[?#].*$/, '');
}

function buildSearchIndex() {
  const sm = subjMap();
  const idx = [];

  (STATE.audits || []).forEach(a => {
    const itemsTxt = (a.items || []).map(it => it.text + ' ' + (it.links || []).map(l => `${l.label} ${urlTokens(l.url)}`).join(' ')).join(' ');
    idx.push({
      kind: `Сводка · ${fmtDDMM(a.date)}`,
      title: a.title,
      haystack: [a.title, a.body, itemsTxt, a.slot, a.date, urlTokens(a.action_url)].join(' ').toLowerCase(),
      go: () => {
        selectedPlanDate = a.date;
        switchView('today');
        renderToday(true);
        const el = document.getElementById('audit-' + a.id);
        if (el && el.tagName === 'DETAILS') el.open = true;
        focusAndFlash('audit-' + a.id);
      },
    });
  });

  (STATE.daily_plan || []).forEach(day => {
    (day.items || []).forEach(it => {
      const sName = sm[it.subject_id]?.short_title || '';
      idx.push({
        kind: `План · ${fmtDDMM(day.date)}`,
        title: it.title,
        haystack: [day.label, it.title, it.notes, it.step_badge, sName, urlTokens(it.url)].join(' ').toLowerCase(),
        go: () => {
          selectedPlanDate = day.date;
          trackFilter = 'all';
          if (it.notes) expandedNotes.add(it.id);
          switchView('today');
          renderToday(true);
          focusAndFlash('plan-row-' + it.id);
        },
      });
    });
  });

  (STATE.tasks || []).forEach(t => {
    const sName = sm[t.subject_id]?.short_title || '';
    idx.push({
      kind: `Задача · ${sName}`,
      title: t.title,
      haystack: [t.title, t.notes, sName, t.deadline, urlTokens(t.url)].join(' ').toLowerCase(),
      go: () => {
        if (t.notes) expandedNotes.add(t.id);
        jumpToTask(t.id);
      },
    });
  });

  (STATE.subjects || []).forEach(s => {
    const assignTxt = (s.assignments || []).map(a => `${a.title} ${a.notes}`).join(' ');
    const linksTxt = (s.links || []).map(l => `${l.label} ${urlTokens(l.url)}`).join(' ');
    idx.push({
      kind: 'Предмет',
      title: `${s.short_title} — ${s.status_badge}`,
      haystack: [
        s.title, s.short_title, s.teacher, s.contacts, s.format, s.status_badge,
        ...(s.now || []), ...(s.upcoming || []), ...(s.done || []), ...(s.unknowns || []),
        ...(s.grading_rules || []), assignTxt, linksTxt, urlTokens(s.room_or_link),
      ].join(' ').toLowerCase(),
      go: () => {
        subjFilter = 'all';
        expandedSubjects.add(s.id);
        switchView('subjects');
        renderSubjects();
        const panel = document.getElementById('subj-panel-' + s.id);
        if (panel) panel.querySelectorAll('details').forEach(d => { d.open = true; });
        focusAndFlash('subj-' + s.id);
      },
    });
  });

  (STATE.lectures || []).forEach(l => {
    const sName = sm[l.subject_id]?.short_title || '';
    const linksTxt = (l.links || []).map(lk => `${lk.label} ${urlTokens(lk.url)}`).join(' ');
    idx.push({
      kind: `Лекция · ${fmtDDMM(l.date)} · ${sName}`,
      title: l.title,
      haystack: [l.title, l.summary, l.date, sName, linksTxt].join(' ').toLowerCase(),
      go: () => {
        archiveSubjFilter = 'all';
        expandedSummaries.add(l.id);
        switchView('lectures');
        renderLectures();
        if (l.watched) {
          const det = document.getElementById('watchedLecsDetails');
          if (det) det.open = true;
        }
        focusAndFlash('lec-' + l.id);
      },
    });
  });

  (STATE.schedule || []).forEach(ev => {
    const sName = sm[ev.subject_id]?.short_title || '';
    const locTxt = /^https?:\/\//i.test(ev.location || '') ? urlTokens(ev.location) : (ev.location || '');
    idx.push({
      kind: `Пара · ${fmtDDMM(ev.date)} ${ev.start.slice(11, 16)}`,
      title: ev.title,
      haystack: [ev.title, ev.notes, ev.date, locTxt, sName].join(' ').toLowerCase(),
      go: () => {
        horizonMode = 'agenda';
        switchView('horizon');
        renderHorizon();
        focusAndFlash('ag-sched-' + ev.sync_key);
      },
    });
  });

  (STATE.calendar_deadlines || []).forEach(d => {
    const sName = sm[d.subject_id]?.short_title || '';
    idx.push({
      kind: `Рубеж · ${fmtDDMM(d.start)}`,
      title: stripBrackets(d.title),
      haystack: [d.title, d.description, d.start, sName, urlTokens(extractFirstUrl(d.description))].join(' ').toLowerCase(),
      go: () => {
        horizonMode = isWindowDeadline(d) ? 'tasks' : 'agenda';
        switchView('horizon');
        renderHorizon();
        focusAndFlash(isWindowDeadline(d) ? ('dl-' + d.sync_key) : ('ag-dl-' + d.sync_key));
      },
    });
  });

  return idx;
}

function renderSearchResults(q) {
  const terms = String(q || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
  const all = buildSearchIndex();
  searchHits = terms.length ? all.filter(it => terms.every(t => it.haystack.includes(t))).slice(0, 24) : all.slice(0, 8);
  searchSelectedIdx = 0;

  const list = document.getElementById('searchResults');
  document.getElementById('searchCountLabel').textContent = terms.length ? `Найдено: ${searchHits.length}` : 'Быстрые переходы';
  if (!searchHits.length) {
    list.innerHTML = '<div class="empty-note" style="padding:18px 10px">Ничего не найдено.</div>';
    return;
  }
  list.innerHTML = searchHits.map((h, i) => `
    <button type="button" class="search-hit hover-subtle" role="option" aria-selected="${i === 0 ? 'true' : 'false'}" onclick="activateSearchHit(${i})">
      <div class="search-hit-main">
        <div class="search-hit-kind">${esc(h.kind)}</div>
        <div class="search-hit-title">${esc(h.title)}</div>
      </div>
      <span class="search-hit-go">Перейти →</span>
    </button>`).join('');
}

function openSearchDialog() {
  closeAllPopovers();
  lastFocusBeforeSearch = document.activeElement;
  const dlg = document.getElementById('searchDialog');
  const inp = document.getElementById('searchDialogInput');
  inp.value = '';
  renderSearchResults('');
  if (!dlg.open) dlg.showModal();
  inp.focus();
}
function closeSearchDialog() {
  const dlg = document.getElementById('searchDialog');
  if (dlg.open) dlg.close();
  if (lastFocusBeforeSearch && typeof lastFocusBeforeSearch.focus === 'function') {
    lastFocusBeforeSearch.focus();
  }
}
function activateSearchHit(idx) {
  const hit = searchHits[idx];
  if (!hit) return;
  closeSearchDialog();
  hit.go();
}

/* === POPOVERS === */
function closeAllPopovers() {
  [['portalsBtn', 'portalsMenu'], ['syncBtn', 'syncMenu']].forEach(([bId, mId]) => {
    const b = document.getElementById(bId);
    const m = document.getElementById(mId);
    if (b) b.setAttribute('aria-expanded', 'false');
    if (m) m.hidden = true;
  });
}
function togglePopover(btnId, menuId) {
  const btn = document.getElementById(btnId);
  const menu = document.getElementById(menuId);
  const willOpen = menu.hidden;
  closeAllPopovers();
  if (willOpen) {
    menu.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
  }
}

/* === INIT & EVENTS === */
function renderAll(autoScrollStrip = false) {
  renderSyncChrome();
  renderNavBadges();
  renderToday(autoScrollStrip);
  renderHorizon();
  renderSubjects();
  renderLectures();
}

function bindEvents() {
  document.querySelectorAll('#mainNav .nav-tab').forEach(b => {
    b.addEventListener('click', () => switchView(b.dataset.view));
  });
  document.getElementById('portalsBtn').addEventListener('click', e => {
    e.stopPropagation();
    togglePopover('portalsBtn', 'portalsMenu');
  });
  document.getElementById('syncBtn').addEventListener('click', e => {
    e.stopPropagation();
    togglePopover('syncBtn', 'syncMenu');
  });
  document.addEventListener('click', e => {
    if (!e.target.closest('.util-wrap')) closeAllPopovers();
  });

  document.getElementById('searchOpenBtn').addEventListener('click', openSearchDialog);
  document.getElementById('searchCloseBtn').addEventListener('click', closeSearchDialog);
  const dlg = document.getElementById('searchDialog');
  dlg.addEventListener('click', e => { if (e.target === dlg) closeSearchDialog(); });
  dlg.addEventListener('close', () => {
    if (lastFocusBeforeSearch && typeof lastFocusBeforeSearch.focus === 'function') lastFocusBeforeSearch.focus();
  });

  const inp = document.getElementById('searchDialogInput');
  inp.addEventListener('input', e => renderSearchResults(e.target.value));
  inp.addEventListener('keydown', e => {
    if (!searchHits.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      searchSelectedIdx = (searchSelectedIdx + (e.key === 'ArrowDown' ? 1 : -1) + searchHits.length) % searchHits.length;
      const nodes = document.querySelectorAll('#searchResults .search-hit');
      nodes.forEach((n, i) => n.setAttribute('aria-selected', i === searchSelectedIdx ? 'true' : 'false'));
      nodes[searchSelectedIdx]?.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      e.preventDefault();
      activateSearchHit(searchSelectedIdx);
    }
  });

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      closeAllPopovers();
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.code === 'KeyK') {
      e.preventDefault();
      if (dlg.open) closeSearchDialog(); else openSearchDialog();
      return;
    }
    const tag = (document.activeElement?.tagName || '').toLowerCase();
    const typing = tag === 'input' || tag === 'textarea' || tag === 'select' || document.activeElement?.isContentEditable;
    if (e.key === '/' && !typing && !dlg.open) {
      e.preventDefault();
      openSearchDialog();
    }
  });

  document.getElementById('themeToggle').addEventListener('click', () => {
    const cur = getThemePref();
    const next = cur === 'auto' ? 'dark' : cur === 'dark' ? 'light' : 'auto';
    try { localStorage.setItem('curator_theme_mode', next); } catch {}
    applyTheme(next);
  });
  if (themeMedia.addEventListener) {
    themeMedia.addEventListener('change', () => { if (getThemePref() === 'auto') applyTheme('auto'); });
  }
}

const themeMedia = window.matchMedia('(prefers-color-scheme: light)');
function getThemePref() {
  try {
    const v = localStorage.getItem('curator_theme_mode');
    if (v === 'auto' || v === 'dark' || v === 'light') return v;
  } catch {}
  return 'auto';
}
function applyTheme(pref) {
  const mode = (pref === 'dark' || pref === 'light') ? pref : 'auto';
  const resolved = mode === 'auto' ? (themeMedia.matches ? 'light' : 'dark') : mode;
  document.documentElement.dataset.theme = resolved;
  const btn = document.getElementById('themeToggle');
  const lbl = document.getElementById('themeModeLabel');
  const labelMap = {
    auto: `Авто (${resolved === 'light' ? 'светлая' : 'тёмная'})`,
    dark: 'Тёмная',
    light: 'Светлая',
  };
  if (lbl) lbl.textContent = mode === 'auto' ? 'Авто' : mode === 'dark' ? 'Тёмн.' : 'Светл.';
  if (btn) {
    btn.setAttribute('aria-label', `Тема: ${labelMap[mode]}`);
    btn.setAttribute('title', `Тема: ${labelMap[mode]} (клик: Авто → Тёмная → Светлая)`);
  }
}

async function init() {
  applyTheme(getThemePref());

  if (IS_HTTP) {
    try {
      const r = await fetch('/api/state', { cache: 'no-store' });
      if (r.ok) {
        STATE = normalizeState(await r.json());
        applyPendingQueueToState();
        syncState = readJSONLS(LS_QUEUE, []).length ? 'offline' : 'live';
        if (syncState === 'offline') flushPendingQueue();
      } else {
        syncState = 'offline';
        applyPendingQueueToState();
      }
    } catch {
      syncState = 'offline';
      applyPendingQueueToState();
    }
  } else {
    syncState = 'local';
    applyLocalOverrides();
  }

  bindEvents();
  renderAll(true);
}

init();
</script>
</body>
</html>
"""


def build(source_path: Path | None = None, strict: bool = True) -> Path:
    src = source_path or (STATE_PATH if STATE_PATH.exists() else EXAMPLE_STATE_PATH)
    state = json.loads(src.read_text(encoding="utf-8"))
    if strict:
        import sys
        import validate_state
        vres = validate_state.validate(state, is_demo=src.name.endswith(".example.json"))
        for w in vres["warnings"]:
            print(f"[VALIDATE WARN] {w['code']} ({w['path']}): {w['msg']}", file=sys.stderr)
        if not vres["ok"]:
            for e in vres["errors"]:
                print(f"[VALIDATE ERROR] {e['code']} ({e['path']}): {e['msg']}", file=sys.stderr)
            raise SystemExit("Aborting build_dashboard due to validate_state errors (pass --no-validate to override).")
    embedded = json.dumps(state, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__EMBEDDED_STATE_JSON__", embedded)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built dashboard from {src.name}: {OUT_HTML} ({len(html):,} chars, {len(state.get('subjects', []))} subjects, {len(state.get('lectures', []))} lectures, {len(state.get('tasks', []))} tasks)")
    return OUT_HTML


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-validate", action="store_true", help="Skip strict validate_state gate")
    args = ap.parse_args()
    build(strict=not args.no_validate)
