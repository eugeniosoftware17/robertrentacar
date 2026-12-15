(function () {
  var box = document.getElementById('calendarioReserva');
  if (!box) return;

  var ocupadas = new Set(JSON.parse(box.dataset.ocupadas || '[]'));
  var mantenimiento = new Set(JSON.parse(box.dataset.mantenimiento || '[]'));
  var reservarBase = box.dataset.reservarUrl;
  var minDate = box.dataset.min;

  var inpInicio = document.getElementById('fechaInicio');
  var inpFin = document.getElementById('fechaFin');
  var totalEl = document.getElementById('totalEstimado');
  var btn = document.getElementById('btnReservar');
  var calGrid = document.getElementById('sitio-cal-grid');
  var calTitulo = document.getElementById('sitio-cal-titulo');
  var btnPrev = document.getElementById('sitio-cal-prev');
  var btnNext = document.getElementById('sitio-cal-next');

  // Textos e idioma vienen de la página (data-* y <html lang>).
  var idioma = document.documentElement.lang || 'es-DO';
  var textos = box.dataset;

  function nombreMes(mes) {
    var nombre = new Intl.DateTimeFormat(idioma, { month: 'long' }).format(new Date(2024, mes - 1, 1));
    return nombre.charAt(0).toUpperCase() + nombre.slice(1);
  }

  var calAnio, calMes;

  function parseDate(str) {
    if (!str) return null;
    var p = str.split('-');
    return new Date(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10));
  }

  function iso(d) {
    var m = String(d.getMonth() + 1).padStart(2, '0');
    var day = String(d.getDate()).padStart(2, '0');
    return d.getFullYear() + '-' + m + '-' + day;
  }

  function isoDesdePartes(anio, mes, dia) {
    return anio + '-' + String(mes).padStart(2, '0') + '-' + String(dia).padStart(2, '0');
  }

  function diasEnMes(anio, mes) {
    return new Date(anio, mes, 0).getDate();
  }

  function primerDiaSemana(anio, mes) {
    var d = new Date(anio, mes - 1, 1).getDay();
    return d === 0 ? 6 : d - 1;
  }

  function diaBloqueado(str) {
    return ocupadas.has(str) || mantenimiento.has(str);
  }

  function rangoSeleccionado(fi, ff) {
    var dias = [];
    if (!fi || !ff) return dias;
    var d1 = parseDate(fi);
    var d2 = parseDate(ff);
    if (!d1 || !d2 || d2 < d1) return dias;
    var cur = new Date(d1);
    while (cur <= d2) {
      dias.push(iso(cur));
      cur.setDate(cur.getDate() + 1);
    }
    return dias;
  }

  function rangoValido(inicio, fin) {
    if (!inicio || !fin || fin < inicio) return false;
    var d = new Date(inicio);
    while (d <= fin) {
      if (diaBloqueado(iso(d))) return false;
      d.setDate(d.getDate() + 1);
    }
    return true;
  }

  function diasEntre(inicio, fin) {
    return Math.floor((fin - inicio) / 86400000) + 1;
  }

  function renderCalendario() {
    if (!calGrid) return;
    calTitulo.textContent = nombreMes(calMes) + ' ' + calAnio;

    var seleccion = rangoSeleccionado(inpInicio.value, inpFin.value);
    var hoy = iso(new Date());
    var totalDias = diasEnMes(calAnio, calMes);
    var offset = primerDiaSemana(calAnio, calMes);
    var html = '';

    for (var i = 0; i < offset; i++) {
      html += '<div class="sitio-cal-dia vacio"></div>';
    }

    for (var dia = 1; dia <= totalDias; dia++) {
      var fecha = isoDesdePartes(calAnio, calMes, dia);
      var clases = ['sitio-cal-dia'];
      var bloqueado = diaBloqueado(fecha);

      if (bloqueado) clases.push('ocupado');
      if (seleccion.indexOf(fecha) !== -1) clases.push('seleccion');
      if (fecha === hoy) clases.push('hoy');
      if (minDate && fecha < minDate) clases.push('pasado');

      var titulo = bloqueado ? textos.ocupado : textos.libre;
      html += '<button type="button" class="' + clases.join(' ') + '" data-fecha="' + fecha + '" title="' + titulo + '"';
      if (bloqueado || (minDate && fecha < minDate)) html += ' disabled';
      html += '>' + dia + '</button>';
    }

    calGrid.innerHTML = html;
  }

  function sincronizarMes() {
    var ref = inpInicio.value || inpFin.value;
    if (ref) {
      var p = ref.split('-');
      calAnio = parseInt(p[0], 10);
      calMes = parseInt(p[1], 10);
    } else {
      var hoy = new Date();
      calAnio = hoy.getFullYear();
      calMes = hoy.getMonth() + 1;
    }
  }

  function actualizar() {
    var di = parseDate(inpInicio.value);
    var df = parseDate(inpFin.value);
    renderCalendario();

    if (!di || !df) {
      totalEl.textContent = textos.elige;
      btn.classList.add('sitio-btn--disabled');
      btn.href = '#';
      return;
    }
    if (!rangoValido(di, df)) {
      totalEl.textContent = textos.noValido;
      btn.classList.add('sitio-btn--disabled');
      btn.href = '#';
      return;
    }
    var dias = diasEntre(di, df);
    var tarifa = parseFloat(window.SITIO_TARIFA_DIA) || 0;
    totalEl.textContent = textos.total
      .replace('{n}', dias)
      .replace('{total}', (dias * tarifa).toLocaleString(idioma));
    btn.classList.remove('sitio-btn--disabled');
    btn.href =
      reservarBase +
      '?desde=' +
      encodeURIComponent(inpInicio.value) +
      '&hasta=' +
      encodeURIComponent(inpFin.value);
  }

  var esperandoFin = false;

  function seleccionarFecha(fecha) {
    if (diaBloqueado(fecha) || (minDate && fecha < minDate)) return;

    if (!esperandoFin || fecha < inpInicio.value) {
      // 1er clic (o clic antes del inicio, o 3er clic tras un rango completo):
      // reinicia la seleccion desde esta fecha.
      inpInicio.value = fecha;
      inpFin.value = '';
      esperandoFin = true;
    } else {
      // 2do clic: fija el fin.
      inpFin.value = fecha;
      esperandoFin = false;
    }
    sincronizarMes();
    actualizar();
  }

  [inpInicio, inpFin].forEach(function (el) {
    el.addEventListener('change', function () {
      sincronizarMes();
      actualizar();
    });
  });

  if (minDate) {
    inpInicio.min = minDate;
    inpFin.min = minDate;
  }

  if (btnPrev) {
    btnPrev.addEventListener('click', function () {
      if (calMes === 1) { calAnio -= 1; calMes = 12; }
      else calMes -= 1;
      renderCalendario();
    });
  }

  if (btnNext) {
    btnNext.addEventListener('click', function () {
      if (calMes === 12) { calAnio += 1; calMes = 1; }
      else calMes += 1;
      renderCalendario();
    });
  }

  if (calGrid) {
    calGrid.addEventListener('click', function (e) {
      var celda = e.target.closest('[data-fecha]');
      if (!celda || celda.disabled) return;
      seleccionarFecha(celda.getAttribute('data-fecha'));
    });
  }

  var params = new URLSearchParams(window.location.search);
  if (params.get('desde')) inpInicio.value = params.get('desde');
  if (params.get('hasta')) inpFin.value = params.get('hasta');

  sincronizarMes();
  actualizar();

  document.querySelectorAll('.sitio-galeria-thumb').forEach(function (thumb) {
    thumb.addEventListener('click', function () {
      var main = document.getElementById('galeriaMain');
      if (main) main.src = thumb.dataset.src;
      document.querySelectorAll('.sitio-galeria-thumb').forEach(function (t) {
        t.classList.remove('is-active');
      });
      thumb.classList.add('is-active');
    });
  });
})();

// Botón «Compartir» de la ficha.
(function () {
  var caja = document.querySelector('.sitio-compartir');
  if (!caja) return;
  var boton = caja.querySelector('summary');

  document.addEventListener('click', function (e) {
    if (!caja.contains(e.target)) caja.open = false;
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && caja.open) {
      caja.open = false;
      boton.focus();
    }
  });
  caja.querySelectorAll('a').forEach(function (a) {
    a.addEventListener('click', function () { caja.open = false; });
  });

  var copiar = caja.querySelector('[data-copiar]');
  var etiqueta = copiar.querySelector('span');
  var original = etiqueta.textContent;
  var temporizador;

  function copiarManual() {
    // Navegadores sin navigator.clipboard (por ejemplo, dentro de algunas apps).
    var campo = document.createElement('textarea');
    campo.value = caja.dataset.url;
    campo.style.position = 'fixed';
    campo.style.opacity = '0';
    caja.appendChild(campo);
    campo.select();
    var ok = document.execCommand('copy');
    campo.remove();
    if (!ok) throw new Error('No se pudo copiar');
  }

  copiar.addEventListener('click', function () {
    var intento = navigator.clipboard
      ? navigator.clipboard.writeText(caja.dataset.url).catch(copiarManual)
      : new Promise(function (resolver) { copiarManual(); resolver(); });
    intento.then(function () {
      etiqueta.textContent = copiar.dataset.copiado;
    }, function () {
      etiqueta.textContent = caja.dataset.url;
    }).then(function () {
      clearTimeout(temporizador);
      temporizador = setTimeout(function () { etiqueta.textContent = original; }, 2500);
    });
  });

  var nativo = caja.querySelector('[data-nativo]');
  if (navigator.share) {
    nativo.hidden = false;
    nativo.addEventListener('click', function () {
      caja.open = false;
      navigator.share({
        title: caja.dataset.titulo,
        text: caja.dataset.texto,
        url: caja.dataset.url,
      }).catch(function () { /* la persona canceló */ });
    });
  }
})();
