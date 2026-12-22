/* ── Budget Page ────────────────────────────── */
let curMonth = new Date().getMonth() + 1;
let curYear  = new Date().getFullYear();

document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;

document.getElementById('prevMonth').addEventListener('click', () => {
  curMonth--; if (curMonth < 1) { curMonth = 12; curYear--; }
  document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;
  loadBudgets();
});
document.getElementById('nextMonth').addEventListener('click', () => {
  curMonth++; if (curMonth > 12) { curMonth = 1; curYear++; }
  document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;
  loadBudgets();
});

['addBudgetBtn','addFirstBudget'].forEach(id => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('click', openModal);
});

document.getElementById('modalClose').addEventListener('click', closeModal);
document.getElementById('cancelBtn').addEventListener('click', closeModal);
document.getElementById('budgetModal').addEventListener('click', e => {
  if (e.target === e.currentTarget) closeModal();
});

document.getElementById('budgetForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = {
    category_id: document.getElementById('budgetCategory').value,
    amount:      parseFloat(document.getElementById('budgetAmount').value),
    month: curMonth, year: curYear
  };
  const res = await fetch('/api/budgets', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  if (res.ok) {
    showToast('Budget saved!');
    closeModal();
    loadBudgets();
  } else showToast('Error saving budget.', 'error');
});

async function loadBudgets() {
  const [budgets, categories] = await Promise.all([
    fetch(`/api/budgets?month=${curMonth}&year=${curYear}`).then(r => r.json()),
    fetch('/api/categories').then(r => r.json())
  ]);

  // Populate category select (exclude already budgeted)
  const budgetedCatIds = budgets.map(b => b.category_id);
  const catSel = document.getElementById('budgetCategory');
  catSel.innerHTML = categories
    .filter(c => !budgetedCatIds.includes(c.id))
    .map(c => `<option value="${c.id}">${c.name}</option>`).join('');

  const grid  = document.getElementById('budgetGrid');
  const empty = document.getElementById('emptyBudget');

  if (budgets.length === 0) {
    grid.innerHTML  = '';
    empty.style.display = 'block';
    document.getElementById('totalBudget').textContent    = fmt(0);
    document.getElementById('totalSpent').textContent     = fmt(0);
    document.getElementById('totalRemaining').textContent = fmt(0);
    return;
  }
  empty.style.display = 'none';

  const totalBudget    = budgets.reduce((s, b) => s + b.amount, 0);
  const totalSpent     = budgets.reduce((s, b) => s + b.spent, 0);
  const totalRemaining = totalBudget - totalSpent;

  document.getElementById('totalBudget').textContent    = fmt(totalBudget);
  document.getElementById('totalSpent').textContent     = fmt(totalSpent);
  document.getElementById('totalRemaining').textContent = fmt(totalRemaining);

  grid.innerHTML = budgets.map(b => {
    const pct    = Math.min(Math.round((b.spent / b.amount) * 100), 100);
    const over   = b.spent > b.amount;
    const barClr = over ? 'var(--danger)' : pct > 80 ? 'var(--warning)' : 'var(--success)';
    const cat    = categories.find(c => c.id === b.category_id) || {};
    return `
    <div class="budget-card">
      <div class="budget-card-header">
        <div class="budget-cat-info">
          <div class="budget-cat-icon" style="background:${cat.color||'#6c63ff'}22;color:${cat.color||'#6c63ff'}">
            <i class="bi bi-${cat.icon||'tag'}"></i>
          </div>
          <span class="budget-cat-name">${b.name}</span>
        </div>
        <button class="btn-delete btn-sm" onclick="deleteBudget(${b.id})">
          <i class="bi bi-trash"></i>
        </button>
      </div>
      <div class="budget-amounts">
        <span class="budget-spent">${fmt(b.spent)}</span>
        <span class="budget-of">of ${fmt(b.amount)}</span>
      </div>
      <div class="progress-bar">
        <div class="progress-fill" style="width:${pct}%;background:${barClr}"></div>
      </div>
      <div class="budget-pct">${over ? '⚠️ Over budget by '+fmt(b.spent-b.amount) : pct+'% used · '+fmt(b.amount-b.spent)+' left'}</div>
    </div>`;
  }).join('');
}

async function deleteBudget(id) {
  if (!confirm('Remove this budget?')) return;
  await fetch(`/api/budgets/${id}`, { method: 'DELETE' });
  showToast('Budget removed.');
  loadBudgets();
}

function openModal() {
  document.getElementById('budgetModal').style.display = 'flex';
}
function closeModal() {
  document.getElementById('budgetModal').style.display = 'none';
  document.getElementById('budgetForm').reset();
}

loadBudgets();
