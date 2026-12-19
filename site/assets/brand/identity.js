'use strict';
window.TrainingBrand = Object.freeze({
  "name": "Mad Mallard Personal Training",
  "header": "MAD MALLARD",
  "subtitle": "PERSONAL TRAINING",
  "logo": "assets/brand/mallard.svg",
  "illustration": "assets/brand/strength-illustration.svg",
  "slug": "mad-mallard",
  "colors": {
    "forest": "#102d24",
    "ivory": "#f5f1e8",
    "ink": "#202522",
    "orange": "#ef780c",
    "olive": "#647c37",
    "muted": "#46564c",
    "line": "#d9d8cb",
    "accent-dark": "#a23f00",
    "accent-light": "#ffb368",
    "button-ink": "#17251e"
  }
});
(function applyBrand(brand) {
  const root = document.documentElement;
  for (const [key,value] of Object.entries(brand.colors)) {
    if (/^[a-z-]+$/.test(key) && /^#[0-9a-f]{6}$/i.test(value)) root.style.setProperty('--'+key,value);
  }
  document.querySelectorAll('[data-brand-name]').forEach(el => { el.textContent = brand.name; });
  document.querySelectorAll('[data-brand-header]').forEach(el => { el.textContent = brand.header; });
  document.querySelectorAll('[data-brand-subtitle]').forEach(el => { el.textContent = brand.subtitle; });
  document.querySelectorAll('[data-brand-logo]').forEach(el => { el.src = '/'+brand.logo; });
  document.querySelectorAll('[data-brand-icon]').forEach(el => { el.href = '/'+brand.logo; });
  document.querySelectorAll('[data-brand-illustration]').forEach(el => { el.src = '/'+brand.illustration; });
  const title = document.querySelector('title[data-brand-title]');
  if (title) document.title = title.dataset.brandTitle+' | '+brand.name;
  const description = document.querySelector('meta[data-brand-description]');
  if (description) description.content = brand.name+'. '+description.dataset.brandDescription;
})(window.TrainingBrand);
