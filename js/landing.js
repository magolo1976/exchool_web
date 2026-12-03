(() => {
  const button = document.querySelector('.menu');
  const nav = document.getElementById('nav');
  const header = document.querySelector('.site-header');
  if (!button || !nav || !header) return;

  const mobile = window.matchMedia('(max-width: 640px)');
  const isOpen = () => button.getAttribute('aria-expanded') === 'true';
  const setOpen = (open) => {
    nav.classList.toggle('open', open);
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
  };

  header.classList.add('menu-ready');

  button.addEventListener('click', () => {
    const open = !isOpen();
    setOpen(open);
    if (open) nav.querySelector('a[href]')?.focus({ preventScroll: true });
  });

  header.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || !isOpen()) return;
    event.preventDefault();
    setOpen(false);
    button.focus({ preventScroll: true });
  });

  nav.addEventListener('click', (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey ||
        event.altKey || event.shiftKey) return;
    const target = document.getElementById(link.hash.slice(1));
    if (!target) return;
    if (isOpen()) setOpen(false);
    requestAnimationFrame(() => target.querySelector('h2[tabindex="-1"]')
      ?.focus({ preventScroll: true }));
  });

  header.addEventListener('focusout', (event) => {
    if (isOpen() && event.relatedTarget && !header.contains(event.relatedTarget)) setOpen(false);
  });

  mobile.addEventListener('change', () => {
    const focusWillBeHidden = mobile.matches && nav.contains(document.activeElement);
    setOpen(false);
    if (focusWillBeHidden) button.focus({ preventScroll: true });
  });
})();
