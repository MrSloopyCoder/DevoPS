/* ── Categories Page ────────────────────────── */
document.getElementById('addCatBtn').addEventListener('click', openModal);
document.getElementById('modalClose').addEventListener('click', closeModal);
document.getElementById('cancelBtn').addEventListener('click', closeModal);
document.getElementById('catModal').addEventListener('click', e => {
  if (e.target === e.currentTarget) closeModal();
});

document.getElementById('catForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = {
    name:  document.getElementById('catName').value.trim(),
    color: document.getElementById('catColor').value,
    icon:  document.getElementById('catIcon').value.trim() || 'tag',
  };
  const res = await fetch('/api/categories', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  if (res.ok) {
    showToast('Category added!');
    closeModal();
    loadCategories();
  } else showToast('Error adding category.', 'error');
});

async function loadCategories() {
  const cats = await fetch('/api/categories').then(r => r.json());
  const grid = document.getElementById('catGrid');
  if (cats.length === 0) {
    grid.innerHTML = '<p style="color:var(--text-muted)">No categories yet.</p>';
    return;
  }
  grid.innerHTML = cats.map(c => `
    <div class="cat-card">
      <button class="cat-del" onclick="deleteCat(${c.id})" title="Delete">
        <i class="bi bi-x-lg"></i>
      </button>
      <div class="cat-icon-big" style="background:${c.color}22;color:${c.color}">
        <i class="bi bi-${c.icon||'tag'}"></i>
      </div>
      <span class="cat-name">${c.name}</span>
    </div>`).join('');
}

async function deleteCat(id) {
  if (!confirm('Delete this category? Expenses in it will be uncategorised.')) return;
  const res = await fetch(`/api/categories/${id}`, { method: 'DELETE' });
  if (res.ok) { showToast('Category deleted.'); loadCategories(); }
  else showToast('Delete failed.', 'error');
}

function openModal()  { document.getElementById('catModal').style.display = 'flex'; }
function closeModal() {
  document.getElementById('catModal').style.display = 'none';
  document.getElementById('catForm').reset();
}

loadCategories();
