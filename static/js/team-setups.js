// Generate team setup page: switches save as they are flipped, and the copy button copies the form link.
document.addEventListener('change', function (e) {
  if (e.target.matches('.gen__switch')) e.target.form.submit();
});
document.addEventListener('click', function (e) {
  var b = e.target.closest('[data-copy]');
  if (!b) return;
  var note = b.parentElement.querySelector('[data-copied]');
  navigator.clipboard.writeText(b.dataset.copy).then(function () { note.textContent = 'Copied'; }, function () { note.textContent = 'Copy failed'; })
    .then(function () { setTimeout(function () { note.textContent = ''; }, 2000); });
});
