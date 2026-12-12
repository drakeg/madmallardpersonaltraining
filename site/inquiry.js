'use strict';
const form = document.getElementById('inquiry');
const result = document.getElementById('result');
const download = document.getElementById('download');
let summary = '';
// Accept only existing goal options from service-page links.
if (typeof location !== 'undefined') {
  const requested = new URLSearchParams(location.search).get('goal');
  const goal = document.getElementById('goal');
  if (requested && Array.from(goal.options).some(option => option.value === requested)) goal.value = requested;
}
document.querySelectorAll('[data-goal]').forEach(link => link.addEventListener('click', () => {
  document.getElementById('goal').value = link.dataset.goal;
  invalidate();
}));
function invalidate() {
  summary = '';
  download.hidden = true;
  result.textContent = '';
}
form.addEventListener('change', invalidate);
form.addEventListener('reset', invalidate);
form.addEventListener('submit', event => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  summary = [((typeof window !== 'undefined' && window.TrainingBrand) ? window.TrainingBrand.name : 'Mad Mallard Personal Training') + ' — consultation preparation', ...['goal','experience','equipment','schedule'].map(id => document.querySelector('label[for="'+id+'"]').textContent + ': ' + document.getElementById(id).value)].join('\n');
  result.textContent = summary + '\n\nNothing has been sent or stored by this website. Save this summary for your future consultation.';
  download.hidden = false;
});
download.addEventListener('click', () => {
  if (!summary) return;
  const url = URL.createObjectURL(new Blob([summary+'\n'], {type:'text/plain;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = ((typeof window !== 'undefined' && window.TrainingBrand) ? window.TrainingBrand.slug : 'mad-mallard') + '-training-inquiry.txt';
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
