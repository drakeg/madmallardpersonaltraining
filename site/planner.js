'use strict';
const planner = document.getElementById('planner');
const output = document.getElementById('planner-result');
const sessions = document.getElementById('sessions');
const minutes = document.getElementById('minutes');
const clear = () => { output.textContent = ''; };
planner.addEventListener('change', clear);
planner.addEventListener('reset', clear);
planner.addEventListener('submit', event => {
  event.preventDefault();
  if (!planner.reportValidity()) return;
  const count = Number(sessions.value);
  const duration = Number(minutes.value);
  if (![1,2,3,4,5,6,7].includes(count) || ![15,20,30,45,60,90].includes(duration)) {
    output.textContent = 'Choose valid session and duration options.';
    return;
  }
  const total = count * duration;
  const hours = Math.floor(total / 60);
  const remainder = total % 60;
  output.textContent = total + ' minutes per week\n' + hours + ' h ' + remainder + ' min reserved for training.';
});
