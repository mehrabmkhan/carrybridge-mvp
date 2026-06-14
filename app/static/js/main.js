// CarryBridge — main.js
// Minimal vanilla JS: mobile nav, form validation, auto-dismiss alerts

document.addEventListener('DOMContentLoaded', () => {

  // ── Mobile Nav Toggle ──────────────────────────────────────
  const toggle = document.getElementById('nav-toggle');
  const navLinks = document.getElementById('nav-links');
  if (toggle && navLinks) {
    toggle.addEventListener('click', () => {
      navLinks.classList.toggle('open');
    });
    // Close nav on link click
    navLinks.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => navLinks.classList.remove('open'));
    });
  }

  // ── Auto-dismiss flash alerts after 5s ────────────────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity 0.4s ease';
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 400);
    }, 5000);
  });

  // ── Date field: prevent past dates on departure ────────────
  const today = new Date().toISOString().split('T')[0];
  document.querySelectorAll('input[name="departure_date"], input[name="deadline_date"]').forEach(el => {
    if (!el.min) el.min = today;
  });

  // ── Departure → arrival date constraint ───────────────────
  const depField = document.getElementById('departure_date');
  const arrField = document.getElementById('arrival_date');
  if (depField && arrField) {
    depField.addEventListener('change', () => {
      arrField.min = depField.value;
      if (arrField.value && arrField.value < depField.value) {
        arrField.value = depField.value;
      }
    });
  }

  // ── Confirm before delete ──────────────────────────────────
  document.querySelectorAll('.delete-form').forEach(form => {
    form.addEventListener('submit', e => {
      if (!confirm('Are you sure you want to delete this? This cannot be undone.')) {
        e.preventDefault();
      }
    });
  });

  // ── Numeric input: prevent negative ───────────────────────
  document.querySelectorAll('input[type="number"]').forEach(el => {
    el.addEventListener('input', () => {
      if (parseFloat(el.value) < 0) el.value = 0;
    });
  });

});
