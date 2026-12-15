const el = id => document.getElementById(id);
let importedText = null;
let analysis = null;
let messages = [];
let busy = false;

async function api(path, payload) {
  const response = await fetch(path, {method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)});
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
  return data;
}
function showError(error) { el('error').textContent = error.message; }
function renderMessages() {
  el('conversation').replaceChildren();
  for (const message of messages) {
    const node = document.createElement('div');
    node.className = 'message';
    node.textContent = `${message.role === 'user' ? 'You' : 'Assistant'}\n${message.content}`;
    el('conversation').append(node);
  }
}
function controls() {
  for (const id of ['send','report','calculate','download']) el(id).disabled = !analysis || busy;
  el('analyze').disabled = busy;
}
function invalidate() {
  analysis = null; importedText = null; messages = [];
  el('summary').textContent = 'Inputs changed. Import again to start a fresh session.';
  el('cards').replaceChildren(); el('odds').textContent = ''; renderMessages(); controls();
}
el('deck').addEventListener('input', invalidate);
el('goal').addEventListener('input', invalidate);
el('file').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return;
  if (file.size > 30000) {showError(new Error('Use a file under 30 KB.')); return;}
  el('deck').value = await file.text(); invalidate();
});
el('analyze').onclick = async () => {
  el('error').textContent = ''; busy = true; controls();
  try {
    analysis = await api('/api/analyze', {text: el('deck').value});
    importedText = el('deck').value; messages = []; renderMessages();
    el('summary').textContent = `${JSON.stringify(analysis.totals)}\n${analysis.issues.join(' ')}\n${analysis.legality_status}`;
    el('cards').replaceChildren();
    for (const entry of analysis.entries) {
      const row = document.createElement('div'); row.className = 'card';
      const label = document.createElement('label');
      if (entry.section === 'main') {
        const checkbox = document.createElement('input'); checkbox.type = 'checkbox'; checkbox.value = entry.card.id; checkbox.name = 'target'; label.append(checkbox);
      }
      label.append(document.createTextNode(` ${entry.quantity} × ${entry.card.name} (${entry.section})`)); row.append(label); el('cards').append(row);
    }
  } catch (error) {analysis = null; showError(error);} finally {busy = false; controls();}
};
el('calculate').onclick = async () => {
  el('error').textContent = '';
  try {
    const result = await api('/api/probability', {text: importedText, target_ids: [...document.querySelectorAll('input[name=target]:checked')].map(node => Number(node.value)), hand_size: Number(el('hand').value), minimum: Number(el('minimum').value)});
    el('odds').textContent = `${(result.probability * 100).toFixed(2)}% — ${result.target_copies} target copies in ${result.deck_size} cards. ${result.assumption}`;
  } catch (error) {showError(error);}
};
async function ask(question) {
  if (busy || !analysis) return;
  if (messages.length >= 18) {showError(new Error('Start a fresh session by importing again.')); return;}
  busy = true; controls(); el('error').textContent = '';
  const pending = [...messages, {role:'user', content:question}];
  try {
    const result = await api('/api/chat', {text:importedText, goal:el('goal').value, messages:pending});
    messages = [...pending, {role:'assistant', content:result.answer}]; renderMessages(); el('question').value = '';
  } catch (error) {showError(error);} finally {busy = false; controls();}
}
el('chat').onsubmit = event => {event.preventDefault(); const question = el('question').value.trim(); if (question) ask(question);};
el('report').onclick = () => ask('Give an initial discussion of this deck: intended plan, structural observations, questions needing clarification, possible changes with tradeoffs, and three practice suggestions. Clearly label unverified strategy.');
el('download').onclick = () => {
  const blob = new Blob([JSON.stringify({deck:importedText, goal:el('goal').value, analysis, messages}, null, 2)], {type:'application/json'});
  const url = URL.createObjectURL(blob); const link = document.createElement('a'); link.href = url; link.download = 'deck-prep-session.json'; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
};
fetch('/api/status').then(response => response.json()).then(status => {el('status').textContent = `${status.full_catalog ? 'Downloaded catalog' : 'Small offline demo catalog'} • ${status.ai_configured ? 'AI configured' : 'AI requires .env setup'}`;}).catch(showError);
