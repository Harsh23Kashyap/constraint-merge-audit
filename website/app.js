'use strict';
const $ = selector => document.querySelector(selector);
let data, selected, arm = 'fragment', stage = 0, timer, lastCheck;
const storageKey = 'after-the-merge-notes-v1';
let notes = {};
try { notes = JSON.parse(localStorage.getItem(storageKey) || '{}'); } catch { notes = {}; }
function missing(words, text) {
  const tokens = new Set((text.toLowerCase().match(/[a-z0-9_]+/g) || []));
  return words.filter(word => !tokens.has(word.toLowerCase()));
}
function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}
function download(filename, value) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2)], {type:'application/json'}));
  const anchor = node('a'); anchor.href = url; anchor.download = filename; anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function stop() { clearInterval(timer); timer = undefined; $('#play').textContent = 'Play stages'; }
function outcome() { return data.outcomes.find(row => row.case === selected && row.arm === arm); }
function saveNotes() {
  if (!selected) return;
  notes[selected] = $('#notes').value;
  try { localStorage.setItem(storageKey, JSON.stringify(notes)); $('#note-status').textContent = 'Notes saved in this browser.'; }
  catch { $('#note-status').textContent = 'Browser storage is unavailable. Export this case to keep your notes.'; }
}
function renderStage() {
  const restoreStageFocus = $('#stages').contains(document.activeElement);
  const row = outcome(), refs = row.calls, call = data.calls.find(value => value.call === refs[stage]);
  const absent = missing(row.keywords, call.response);
  $('#stages').replaceChildren(...refs.map((id,index) => {
    const button = node('button', index === 0 ? 'Initial' : (index % 2 ? `Patch ${Math.ceil(index / 2)}` : `Merge ${index / 2}`));
    button.type = 'button'; button.setAttribute('aria-pressed', String(stage === index));
    button.onclick = () => { stop(); stage = index; renderStage(); }; return button;
  }));
  if (restoreStageFocus) $('#stages').children[stage].focus();
  $('#required-words').replaceChildren(...row.keywords.map(word => node('span', word, 'word' + (absent.includes(word) ? ' missing' : ''))));
  $('#stage-meta').textContent = `Saved ${call.stage.replaceAll('_',' ')} response · ${call.output_tokens} generated tokens${call.hit_token_cap ? ' · token limit reached' : ''}`;
  const response = $('#response'); response.replaceChildren();
  const pattern = new RegExp('\\b(' + row.keywords.join('|') + ')\\b','gi');
  let start = 0;
  for (const match of call.response.matchAll(pattern)) {
    response.append(document.createTextNode(call.response.slice(start,match.index)), node('mark',match[0])); start = match.index + match[0].length;
  }
  response.append(document.createTextNode(call.response.slice(start)));
  const verdict = $('#verdict'); verdict.classList.toggle('bad', absent.length > 0);
  const isFinal = stage === refs.length - 1;
  verdict.textContent = `${row.keywords.length - absent.length}/${row.keywords.length} words in this text. ` + (absent.length ? `Missing: ${absent.join(', ')}.` : 'All required words present.') + (isFinal ? ` Final ledger: ${row.ledger_complete ? 'complete' : 'incomplete'}.` : '');
  $('#call-details').textContent = `Prompt:\n${call.prompt}\n\nInput tokens: ${call.input_tokens}\nGenerated tokens: ${call.output_tokens}\nRecorded generation time: ${call.elapsed_seconds.toFixed(2)} seconds\n\nMerge transitions:\n${JSON.stringify(row.transitions,null,2)}`;
}
function renderCase() {
  stop(); const row = outcome();
  $('#case-family').textContent = row.family === 'simple' ? 'Ordinary words' : 'Compound words';
  $('#case-title').textContent = selected.replace('-', ' / ');
  $('#notes').value = notes[selected] || ''; $('#note-status').textContent = '';
  for (const button of $('#case-list').children) button.setAttribute('aria-pressed', String(button.dataset.case === selected));
  stage = Math.min(stage, row.calls.length - 1); renderStage();
  const url = new URL(location.href); url.searchParams.set('case', selected); history.replaceState(null,'',url);
}
function renderList() {
  const family = $('input[name="family"]:checked').value;
  const cases = data.cases.filter(value => family === 'all' || value.family === family);
  if (!cases.some(value => value.id === selected)) { selected = cases[0].id; stage = 0; }
  $('#case-count').textContent = `${cases.length} saved cases`;
  $('#case-list').replaceChildren(...cases.map(value => {
    const button = node('button', value.id.replace('-',' / ')); button.dataset.case = value.id; button.type = 'button';
    button.onclick = () => { selected = value.id; stage = 0; renderCase(); }; return button;
  }));
  renderCase();
}
function renderSummary() {
  const summary = data.summary;
  $('#finding').textContent = summary.headline;
  $('#bars').replaceChildren(...['fragment','final_text'].map(policy => {
    const row = node('div',undefined,'bar-row'), count = summary[policy].success;
    row.append(node('span',policy === 'fragment' ? 'Fragment ledger' : 'Final-text ledger'));
    const track = node('div',undefined,'bar-track'), bar = node('div',undefined,'bar-value'); bar.style.width = `${count / summary.cases * 100}%`;track.append(bar);
    track.setAttribute('role','img'); track.setAttribute('aria-label',`${count} of ${summary.cases} complete paragraphs`);
    row.append(track,node('span',`${count}/${summary.cases}`,'bar-label')); return row;
  }));
  $('#interval').textContent = `Paired difference: ${summary.difference_pp.toFixed(1)} percentage points; descriptive 95% bootstrap interval ${summary.ci_pp[0].toFixed(1)} to ${summary.ci_pp[1].toFixed(1)} points. Every pair tied, so this interval collapses to zero; it does not establish equivalence beyond these cases.`;
  $('#cost-comparison').textContent = `Actual cost: ${summary.fragment.logical_calls} vs ${summary.final_text.logical_calls} logical calls, and ${summary.fragment.generated_tokens.toLocaleString()} vs ${summary.final_text.generated_tokens.toLocaleString()} generated tokens (fragment vs final-text).`;
  $('#false-completion').textContent = `False completion: ${summary.fragment.false_completion}/${summary.cases} fragment-ledger cases; ${summary.final_text.false_completion}/${summary.cases} final-text-ledger cases. Exact lexical checks do not rate writing quality.`;
}
async function load() {
  $('#load-state').hidden = false; $('#load-state').textContent = 'Loading the saved run…'; $('#retry').hidden = true;
  try {
    const response = await fetch('data.json', {cache:'no-store'}); if (!response.ok) throw new Error(`HTTP ${response.status}`);
    data = await response.json();
    if (data.cases.length !== 24 || data.outcomes.length !== 48 || !data.summary) throw new Error('Incomplete saved study');
    const requested = new URL(location.href).searchParams.get('case'); selected = data.cases.some(row => row.id === requested) ? requested : data.cases[0].id;
    renderSummary(); renderList(); $('#load-state').hidden = true; $('#results').hidden = false;
  } catch (error) { $('#load-state').textContent = `The saved run could not be loaded (${error.message}). Retry, or open the repository for the evidence.`; $('#retry').hidden = false; }
}
$('#retry').onclick = load;
for (const radio of document.querySelectorAll('input[name="family"]')) radio.onchange = renderList;
for (const radio of document.querySelectorAll('input[name="arm"]')) radio.onchange = () => { arm = radio.value; stage = 0; renderCase(); };
$('#notes').oninput = saveNotes;
$('#export-case').onclick = () => download(`after-the-merge-${selected}.json`, {schema:'after-the-merge-review-v1',case:outcome(),calls:outcome().calls.map(id => data.calls.find(row => row.call === id)),notes:$('#notes').value,protocol:data.protocol});
$('#play').onclick = () => {
  if (timer) { stop(); return; }
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { stage = (stage + 1) % outcome().calls.length; renderStage(); return; }
  stage = 0; renderStage(); $('#play').textContent = 'Pause';
  timer = setInterval(() => { if (stage >= outcome().calls.length - 1) { stop(); return; } stage++; renderStage(); }, 2000);
};
document.addEventListener('visibilitychange',() => { if (document.hidden) stop(); });
$('#check-form').onsubmit = event => {
  event.preventDefault();
  const words = [...new Set($('#keywords').value.split(/[,\n]/).map(value => value.trim().toLowerCase()).filter(Boolean))];
  if (!words.length || words.length > 100 || words.some(word => !/^[a-z]+$/.test(word))) {
    $('#check-result').textContent = 'Enter 1–100 English words, using letters only. Put each word on a separate line or separate them with commas.'; lastCheck = undefined; $('#export-check').disabled = true; return;
  }
  const text = $('#draft').value, absent = missing(words,text);
  lastCheck = {schema:'after-the-merge-check-v1',words,text,missing:absent,lexically_complete:absent.length === 0,scope:'Case-insensitive exact English word presence only; no factual or fluency evaluation.'};
  $('#check-result').textContent = `${words.length - absent.length}/${words.length} required words present. ` + (absent.length ? `Missing: ${absent.join(', ')}.` : 'All words are present.');
  $('#export-check').disabled = false;
};
$('#check-form').onreset = () => { $('#check-result').textContent = ''; $('#export-check').disabled = true; lastCheck = undefined; };
$('#export-check').onclick = () => { if (lastCheck) download('final-text-check.json',lastCheck); };
load();
