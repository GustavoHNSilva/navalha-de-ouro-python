// main.js — Navalha de Ouro (Animated Edition)

document.addEventListener('DOMContentLoaded', function () {

  // ── Ano dinâmico no footer ──
  document.querySelectorAll('.js-ano').forEach(el => el.textContent = new Date().getFullYear());

  // ── Loading screen ──
  const loader = document.getElementById('page-loader');
  if (loader) {
    setTimeout(() => loader.classList.add('done'), 1100);
  }

  // ── Cursor padrão (efeito customizado removido) ──

  // ── Scroll progress bar ──
  const progressBar = document.getElementById('scroll-progress');
  if (progressBar) {
    window.addEventListener('scroll', () => {
      const total = document.documentElement.scrollHeight - window.innerHeight;
      progressBar.style.width = (window.scrollY / total * 100) + '%';
    }, { passive: true });
  }

  // ── Header sticky com classe ao scroll ──
  const header = document.querySelector('.site-header');
  window.addEventListener('scroll', () => {
    if (header) header.classList.toggle('scrolled', window.scrollY > 60);
  }, { passive: true });

  // ── Mobile nav toggle ──
  const btn = document.getElementById('nav-toggle');
  const nav = document.getElementById('main-nav');
  if (btn && nav) {
    btn.addEventListener('click', () => {
      const aberto = nav.classList.toggle('aberto');
      btn.setAttribute('aria-expanded', aberto);
      btn.textContent = aberto ? '✕' : '☰';
    });
    document.addEventListener('click', e => {
      if (!btn.contains(e.target) && !nav.contains(e.target)) {
        nav.classList.remove('aberto');
        btn.setAttribute('aria-expanded', 'false');
        btn.textContent = '☰';
      }
    });
  }

  // ── Marcar link ativo ──
  const page = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav a').forEach(a => {
    const href = a.getAttribute('href') || '';
    if (href === page || (page === '' && href === 'index.html')) {
      a.classList.add('ativo');
    }
  });

  // ── Scroll-triggered reveal com IntersectionObserver ──
  const revealEls = document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('visible');
        observer.unobserve(e.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  revealEls.forEach(el => observer.observe(el));

  // ── Auto-aplicar stagger em cards ──
  document.querySelectorAll('.cards, .lista-servicos, .equipe-grid, .valores-grid').forEach(container => {
    Array.from(container.children).forEach((child, i) => {
      child.classList.add('reveal');
      if (i < 4) child.classList.add(`stagger-${i + 1}`);
      observer.observe(child);
    });
  });

  // ── Animação de contagem nos stats ──
  function animateCount(el) {
    const text = el.textContent;
    const num = parseFloat(text.replace(/[^0-9.]/g, ''));
    const suffix = text.replace(/[0-9.]/g, '');
    if (isNaN(num)) return;
    let start = null;
    const duration = 1600;
    function step(ts) {
      if (!start) start = ts;
      const progress = Math.min((ts - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = (num < 10 ? (num * eased).toFixed(0) : Math.round(num * eased)) + suffix;
      if (progress < 1) requestAnimationFrame(step);
      else el.textContent = text;
    }
    requestAnimationFrame(step);
  }

  const statObs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        animateCount(e.target);
        statObs.unobserve(e.target);
      }
    });
  }, { threshold: 0.5 });
  document.querySelectorAll('.stat-num').forEach(el => statObs.observe(el));

  // ── Partículas no hero ──
  const hero = document.querySelector('.hero');
  if (hero) {
    for (let i = 0; i < 18; i++) {
      const p = document.createElement('span');
      p.className = 'hero-particle';
      p.style.cssText = `
        left: ${Math.random() * 100}%;
        top: ${Math.random() * 100}%;
        width: ${Math.random() * 4 + 2}px;
        height: ${Math.random() * 4 + 2}px;
        opacity: ${Math.random() * 0.4 + 0.1};
        animation-delay: ${Math.random() * 5}s;
        animation-duration: ${Math.random() * 4 + 4}s;
        --dx: ${(Math.random() - 0.5) * 60}px;
        --dy: ${-(Math.random() * 60 + 20)}px;
      `;
      hero.appendChild(p);
    }
  }

  // ── Efeito parallax suave no hero ──
  if (hero) {
    window.addEventListener('scroll', () => {
      const y = window.scrollY;
      const heroInner = hero.querySelector('.hero-inner');
      if (heroInner) heroInner.style.transform = `translateY(${y * 0.12}px)`;
    }, { passive: true });
  }

  // ── Hover magnético nos botões ──
  document.querySelectorAll('.botao-principal, .botao-secundario, .btn-primario').forEach(btn => {
    btn.addEventListener('mousemove', e => {
      const rect = btn.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = e.clientY - rect.top  - rect.height / 2;
      btn.style.transform = `translate(${x * 0.18}px, ${y * 0.18}px) translateY(-2px)`;
    });
    btn.addEventListener('mouseleave', () => {
      btn.style.transform = '';
    });
  });

  // ── Smooth hover nos cards: efeito 3D tilt ──
  document.querySelectorAll('.card-servico, .servico').forEach(card => {
    card.addEventListener('mousemove', e => {
      const rect = card.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width  - 0.5;
      const y = (e.clientY - rect.top)  / rect.height - 0.5;
      card.style.transform = `translateY(-8px) scale(1.02) rotateX(${-y * 6}deg) rotateY(${x * 6}deg)`;
      card.style.transition = 'transform .1s ease';
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
      card.style.transition = 'transform .35s ease, background var(--tr), box-shadow .35s ease';
    });
  });

  // ── Data mínima agendamento ──
  const inputData = document.querySelector('input[name=data]');
  if (inputData && !inputData.getAttribute('min')) {
    inputData.setAttribute('min', new Date().toISOString().split('T')[0]);
  }

  // ── Validações ──
  const formContato = document.getElementById('form-contato');
  if (formContato) {
    formContato.addEventListener('submit', e => {
      const email = formContato.querySelector('input[type=email]');
      const nome  = formContato.querySelector('input[name=nome]');
      const msg   = formContato.querySelector('textarea');
      const erros = [];
      if (nome && nome.value.trim().length < 2) erros.push('Informe seu nome.');
      if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim())) erros.push('E-mail inválido.');
      if (msg && msg.value.trim().length < 10) erros.push('Mensagem muito curta.');
      if (erros.length) { e.preventDefault(); mostrarAlerta(formContato, erros.join(' '), 'erro'); }
    });
  }

  const formCad = document.getElementById('form-cadastro');
  if (formCad) {
    formCad.addEventListener('submit', e => {
      const senha   = formCad.querySelector('input[name=senha]');
      const confirm = formCad.querySelector('input[name=senha_confirm]');
      if (senha && confirm && senha.value !== confirm.value) {
        e.preventDefault();
        mostrarAlerta(formCad, 'As senhas não coincidem.', 'erro');
        confirm.focus();
      }
    });
  }

  function mostrarAlerta(form, msg, tipo) {
    const existente = form.querySelector('.alert-js');
    if (existente) existente.remove();
    const div = document.createElement('div');
    div.className = 'alert ' + tipo + ' alert-js';
    div.textContent = msg;
    div.style.animation = 'fadeUp .3s ease both';
    form.prepend(div);
    div.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

});
