// Publications page: search box + Type and Date filters (also reads ?type=journal from the URL).
(function () {
  var items = Array.prototype.slice.call(document.querySelectorAll('.pub-item'));
  var search = document.getElementById('pub-search');
  var typeSel = document.getElementById('pub-type');
  var yearSel = document.getElementById('pub-year');
  var empty = document.getElementById('pub-empty');

  var q = new URLSearchParams(window.location.search).get('type');
  if (q) typeSel.value = q;

  function apply() {
    var text = search.value.trim().toLowerCase(), shown = 0;
    items.forEach(function (el) {
      var ok = (!text || el.dataset.text.indexOf(text) !== -1) &&
               (!typeSel.value || el.dataset.type === typeSel.value) &&
               (!yearSel.value || el.dataset.year === yearSel.value);
      el.hidden = !ok;
      if (ok) shown++;
    });
    empty.hidden = shown > 0;
  }
  search.addEventListener('input', apply);
  typeSel.addEventListener('change', apply);
  yearSel.addEventListener('change', apply);
  apply();
})();
