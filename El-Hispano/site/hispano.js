/* EL HISPANO - comportamiento de la página (sin dependencias) */
(function () {
  "use strict";
  var MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

  /* ---------- Fotos que no cargan ---------- */
  document.querySelectorAll("img").forEach(function (img) {
    if (img.complete && img.naturalWidth === 0 && typeof fallo === "function") fallo(img);
  });

  /* ---------- Navegación: pestaña activa según el scroll ---------- */
  var pestanas = document.getElementById("nav-pestanas");
  var enlaces = pestanas ? Array.prototype.slice.call(pestanas.querySelectorAll("a")) : [];
  var porId = {};
  enlaces.forEach(function (a) { porId[a.getAttribute("data-sec")] = a; });

  function activar(id) {
    enlaces.forEach(function (a) {
      var on = a.getAttribute("data-sec") === id;
      a.classList.toggle("activa", on);
      if (on) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
    var a = porId[id];
    if (a && pestanas.scrollWidth > pestanas.clientWidth) {
      var objetivo = a.offsetLeft - (pestanas.clientWidth - a.offsetWidth) / 2;
      pestanas.scrollTo({ left: objetivo, behavior: "smooth" });
    }
  }

  var secciones = enlaces.map(function (a) { return document.getElementById(a.getAttribute("data-sec")); })
                         .filter(Boolean);
  function actualizar() {
    var linea = (document.getElementById("navegacion").offsetHeight || 50) + 40;
    var actual = secciones.length ? secciones[0].id : "";
    var fin = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
    if (fin) {
      actual = secciones[secciones.length - 1].id;
    } else {
      secciones.forEach(function (s) { if (s.getBoundingClientRect().top <= linea) actual = s.id; });
    }
    if (actual) activar(actual);
  }
  var pendiente = false;
  window.addEventListener("scroll", function () {
    if (pendiente) return;
    pendiente = true;
    requestAnimationFrame(function () { pendiente = false; actualizar(); });
  }, { passive: true });
  window.addEventListener("resize", actualizar);
  actualizar();

  /* ---------- Gráficos de mercados (SVG propio) ---------- */
  var nodoDatos = document.getElementById("datos-mercados");
  if (nodoDatos) {
    var datos = [];
    try { datos = JSON.parse(nodoDatos.textContent); } catch (e) { datos = []; }
    iniciarMercados(datos);
  }

  function esNum(n, dec) {
    var t = Math.abs(n).toFixed(dec).split(".");
    t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return (n < 0 ? "-" : "") + t.join(",");
  }
  function fechaMadrid(t, conHora) {
    var f = new Date(t * 1000);
    var partes = new Intl.DateTimeFormat("es-ES", {
      timeZone: "Europe/Madrid", day: "numeric", month: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false
    }).formatToParts(f);
    var o = {};
    partes.forEach(function (p) { o[p.type] = p.value; });
    var txt = o.day + " " + MESES[parseInt(o.month, 10) - 1];
    return conHora ? txt + ", " + o.hour + ":" + o.minute : txt + " " + o.year;
  }

  function iniciarMercados(datos) {
    if (!datos.length) return;
    var botones = Array.prototype.slice.call(document.querySelectorAll(".indice"));
    var contRangos = document.getElementById("g-rangos");
    var graf = document.getElementById("g-grafico");
    var seleccion = 0;
    var rango = null;
    var ORDEN = ["1D", "5D", "1M", "6M", "1A"];

    function rangosDe(d) { return ORDEN.filter(function (r) { return d.rangos[r] && d.rangos[r].length > 1; }); }

    function elegir(i) {
      seleccion = i;
      var d = datos[i];
      botones.forEach(function (b, k) { b.setAttribute("aria-pressed", k === i ? "true" : "false"); });
      document.getElementById("g-nombre").textContent = d.nombre;
      document.getElementById("g-sub").textContent = d.mercado + " · " + d.origen;
      document.getElementById("g-valor").textContent = esNum(d.valor, 2);
      var v = document.getElementById("g-var");
      if (d.cambio === null || d.pct === null) { v.className = "var neutro"; v.textContent = "sin variación disponible"; }
      else {
        var sube = d.cambio >= 0;
        v.className = "var " + (sube ? "sube" : "baja");
        v.textContent = (sube ? "▲ +" : "▼ −") + esNum(Math.abs(d.cambio), 2) + " (" + (sube ? "+" : "−") + esNum(Math.abs(d.pct), 2) + " %)";
      }
      document.getElementById("g-pie").textContent = "Último dato: " + d.actualizado_txt + " (hora de Madrid). Datos con posible retraso. Fuente: " + d.origen + ".";
      var disp = rangosDe(d);
      if (!rango || disp.indexOf(rango) < 0) rango = disp.indexOf("1M") >= 0 ? "1M" : disp[0];
      contRangos.innerHTML = "";
      disp.forEach(function (r) {
        var b = document.createElement("button");
        b.type = "button"; b.textContent = r;
        b.setAttribute("aria-pressed", r === rango ? "true" : "false");
        b.addEventListener("click", function () { rango = r; elegir(seleccion); });
        contRangos.appendChild(b);
      });
      dibujar(d.rangos[rango] || [], rango);
    }

    function dibujar(puntos, r) {
      graf.innerHTML = "";
      if (puntos.length < 2) { graf.innerHTML = '<div class="g-vacio">Sin datos para este intervalo</div>'; return; }
      var W = Math.max(graf.clientWidth, 280), H = Math.max(graf.clientHeight, 200), mi = 52, md = 12, ms = 12, mb = 28;
      var vals = puntos.map(function (p) { return p[1]; });
      var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals);
      var pad = (max - min) * 0.08 || max * 0.01;
      min -= pad; max += pad;
      var t0 = puntos[0][0], t1 = puntos[puntos.length - 1][0];
      function X(t) { return mi + (t - t0) / (t1 - t0 || 1) * (W - mi - md); }
      function Y(v) { return ms + (1 - (v - min) / (max - min)) * (H - ms - mb); }
      var sube = vals[vals.length - 1] >= vals[0];
      var color = sube ? "#0f7a3d" : "#b3261e";
      var ns = "http://www.w3.org/2000/svg";
      var svg = document.createElementNS(ns, "svg");
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      function el(n, a, txt) {
        var e = document.createElementNS(ns, n);
        for (var k in a) e.setAttribute(k, a[k]);
        if (txt != null) e.textContent = txt;
        svg.appendChild(e); return e;
      }
      var dec = (max - min) < 5 ? 2 : (max - min) < 50 ? 1 : 0;
      for (var i = 0; i <= 4; i++) {
        var v = min + (max - min) * i / 4, y = Y(v);
        el("line", { x1: mi, x2: W - md, y1: y, y2: y, "class": "rejilla" });
        el("text", { x: mi - 6, y: y + 4, "text-anchor": "end", "class": "eje" }, esNum(v, dec));
      }
      var nEt = W < 480 ? 2 : 3;
      for (var j = 0; j <= nEt; j++) {
        var t = t0 + (t1 - t0) * j / nEt;
        var txt = fechaMadrid(t, r === "1D" || r === "5D");
        if (r === "1D") txt = txt.split(", ")[1] || txt;
        else if (r === "1M" || r === "6M") txt = txt.replace(/ \d{4}$/, "");
        el("text", { x: X(t), y: H - 8, "text-anchor": j === 0 ? "start" : j === nEt ? "end" : "middle", "class": "eje" }, txt);
      }
      var d = puntos.map(function (p, k) { return (k ? "L" : "M") + X(p[0]).toFixed(1) + " " + Y(p[1]).toFixed(1); }).join("");
      var defs = el("defs", {});
      var grad = document.createElementNS(ns, "linearGradient");
      grad.setAttribute("id", "relleno"); grad.setAttribute("x1", "0"); grad.setAttribute("x2", "0"); grad.setAttribute("y1", "0"); grad.setAttribute("y2", "1");
      grad.innerHTML = '<stop offset="0" stop-color="' + color + '" stop-opacity=".22"/><stop offset="1" stop-color="' + color + '" stop-opacity="0"/>';
      defs.appendChild(grad);
      el("path", { d: d + "L" + X(t1).toFixed(1) + " " + (H - mb) + "L" + X(t0).toFixed(1) + " " + (H - mb) + "Z", fill: "url(#relleno)" });
      el("path", { d: d, "class": "linea", stroke: color });
      var guia = el("line", { y1: ms, y2: H - mb, "class": "guia", visibility: "hidden" });
      var punto = el("circle", { r: 5, fill: color, "class": "punto", visibility: "hidden" });
      graf.appendChild(svg);
      var tip = document.createElement("div");
      tip.className = "g-tip"; tip.hidden = true;
      graf.appendChild(tip);

      function mover(ev) {
        var caja = svg.getBoundingClientRect();
        var cx = (ev.touches ? ev.touches[0].clientX : ev.clientX) - caja.left;
        var t = t0 + ((cx / caja.width) * W - mi) / (W - mi - md) * (t1 - t0);
        var mejor = 0, dist = Infinity;
        puntos.forEach(function (p, k) { var dd = Math.abs(p[0] - t); if (dd < dist) { dist = dd; mejor = k; } });
        var p = puntos[mejor], px = X(p[0]), py = Y(p[1]);
        guia.setAttribute("x1", px); guia.setAttribute("x2", px); guia.setAttribute("visibility", "visible");
        punto.setAttribute("cx", px); punto.setAttribute("cy", py); punto.setAttribute("visibility", "visible");
        tip.hidden = false;
        tip.textContent = esNum(p[1], 2) + " · " + fechaMadrid(p[0], r === "1D" || r === "5D");
        tip.style.left = Math.min(Math.max(px / W * caja.width, 70), caja.width - 70) + "px";
        tip.style.top = (py / H * caja.height) + "px";
      }
      function ocultar() { guia.setAttribute("visibility", "hidden"); punto.setAttribute("visibility", "hidden"); tip.hidden = true; }
      svg.addEventListener("mousemove", mover);
      svg.addEventListener("mouseleave", ocultar);
      svg.addEventListener("touchstart", mover, { passive: true });
      svg.addEventListener("touchmove", mover, { passive: true });
      svg.addEventListener("touchend", ocultar);
    }

    botones.forEach(function (b, i) { b.addEventListener("click", function () { elegir(i); }); });
    elegir(0);
    var anchoPrev = graf.clientWidth;
    window.addEventListener("resize", function () { if (graf.clientWidth !== anchoPrev) { anchoPrev = graf.clientWidth; elegir(seleccion); } });
  }

  /* ---------- Aplicación instalable (PWA) ---------- */
  var btn = document.getElementById("btn-instalar");
  var evento = null;
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    evento = e;
    if (btn) btn.hidden = false;
  });
  if (btn) btn.addEventListener("click", function () {
    if (!evento) return;
    evento.prompt();
    evento.userChoice.finally(function () { evento = null; btn.hidden = true; });
  });
  window.addEventListener("appinstalled", function () { if (btn) btn.hidden = true; });

  if ("serviceWorker" in navigator && location.protocol !== "file:") {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("service-worker.js").catch(function (e) {
        console.warn("No se pudo registrar el modo aplicación:", e);
      });
    });
  }
})();
