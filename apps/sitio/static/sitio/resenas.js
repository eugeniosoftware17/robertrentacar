// Carrusel de reseñas: avanza solo y da la vuelta sin fin. Sin este archivo, la lista se desliza a mano.
(function () {
  const lista = document.querySelector('.sitio-resenas');
  const controles = document.querySelector('.sitio-resenas-controles');
  if (!lista || !controles || lista.scrollWidth <= lista.clientWidth) return;

  const ESPERA = 4000;
  const pausa = controles.querySelector('[data-resenas="pausa"]');
  const sinMovimiento = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let pausado = sinMovimiento;
  let encima = false;
  let aLaVista = false;
  let ultimo = Date.now();

  // Cambia el orden dejando lo que se ve en el mismo sitio. El navegador también intenta acomodarlo
  // por su cuenta (scroll-snap), por eso se mide en vez de restar un paso fijo.
  function sinSalto(reordenar) {
    const fija = lista.children[1];
    const antes = fija.getBoundingClientRect().left;
    lista.style.scrollSnapType = 'none';
    reordenar();
    lista.scrollLeft += fija.getBoundingClientRect().left - antes;
    lista.style.scrollSnapType = '';
  }

  function mover(sentido) {
    ultimo = Date.now();
    const paso = lista.children[1].offsetLeft - lista.children[0].offsetLeft;
    // En los extremos, la tarjeta del otro lado pasa a este: así nunca se acaba.
    if (sentido > 0 && lista.scrollLeft + lista.clientWidth + paso > lista.scrollWidth + 2) {
      sinSalto(() => lista.append(lista.firstElementChild));
    } else if (sentido < 0 && lista.scrollLeft < paso - 2) {
      sinSalto(() => lista.prepend(lista.lastElementChild));
    }
    lista.scrollTo({ left: lista.scrollLeft + sentido * paso, behavior: sinMovimiento ? 'auto' : 'smooth' });
  }

  function pintarPausa() {
    pausa.textContent = pausado ? '▶' : '❚❚';
    pausa.setAttribute('aria-label', pausado ? pausa.dataset.seguir : pausa.dataset.pausar);
  }

  controles.querySelector('[data-resenas="anterior"]').addEventListener('click', () => mover(-1));
  controles.querySelector('[data-resenas="siguiente"]').addEventListener('click', () => mover(1));
  pausa.addEventListener('click', () => {
    pausado = !pausado;
    ultimo = Date.now();
    pintarPausa();
  });

  // Se detiene mientras alguien lee con el ratón encima, desliza con el dedo o navega con el teclado.
  lista.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') encima = true; });
  lista.addEventListener('pointerleave', () => { encima = false; ultimo = Date.now(); });
  lista.addEventListener('touchstart', () => { ultimo = Date.now() + ESPERA; }, { passive: true });
  lista.addEventListener('touchend', () => { ultimo = Date.now() + ESPERA; }, { passive: true });
  new IntersectionObserver((e) => {
    aLaVista = e[e.length - 1].isIntersecting;
    ultimo = Date.now();
  }, { threshold: 0.3 }).observe(lista);

  setInterval(() => {
    if (pausado || encima || !aLaVista || document.hidden || lista.matches(':focus-visible, :has(:focus-visible)')) return;
    if (Date.now() - ultimo >= ESPERA) mover(1);
  }, 250);

  pintarPausa();
  lista.classList.add('es-carrusel');
  controles.hidden = false;
})();
