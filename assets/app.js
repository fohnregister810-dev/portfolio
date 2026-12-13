(function () {
  // 1. Мобильное меню
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.nav');
  if (toggle && nav) {
    const isEn = document.documentElement.lang === 'en';
    const labels = isEn ? ['Open menu', 'Close menu'] : ['Открыть меню', 'Закрыть меню'];
    const setMenu = (open) => {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', labels[open ? 1 : 0]);
    };
    setMenu(false);
    toggle.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
    nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); toggle.focus(); }
    });
  }

  // 2. Лайтбокс для скриншотов
  const lightbox = document.querySelector('.lightbox');
  if (!lightbox) return;
  const img = lightbox.querySelector('img');
  const close = lightbox.querySelector('.close');
  let caption = lightbox.querySelector('.lightbox-caption');
  if (!caption) {
    caption = document.createElement('div');
    caption.className = 'lightbox-caption';
    lightbox.appendChild(caption);
  }
  let lastTrigger = null;

  const hide = () => {
    if (!lightbox.classList.contains('open')) return;
    lightbox.classList.remove('open');
    lightbox.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    img.removeAttribute('src');
    if (lastTrigger) lastTrigger.focus();
  };

  document.querySelectorAll('[data-lightbox]').forEach((el) => {
    el.setAttribute('tabindex', '0');
    el.setAttribute('role', 'button');
    const open = () => {
      const src = el.getAttribute('data-lightbox');
      if (!src) return;
      lastTrigger = el;
      const inner = el.querySelector('img');
      const cap = el.querySelector('figcaption');
      img.src = src;
      img.alt = inner ? inner.alt : '';
      caption.textContent = cap ? cap.textContent : (inner ? inner.alt : '');
      lightbox.classList.add('open');
      lightbox.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
      if (close) close.focus();
    };
    el.addEventListener('click', open);
    el.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); }
    });
  });

  lightbox.addEventListener('click', (e) => { if (e.target !== img) hide(); });
  document.addEventListener('keydown', (e) => {
    if (!lightbox.classList.contains('open')) return;
    if (e.key === 'Escape') hide();
    if (e.key === 'Tab') { e.preventDefault(); if (close) close.focus(); }
  });
})();
