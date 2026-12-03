/* site.js — Too Apps minimal usability helpers */

(function () {
  'use strict';

  /* ── Language switch ─────────────────────────────────────────
     The site now ships real, separately-indexable /en/ pages, so the toggle
     navigates to the counterpart URL instead of swapping text in place.
     English pages carry an explicit href back to Chinese; Chinese pages fall
     back to computing the /en/ URL from the current path. */
  const toggle = document.querySelector('.lang-toggle');
  if (toggle) {
    toggle.addEventListener('click', function (e) {
      e.preventDefault();
      window.location.href = toggle.getAttribute('href') || counterpartUrl();
    });
  }

  function counterpartUrl() {
    const path = window.location.pathname;
    if (path.indexOf('/en/') === 0) return path.slice(3) || '/';
    if (path === '/' || path === '') return '/en/';
    return '/en' + path;
  }

  /* ── FAQ Accordion ───────────────────────────────────────── */
  document.querySelectorAll('.faq-question').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const expanded = btn.getAttribute('aria-expanded') === 'true';
      const answer = btn.closest('.faq-item').querySelector('.faq-answer');

      btn.setAttribute('aria-expanded', String(!expanded));
      answer.hidden = expanded;
    });
  });

  /* ── Smooth-scroll for anchor links (fallback for older Safari) ── */
  document.querySelectorAll('a[href^="#"]').forEach(function (link) {
    link.addEventListener('click', function (e) {
      const target = document.querySelector(link.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  /* ── Clickable App Cards ─────────────────────────────────── */
  document.querySelectorAll('.app-card[data-detail-href]').forEach(function (card) {
    const detailHref = card.getAttribute('data-detail-href');
    if (!detailHref) return;

    card.addEventListener('click', function (e) {
      if (e.target.closest('a, button')) return;
      window.location.href = detailHref;
    });

    card.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      if (e.target.closest('a, button')) return;
      e.preventDefault();
      window.location.href = detailHref;
    });
  });

}());
