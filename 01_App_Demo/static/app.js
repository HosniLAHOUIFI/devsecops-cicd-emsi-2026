async function loadNotes(url = '/api/notes') {
  const res = await fetch(url);
  const data = await res.json();
  const tbody = document.getElementById('rows');
  tbody.innerHTML = '';
  for (const n of data.notes) {
    const tr = document.createElement('tr');
    const td1 = document.createElement('td');
    td1.textContent = n.id;
    const td2 = document.createElement('td');
    td2.textContent = n.title;
    const td3 = document.createElement('td');
    const sp = document.createElement('span');
    sp.className = 'badge';
    sp.textContent = n.category;
    td3.appendChild(sp);
    tr.append(td1, td2, td3);
    tbody.appendChild(tr);
  }
}

document.getElementById('noteForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  await fetch('/api/notes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: document.getElementById('title').value,
      category: document.getElementById('category').value
    })
  });
  document.getElementById('title').value = '';
  loadNotes();
});

document.getElementById('searchForm').addEventListener('submit', (e) => {
  e.preventDefault();
  const q = document.getElementById('query').value;
  loadNotes('/api/search?q=' + encodeURIComponent(q));
});

loadNotes();
