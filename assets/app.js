(function () {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const finePointer = window.matchMedia('(pointer: fine)').matches;

  // 1. Mobile navigation
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.nav');
  if (toggle && nav) {
    toggle.setAttribute('aria-expanded', 'false');
    const setMenu = (open) => {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
    nav.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => setMenu(false));
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && nav.classList.contains('open')) setMenu(false);
    });
  }

  // 2. Scroll progress beam
  const progressBar = document.createElement('div');
  progressBar.className = 'scroll-progress';
  progressBar.setAttribute('aria-hidden', 'true');
  document.body.prepend(progressBar);

  let scrollTicking = false;
  const updateProgress = () => {
    const docH = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
    progressBar.style.setProperty('--scroll', pct.toFixed(2) + '%');
    scrollTicking = false;
  };
  window.addEventListener('scroll', () => {
    if (!scrollTicking) {
      scrollTicking = true;
      requestAnimationFrame(updateProgress);
    }
  }, { passive: true });
  updateProgress();

  // 3. Upgraded accessible lightbox with caption
  const lightbox = document.querySelector('.lightbox');
  if (lightbox) {
    const img = lightbox.querySelector('img');
    const close = lightbox.querySelector('.close');
    let captionEl = lightbox.querySelector('.lightbox-caption');
    if (!captionEl) {
      captionEl = document.createElement('div');
      captionEl.className = 'lightbox-caption';
      lightbox.appendChild(captionEl);
    }
    let lastTrigger = null;

    document.querySelectorAll('[data-lightbox]').forEach((el) => {
      el.setAttribute('tabindex', '0');
      el.setAttribute('role', 'button');
      const open = () => {
        const src = el.getAttribute('data-lightbox');
        if (!src) return;
        lastTrigger = el;
        const innerImg = el.querySelector('img');
        const figcap = el.querySelector('figcaption');
        img.src = src;
        img.alt = innerImg ? innerImg.alt : '';
        captionEl.textContent = figcap ? figcap.textContent : (innerImg ? innerImg.alt : '');
        lightbox.classList.add('open');
        lightbox.setAttribute('aria-hidden', 'false');
        document.body.style.overflow = 'hidden';
        if (close) close.focus();
      };
      el.addEventListener('click', open);
      el.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          open();
        }
      });
    });

    const hide = () => {
      if (!lightbox.classList.contains('open')) return;
      lightbox.classList.remove('open');
      lightbox.setAttribute('aria-hidden', 'true');
      document.body.style.overflow = '';
      if (lastTrigger) lastTrigger.focus();
    };
    lightbox.addEventListener('click', (e) => {
      if (e.target === lightbox || e.target === close) hide();
    });
    if (close) close.addEventListener('click', hide);
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') hide();
    });
  }

  // 4. Cursor-tracking spotlight & subtle 3D tilt on executive cards
  if (finePointer && !reducedMotion) {
    const spotlightEls = document.querySelectorAll('.case-card, .video-card, .step, .arch-card, .hero-card');
    spotlightEls.forEach((card) => {
      card.classList.add('spotlight');
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty('--mx', x.toFixed(1) + 'px');
        card.style.setProperty('--my', y.toFixed(1) + 'px');
        if (card.classList.contains('hero-card')) {
          const rx = ((y / rect.height) - 0.5) * -6;
          const ry = ((x / rect.width) - 0.5) * 6;
          card.style.transform = `perspective(900px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg)`;
        }
      });
      if (card.classList.contains('hero-card')) {
        card.addEventListener('mouseleave', () => {
          card.style.transform = '';
        });
      }
    });
  }

  // 5. Staggered scroll reveal (progressive enhancement)
  if (!reducedMotion && 'IntersectionObserver' in window) {
    document.documentElement.classList.add('js-anim');
    const groups = [
      '.cases > .case-card',
      '.video-grid > .video-card',
      '.approach > .step',
      '.positioning-quote',
      '.split > .panel',
      '.arch > .arch-card',
      '.gallery > .figure',
      '.results > .result',
      '.contacts-box',
      '.privacy',
    ];
    const targets = [];
    groups.forEach((sel) => {
      document.querySelectorAll(sel).forEach((el, idx) => {
        el.setAttribute('data-reveal', '');
        el.style.setProperty('--delay', Math.min(idx * 65, 260) + 'ms');
        targets.push(el);
      });
    });

    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('revealed');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });

    targets.forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.top < window.innerHeight * 0.96) {
        el.classList.add('revealed');
      } else {
        io.observe(el);
      }
    });
  }

  // 6. Animated count-up metrics (preserves formatting: spaces, decimals, units)
  const parseMetric = (raw) => {
    const trimmed = raw.trim();
    const m = trimmed.match(/^([0-9\s,.]+)(.*)$/);
    if (!m) return null;
    const numStr = m[1].trim();
    const suffix = m[2] || '';
    const hasCommaDecimal = /,\d+$/.test(numStr);
    const hasDotDecimal = /\.\d+$/.test(numStr);
    const hasSpaceSep = /\s/.test(numStr);
    const hasCommaSep = /,\d{3}/.test(numStr);
    const clean = numStr.replace(/\s/g, '').replace(hasCommaDecimal ? ',' : ',', hasCommaDecimal ? '.' : '');
    const val = parseFloat(clean);
    if (!isFinite(val) || val <= 0) return null;
    const decimals = hasCommaDecimal
      ? (numStr.split(',')[1] || '').length
      : (hasDotDecimal ? (numStr.split('.')[1] || '').length : 0);
    return { val, decimals, hasCommaDecimal, hasSpaceSep, hasCommaSep, suffix, original: trimmed };
  };

  const formatMetric = (current, meta) => {
    let str = meta.decimals > 0 ? current.toFixed(meta.decimals) : String(Math.round(current));
    if (meta.hasCommaDecimal) str = str.replace('.', ',');
    if (meta.hasSpaceSep) {
      const parts = str.split(',');
      parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
      str = parts.join(',');
    } else if (meta.hasCommaSep) {
      const parts = str.split('.');
      parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
      str = parts.join('.');
    }
    return str + meta.suffix;
  };

  if (!reducedMotion && 'IntersectionObserver' in window) {
    const metricEls = document.querySelectorAll('.metric b, .result b');
    const mio = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        mio.unobserve(el);
        const meta = parseMetric(el.textContent);
        if (!meta) return;
        const duration = 900;
        const start = performance.now();
        const step = (now) => {
          const t = Math.min(1, (now - start) / duration);
          const eased = 1 - Math.pow(1 - t, 3);
          el.textContent = t >= 1 ? meta.original : formatMetric(meta.val * eased, meta);
          if (t < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    }, { threshold: 0.25 });
    metricEls.forEach((el) => mio.observe(el));
  }

  // 7. Ambient precision data-network canvas inside Hero
  const hero = document.querySelector('.hero');
  if (hero && !reducedMotion) {
    const canvas = document.createElement('canvas');
    canvas.className = 'hero-canvas';
    canvas.setAttribute('aria-hidden', 'true');
    hero.prepend(canvas);
    const ctx = canvas.getContext('2d');
    if (ctx) {
      let w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
      const count = window.innerWidth < 768 ? 18 : 38;
      const nodes = [];
      const mouse = { x: -9999, y: -9999 };
      let visible = true;

      const resize = () => {
        const r = hero.getBoundingClientRect();
        w = r.width;
        h = r.height;
        canvas.width = Math.max(1, Math.floor(w * dpr));
        canvas.height = Math.max(1, Math.floor(h * dpr));
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      };

      const initNodes = () => {
        nodes.length = 0;
        for (let i = 0; i < count; i++) {
          nodes.push({
            x: Math.random() * (w || 1200),
            y: Math.random() * (h || 540),
            vx: (Math.random() - 0.5) * 0.34,
            vy: (Math.random() - 0.5) * 0.28,
            r: Math.random() * 1.6 + 1.1,
            gold: i % 5 === 0,
          });
        }
      };

      resize();
      initNodes();
      window.addEventListener('resize', resize, { passive: true });

      if (finePointer) {
        hero.addEventListener('mousemove', (e) => {
          const r = hero.getBoundingClientRect();
          mouse.x = e.clientX - r.left;
          mouse.y = e.clientY - r.top;
        }, { passive: true });
        hero.addEventListener('mouseleave', () => {
          mouse.x = -9999;
          mouse.y = -9999;
        });
      }

      if ('IntersectionObserver' in window) {
        new IntersectionObserver((entries) => {
          visible = entries[0].isIntersecting;
        }, { threshold: 0 }).observe(hero);
      }

      const maxDist = window.innerWidth < 768 ? 115 : 155;
      const draw = () => {
        if (visible) {
          ctx.clearRect(0, 0, w, h);
          for (let i = 0; i < nodes.length; i++) {
            const a = nodes[i];
            a.x += a.vx;
            a.y += a.vy;
            if (a.x < 0 || a.x > w) a.vx *= -1;
            if (a.y < 0 || a.y > h) a.vy *= -1;

            for (let j = i + 1; j < nodes.length; j++) {
              const b = nodes[j];
              const dx = a.x - b.x;
              const dy = a.y - b.y;
              const dist = Math.hypot(dx, dy);
              if (dist < maxDist) {
                const alpha = (1 - dist / maxDist) * 0.22;
                ctx.strokeStyle = (a.gold || b.gold)
                  ? `rgba(212, 168, 83, ${(alpha * 0.85).toFixed(3)})`
                  : `rgba(96, 165, 250, ${alpha.toFixed(3)})`;
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(a.x, a.y);
                ctx.lineTo(b.x, b.y);
                ctx.stroke();
              }
            }

            const md = Math.hypot(a.x - mouse.x, a.y - mouse.y);
            if (md < 180) {
              const alpha = (1 - md / 180) * 0.34;
              ctx.strokeStyle = `rgba(96, 165, 250, ${alpha.toFixed(3)})`;
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(a.x, a.y);
              ctx.lineTo(mouse.x, mouse.y);
              ctx.stroke();
            }

            ctx.fillStyle = a.gold ? 'rgba(212, 168, 83, 0.78)' : 'rgba(147, 197, 253, 0.72)';
            ctx.beginPath();
            ctx.arc(a.x, a.y, a.r, 0, Math.PI * 2);
            ctx.fill();
          }
        }
        requestAnimationFrame(draw);
      };
      requestAnimationFrame(draw);
    }
  }
})();
