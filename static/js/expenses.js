/* ── Expenses Page ──────────────────────────── */
let allExpenses = [];
let categories  = [];
let curMonth = new Date().getMonth() + 1;
let curYear  = new Date().getFullYear();

document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;

// Month nav
document.getElementById('prevMonth').addEventListener('click', () => {
  curMonth--; if (curMonth < 1) { curMonth = 12; curYear--; }
  document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;
  loadExpenses();
});
document.getElementById('nextMonth').addEventListener('click', () => {
  curMonth++; if (curMonth > 12) { curMonth = 1; curYear++; }
  document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;
  loadExpenses();
});

// Filter / search
document.getElementById('searchInput').addEventListener('input', renderTable);
document.getElementById('filterCategory').addEventListener('change', renderTable);
document.getElementById('sortBy').addEventListener('change', renderTable);

// Open modal
['addExpenseBtn','addFirstBtn'].forEach(id => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('click', () => openModal());
});

// Close modal
document.getElementById('modalClose').addEventListener('click', closeModal);
document.getElementById('cancelBtn').addEventListener('click', closeModal);
document.getElementById('expenseModal').addEventListener('click', e => {
  if (e.target === e.currentTarget) closeModal();
});

// Submit
document.getElementById('expenseForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const id = document.getElementById('expenseId').value;
  const payload = {
    title:       document.getElementById('expTitle').value.trim(),
    amount:      parseFloat(document.getElementById('expAmount').value),
    date:        document.getElementById('expDate').value,
    category_id: document.getElementById('expCategory').value || null,
    notes:       document.getElementById('expNotes').value.trim(),
  };
  const url    = id ? `/api/expenses/${id}` : '/api/expenses';
  const method = id ? 'PUT' : 'POST';
  const res = await fetch(url, { method, headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload) });
  if (res.ok) {
    showToast(id ? 'Expense updated!' : 'Expense added!');
    closeModal();
    loadExpenses();
  } else {
    showToast('Something went wrong.', 'error');
  }
});

async function loadExpenses() {
  [allExpenses, categories] = await Promise.all([
    fetch(`/api/expenses?month=${curMonth}&year=${curYear}`).then(r => r.json()),
    fetch('/api/categories').then(r => r.json())
  ]);
  populateCategoryFilters();
  renderTable();
}

function populateCategoryFilters() {
  const sel = document.getElementById('filterCategory');
  sel.innerHTML = '<option value="">All Categories</option>' +
    categories.map(c => `<option value="${c.name}">${c.name}</option>`).join('');
  const expSel = document.getElementById('expCategory');
  expSel.innerHTML = '<option value="">No Category</option>' +
    categories.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
}

function renderTable() {
  const search  = document.getElementById('searchInput').value.toLowerCase();
  const catFilter = document.getElementById('filterCategory').value;
  const sort    = document.getElementById('sortBy').value;

  let filtered = allExpenses.filter(e => {
    const matchSearch = e.title.toLowerCase().includes(search) ||
                        (e.category||'').toLowerCase().includes(search);
    const matchCat  = !catFilter || e.category === catFilter;
    return matchSearch && matchCat;
  });

  filtered.sort((a, b) => {
    if (sort === 'date-desc')   return new Date(b.date) - new Date(a.date);
    if (sort === 'date-asc')    return new Date(a.date) - new Date(b.date);
    if (sort === 'amount-desc') return b.amount - a.amount;
    if (sort === 'amount-asc')  return a.amount - b.amount;
    return 0;
  });

  const tbody = document.getElementById('expenseTableBody');
  const empty = document.getElementById('emptyState');

  if (filtered.length === 0) {
    tbody.innerHTML = '';
    empty.style.display = 'block';
    return;
  }
  empty.style.display = 'none';
  tbody.innerHTML = filtered.map(e => `
    <tr>
      <td>${fmtDate(e.date)}</td>
      <td><strong>${e.title}</strong></td>
      <td>
        ${e.category
          ? `<span class="cat-badge" style="background:${e.color}22;color:${e.color}">
               <i class="bi bi-${e.icon||'tag'}"></i> ${e.category}
             </span>`
          : '<span style="color:var(--text-muted)">—</span>'}
      </td>
      <td><strong>${fmt(e.amount)}</strong></td>
      <td style="color:var(--text-muted);max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
        ${e.notes || '—'}
      </td>
      <td>
        <div class="action-btns">
          <button class="btn-edit" onclick="editExpense(${e.id})"><i class="bi bi-pencil"></i> Edit</button>
          <button class="btn-delete" onclick="deleteExpense(${e.id})"><i class="bi bi-trash"></i> Del</button>
        </div>
      </td>
    </tr>`).join('');
}

function openModal(expense = null) {
  document.getElementById('expenseId').value    = expense ? expense.id : '';
  document.getElementById('expTitle').value     = expense ? expense.title : '';
  document.getElementById('expAmount').value    = expense ? expense.amount : '';
  document.getElementById('expDate').value      = expense ? expense.date : new Date().toISOString().slice(0,10);
  document.getElementById('expNotes').value     = expense ? (expense.notes||'') : '';
  document.getElementById('modalTitle').textContent = expense ? 'Edit Expense' : 'Add Expense';
  if (expense) {
    const cat = categories.find(c => c.name === expense.category);
    document.getElementById('expCategory').value = cat ? cat.id : '';
  } else {
    document.getElementById('expCategory').value = '';
  }
  document.getElementById('expenseModal').style.display = 'flex';
}

function closeModal() {
  document.getElementById('expenseModal').style.display = 'none';
  document.getElementById('expenseForm').reset();
}

function editExpense(id) {
  const e = allExpenses.find(x => x.id === id);
  if (e) openModal(e);
}

async function deleteExpense(id) {
  if (!confirm('Delete this expense?')) return;
  const res = await fetch(`/api/expenses/${id}`, { method: 'DELETE' });
  if (res.ok) { showToast('Expense deleted.'); loadExpenses(); }
  else showToast('Delete failed.', 'error');
}

loadExpenses();
