import { getProducts, getOffers } from './api.js';
import { productCard } from './product-card.js';
import { mountChatWidget } from './chat-widget.js';

const productGrid = document.querySelector('#product-grid');
const reviewGrid = document.querySelector('#review-grid');

function initMotion() {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const revealTargets = document.querySelectorAll(
    '.hero-copy, .hero-art, .trust-section .row > div, .section-heading, .promise-section .row > *, .product-grid-item, .review-grid-item, .site-footer',
  );

  revealTargets.forEach((element, index) => {
    element.dataset.reveal = '';
    element.style.setProperty('--reveal-delay', `${Math.min(index % 4, 3) * 85}ms`);
  });

  document.documentElement.classList.add('motion-ready');
  if (reducedMotion || !('IntersectionObserver' in window)) {
    revealTargets.forEach((element) => element.classList.add('is-visible'));
  } else {
    const observer = new IntersectionObserver((entries, currentObserver) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        currentObserver.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -36px 0px' });
    revealTargets.forEach((element) => observer.observe(element));
  }

  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href]');
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const destination = new URL(link.href, window.location.href);
    if (destination.origin !== window.location.origin || destination.pathname === window.location.pathname || link.target || link.hasAttribute('download')) return;
    event.preventDefault();
    document.documentElement.classList.add('is-leaving');
    window.setTimeout(() => window.location.assign(destination.href), reducedMotion ? 0 : 180);
  });

  window.addEventListener('pageshow', () => document.documentElement.classList.remove('is-leaving'));
}

function renderOffer(offers) {
  const slot = document.querySelector('#offer-slot');
  if (!offers.length) return;
  const offer = offers[0];
  const banner = document.createElement('div');
  banner.className = 'offer-banner';
  banner.innerHTML = `<div class="container-xxl offer-inner"><span class="offer-sparkle" aria-hidden="true">✳</span><p><strong>${offer.headline}</strong> ${offer.description}</p><button class="copy-code" type="button" aria-label="Copy offer code ${offer.code}">${offer.code}</button><button class="offer-dismiss" type="button" aria-label="Dismiss offer">×</button></div>`;
  banner.querySelector('.copy-code').addEventListener('click', async (event) => {
    try { await navigator.clipboard.writeText(offer.code); event.currentTarget.textContent = 'COPIED!'; }
    catch { event.currentTarget.textContent = offer.code; }
  });
  banner.querySelector('.offer-dismiss').addEventListener('click', () => banner.remove());
  slot.replaceChildren(banner);
}

function renderReviews(products) {
  const reviews = products.flatMap((product) => product.reviews.map((review) => ({ ...review, product: product.name.replace('Daily Brew ', '') })));
  reviewGrid.replaceChildren(...reviews.slice(0, 4).map((review) => {
    const column = document.createElement('div'); column.className = 'col';
    column.innerHTML = `<article class="review-card card h-100"><span class="review-stars" aria-label="${review.rating} out of 5 stars">${'★'.repeat(review.rating)}${'☆'.repeat(5 - review.rating)}</span><p>“${review.text}”</p><strong>${review.name}</strong><small>Verified coffee person · ${review.product}</small></article>`;
    const card = column;
    return card;
  }));
}

async function init() {
  initMotion();
  mountChatWidget();
  try {
    const [products, offers] = await Promise.all([getProducts(), getOffers()]);
    productGrid.replaceChildren(...products.map(productCard));
    renderReviews(products); renderOffer(offers);
    productGrid.querySelectorAll('.col-12').forEach((column, index) => {
      column.classList.add('product-grid-item');
      column.dataset.reveal = '';
      column.style.setProperty('--reveal-delay', `${index * 100}ms`);
    });
    reviewGrid.querySelectorAll('.col').forEach((column, index) => {
      column.classList.add('review-grid-item');
      column.dataset.reveal = '';
      column.style.setProperty('--reveal-delay', `${index * 75}ms`);
    });
    if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
      const observer = new IntersectionObserver((entries, currentObserver) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-visible');
          currentObserver.unobserve(entry.target);
        });
      }, { threshold: 0.12, rootMargin: '0px 0px -36px 0px' });
      document.querySelectorAll('.product-grid-item, .review-grid-item').forEach((element) => observer.observe(element));
    } else {
      document.querySelectorAll('.product-grid-item, .review-grid-item').forEach((element) => element.classList.add('is-visible'));
    }
    productGrid.addEventListener('click', (event) => {
      const button = event.target.closest('.add-button');
      if (!button) return;
      const original = button.innerHTML; button.innerHTML = 'Added <span aria-hidden="true">✓</span>'; button.disabled = true;
      window.setTimeout(() => { button.innerHTML = original; button.disabled = false; }, 1400);
    });
  } catch (error) {
    const message = document.createElement('div');
    message.className = 'col-12';
    message.innerHTML = `<div class="alert alert-warning" role="status">${error.message} Please refresh and try again.</div>`;
    productGrid.replaceChildren(message);
  }
}

init();
