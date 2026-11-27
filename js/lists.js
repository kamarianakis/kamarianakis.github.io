// Students and Teaching pages: search + dropdown filters over the <li> items.
// Each block only runs on the page that has its container element.
if (document.getElementById('students-content')) {
(function () {
  var root = document.getElementById('students-content');
  var search = document.getElementById('students-search');
  var typeSel = document.getElementById('students-type');
  var yearSel = document.getElementById('students-year');
  var empty = document.getElementById('students-empty');

  // Group each "## <Type> Theses" heading with the list that follows it.
  var groups = [];
  Array.prototype.forEach.call(root.querySelectorAll('h2'), function (h) {
    var m = h.textContent.match(/PhD|MSc|BSc/);
    var list = h.nextElementSibling;
    if (!m || !list || list.tagName !== 'UL') return;
    var items = Array.prototype.map.call(list.querySelectorAll('li'), function (li) {
      var y = li.textContent.match(/[\s,]((?:19|20)\d\d)\s*$/);
      return { el: li, text: li.textContent.toLowerCase(), year: y ? y[1] : 'ongoing' };
    });
    groups.push({ heading: h, list: list, type: m[0], items: items });
  });

  // Year options, newest first, "Ongoing" last.
  var years = {};
  groups.forEach(function (g) { g.items.forEach(function (i) { years[i.year] = true; }); });
  Object.keys(years).sort().reverse().forEach(function (y) {
    if (y === 'ongoing') return;
    yearSel.add(new Option(y, y));
  });
  if (years.ongoing) yearSel.add(new Option('Ongoing', 'ongoing'));

  function apply() {
    var q = search.value.trim().toLowerCase();
    var any = false;
    groups.forEach(function (g) {
      var shown = 0;
      g.items.forEach(function (i) {
        var ok = (!q || i.text.indexOf(q) !== -1) &&
                 (!typeSel.value || g.type === typeSel.value) &&
                 (!yearSel.value || i.year === yearSel.value);
        i.el.hidden = !ok;
        if (ok) shown++;
      });
      g.heading.hidden = g.list.hidden = shown === 0;
      if (shown) any = true;
    });
    empty.hidden = any;
  }

  search.addEventListener('input', apply);
  typeSel.addEventListener('change', apply);
  yearSel.addEventListener('change', apply);
})();
}
if (document.getElementById('teaching-content')) {
(function () {
  var root = document.getElementById('teaching-content');

  // Course lists: every item carries an academic year such as "2024-2025".
  var groups = [];
  Array.prototype.forEach.call(root.querySelectorAll('h2'), function (h) {
    var list = h.nextElementSibling;
    if (!list || list.tagName !== 'UL') return;
    var items = Array.prototype.map.call(list.querySelectorAll('li'), function (li) {
      var t = li.textContent;
      var y = t.match(/\d{4}-\d{4}/);
      if (!y) return null;
      return {
        el: li,
        text: t.toLowerCase(),
        year: y[0],
        level: /undergraduate/.test(t) ? 'undergraduate' : (/graduate/.test(t) ? 'graduate' : ''),
        inst: /TUC-ECE/.test(t) ? 'TUC-ECE' : (/UoC-CSD/.test(t) ? 'UoC-CSD' : '')
      };
    });
    if (items.length && items.every(Boolean)) groups.push({ heading: h, list: list, items: items });
  });
  if (!groups.length) return;

  // Build the filter bar above the first section.
  var bar = document.createElement('div');
  bar.className = 'filters';
  bar.innerHTML =
    '<input type="search" id="t-search" placeholder="Search..." autocomplete="off" spellcheck="false">' +
    '<select id="t-year"><option value="">Year</option></select>' +
    '<select id="t-level"><option value="">Level</option><option value="undergraduate">Undergraduate</option><option value="graduate">Graduate</option></select>' +
    '<select id="t-inst"><option value="">University</option><option value="TUC-ECE">TUC-ECE</option><option value="UoC-CSD">UoC-CSD</option></select>';
  groups[0].heading.parentNode.insertBefore(bar, groups[0].heading);
  var empty = document.createElement('p');
  empty.className = 'muted';
  empty.hidden = true;
  empty.textContent = 'No courses match the filters.';
  groups[groups.length - 1].list.parentNode.insertBefore(empty, groups[groups.length - 1].list.nextSibling);

  var search = bar.querySelector('#t-search'), yearSel = bar.querySelector('#t-year'),
      levelSel = bar.querySelector('#t-level'), instSel = bar.querySelector('#t-inst');

  var years = {};
  groups.forEach(function (g) { g.items.forEach(function (i) { years[i.year] = true; }); });
  Object.keys(years).sort().reverse().forEach(function (y) { yearSel.add(new Option(y, y)); });

  function apply() {
    var q = search.value.trim().toLowerCase(), any = false;
    groups.forEach(function (g) {
      var shown = 0;
      g.items.forEach(function (i) {
        var ok = (!q || i.text.indexOf(q) !== -1) &&
                 (!yearSel.value || i.year === yearSel.value) &&
                 (!levelSel.value || i.level === levelSel.value) &&
                 (!instSel.value || i.inst === instSel.value);
        i.el.hidden = !ok;
        if (ok) shown++;
      });
      g.heading.hidden = g.list.hidden = shown === 0;
      if (shown) any = true;
    });
    empty.hidden = any;
  }
  search.addEventListener('input', apply);
  [yearSel, levelSel, instSel].forEach(function (s) { s.addEventListener('change', apply); });
})();
}
