/* Manorath Enterprises: contact details, the full-screen menu and the enquiry form. */
(function () {
  'use strict';

  /* ── fill these in: they appear in the menu, the contact section, the form and the WhatsApp button ── */
  var CONTACT = {
    phone: '',      // e.g. '+91 98765 43210'
    email: '',      // where the enquiry form sends to
    whatsapp: '',   // number with country code, digits only, e.g. '919876543210'
    address: ''     // office address
  };

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (v) { return String(v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  // contact lines: show what is filled in, hide the rest (and the whole list if nothing is)
  $$('[data-contact]').forEach(function (dd) {
    var key = dd.dataset.contact, v = CONTACT[key];
    if (!v) { dd.parentNode.hidden = true; return; }
    if (key === 'phone') dd.innerHTML = '<a href="tel:' + v.replace(/[^\d+]/g, '') + '">' + esc(v) + '</a>';
    else if (key === 'email') dd.innerHTML = '<a href="mailto:' + esc(v) + '">' + esc(v) + '</a>';
    else dd.textContent = v;
  });
  $$('.menu__lines, .enq__lines').forEach(function (dl) { if (!$('div:not([hidden])', dl)) dl.hidden = true; });
  var wa = $('[data-whatsapp]');
  if (wa && CONTACT.whatsapp) { wa.href = 'https://wa.me/' + CONTACT.whatsapp; wa.target = '_blank'; wa.rel = 'noopener'; wa.hidden = false; }

  var header = $('[data-header]');
  var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 30); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ── full-screen menu ── */
  var menuBtn = $('[data-menu]'), menu = $('[data-menu-panel]'), menuLabel = $('[data-menu-label]');
  var photos = $$('.menu__photos i');
  function setMenu(on) {
    if (on === (menuBtn.getAttribute('aria-expanded') === 'true')) return;
    menuBtn.setAttribute('aria-expanded', String(on)); menuLabel.textContent = on ? 'Close' : 'Menu';
    document.documentElement.classList.toggle('menu-open', on);
    if (on) { menu.hidden = false; void menu.offsetWidth; menu.classList.add('is-open'); photos[0].classList.add('is-on'); }
    else { menu.classList.remove('is-open'); setTimeout(function () { if (!menu.classList.contains('is-open')) menu.hidden = true; }, 700); }
  }
  menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
  $$('.menu__links a').forEach(function (a) {
    a.addEventListener('mouseenter', function () { photos.forEach(function (p, i) { p.classList.toggle('is-on', i === +a.dataset.photo); }); });
    a.addEventListener('click', function () { setMenu(false); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });

  /* ── the enquiry form: opens the visitor's email app (or WhatsApp if no email is set) ── */
  var form = $('[data-quote]'), note = $('[data-note]', form);
  if (!CONTACT.email && CONTACT.whatsapp) note.textContent = 'Sending opens WhatsApp with this filled in.';
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var ok = true;
    $$('[required]', form).forEach(function (i) {
      var bad = !i.value.trim(); i.closest('.field').classList.toggle('is-invalid', bad); if (bad) ok = false;
    });
    if (!ok) { note.textContent = 'Please fill in the fields marked *.'; return; }
    var f = form.elements;
    var body = ['Name: ' + f.name.value, f.company.value && 'Company: ' + f.company.value, 'Phone: ' + f.phone.value,
      f.email.value && 'Email: ' + f.email.value, f.product.value && 'Portfolio: ' + f.product.value,
      f.location.value && 'Delivery location: ' + f.location.value, '', f.message.value].filter(function (l) { return l !== false; }).join('\n');
    if (CONTACT.email) {
      location.href = 'mailto:' + CONTACT.email + '?subject=' + encodeURIComponent('Enquiry · ' + (f.company.value || f.name.value)) + '&body=' + encodeURIComponent(body);
      note.textContent = 'Your email app should open with this filled in.';
    } else if (CONTACT.whatsapp) {
      window.open('https://wa.me/' + CONTACT.whatsapp + '?text=' + encodeURIComponent('Enquiry\n' + body), '_blank', 'noopener');
    } else {
      note.textContent = 'Our contact details are being added. Please check back soon.';
    }
  });
  form.addEventListener('input', function (e) { var fl = e.target.closest('.field'); if (fl) fl.classList.remove('is-invalid'); });

  $$('[data-year]').forEach(function (y) { y.textContent = new Date().getFullYear(); });
})();
