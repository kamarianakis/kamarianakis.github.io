// Shared behaviour: mobile menu, e-mail de-obfuscation, "Cite" dialog, nav highlight on the home page.
(function () {
  // Mobile menu
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav-links');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
    });
    nav.addEventListener('click', function (ev) {
      if (ev.target.tagName === 'A') nav.classList.remove('open');
    });
  }

  // E-mail address assembled in the browser (keeps it away from simple scrapers)
  Array.prototype.forEach.call(document.querySelectorAll('.cryptedmail'), function (a) {
    var addr = a.dataset.name + '@' + a.dataset.domain + '.' + a.dataset.tld;
    a.textContent = addr;
    a.addEventListener('click', function (ev) { ev.preventDefault(); window.location.href = 'mailto:' + addr; });
  });

  // Cite dialog: shows the publication's cite.bib
  var dialog = document.getElementById('cite-dialog');
  if (dialog) {
    var text = document.getElementById('cite-text');
    var copy = document.getElementById('cite-copy');
    var download = document.getElementById('cite-download');
    document.addEventListener('click', function (ev) {
      var link = ev.target.closest('.js-cite');
      if (!link) return;
      ev.preventDefault();
      text.textContent = 'Loading…';
      dialog.showModal();
      fetch(link.dataset.bib).then(function (r) { return r.text(); }).then(function (bib) {
        text.textContent = bib.trim();
        download.href = 'data:text/plain;charset=utf-8,' + encodeURIComponent(bib);
      }).catch(function () { text.textContent = 'Could not load the citation.'; });
    });
    copy.addEventListener('click', function () {
      if (navigator.clipboard) navigator.clipboard.writeText(text.textContent);
      copy.textContent = 'Copied';
      setTimeout(function () { copy.textContent = 'Copy'; }, 1500);
    });
    dialog.querySelector('.cite-close').addEventListener('click', function () { dialog.close(); });
    dialog.addEventListener('click', function (ev) { if (ev.target === dialog) dialog.close(); });
  }

  // Home page: highlight the nav entry of the section being viewed
  var sections = document.querySelectorAll('section.home-section');
  if (sections.length) {
    var links = {};
    Array.prototype.forEach.call(document.querySelectorAll('#nav-links a'), function (a) {
      var m = a.getAttribute('href').match(/^\/#(.+)$/);
      if (m) links[m[1]] = a;
    });
    var update = function () {
      var current = null, y = window.scrollY + 120;
      Array.prototype.forEach.call(sections, function (s) { if (s.offsetTop <= y) current = s.id; });
      Object.keys(links).forEach(function (id) { links[id].classList.toggle('active', id === current); });
    };
    window.addEventListener('scroll', update, { passive: true });
    update();
  }
})();
