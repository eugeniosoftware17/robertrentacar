document.addEventListener('DOMContentLoaded', function () {
  var form = document.getElementById('correo-form');
  if (!form) return;
  var plantillas = JSON.parse(document.getElementById('correo-plantillas').textContent);
  var tipo = form.elements.plantilla;
  var idioma = form.elements.idioma;
  var asunto = form.elements.asunto;
  var mensaje = form.elements.mensaje;
  var anterior = { tipo: tipo.value, idioma: idioma.value };

  function ajustar() {
    var esResena = tipo.value === 'resena';
    document.getElementById('correo-ayuda').textContent = plantillas[tipo.value].ayuda;
    document.getElementById('correo-confirma').hidden = !esResena;
    document.getElementById('correo-repetir').hidden = tipo.value === 'libre';
    document.querySelectorAll('.correos-persona').forEach(function (fila) {
      var noAplica = esResena && fila.dataset.rentas === '0';
      var casilla = fila.querySelector('input');
      fila.classList.toggle('no-aplica', noAplica);
      casilla.disabled = noAplica;
      if (noAplica) casilla.checked = false;
    });
  }

  function cambiar() {
    var original = plantillas[anterior.tipo][anterior.idioma];
    var editado = asunto.value !== original.asunto ||
      mensaje.value.replace(/\r\n/g, '\n').trim() !== original.mensaje.trim();
    if (editado && !window.confirm('Se cambiará el texto que escribiste por el de la plantilla. ¿Continuar?')) {
      tipo.value = anterior.tipo;
      idioma.value = anterior.idioma;
      return;
    }
    anterior = { tipo: tipo.value, idioma: idioma.value };
    asunto.value = plantillas[tipo.value][idioma.value].asunto;
    mensaje.value = plantillas[tipo.value][idioma.value].mensaje;
    ajustar();
  }

  tipo.addEventListener('change', cambiar);
  idioma.addEventListener('change', cambiar);
  form.addEventListener('submit', function (evento) {
    if (evento.submitter && evento.submitter.hasAttribute('data-previa')) return;
    var enviar = document.getElementById('correo-enviar');
    enviar.disabled = true;
    enviar.textContent = 'Enviando…';
  });
  ajustar();
});
