(function () {
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.nav');
  if (toggle && nav) {
    toggle.addEventListener('click', () => nav.classList.toggle('open'));
  }

  const lightbox = document.querySelector('.lightbox');
  if (lightbox) {
    const img = lightbox.querySelector('img');
    const close = lightbox.querySelector('.close');
    document.querySelectorAll('[data-lightbox]').forEach((el) => {
      el.addEventListener('click', () => {
        const src = el.getAttribute('data-lightbox');
        if (!src) return;
        img.src = src;
        lightbox.classList.add('open');
      });
    });
    const hide = () => lightbox.classList.remove('open');
    lightbox.addEventListener('click', hide);
    if (close) close.addEventListener('click', hide);
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') hide();
    });
  }
})();
