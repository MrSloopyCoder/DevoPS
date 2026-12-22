/* ── Dashboard ──────────────────────────────── */
let curMonth = new Date().getMonth() + 1;
let curYear  = new Date().getFullYear();
let donutChart = null;
let lineChart  = null;

document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;

document.getElementById('prevMonth').addEventListener('click', () => {
  curMonth--;
  if (curMonth < 1) { curMonth = 12; curYear--; }
  document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;
  loadDashboard();
});

document.getElementById('nextMonth').addEventListener('click', () => {
  curMonth++;
  if (curMonth > 12) { curMonth = 1; curYear++; }
  document.getElementById('monthLabel').textContent = `${MONTHS[curMonth-1]} ${curYear}`;
  loadDashboard();
});

async function loadDashboard() {
  const [summary, expenses] = await Promise.all([
    fetch(`/api/summary?month=${curMonth}&year=${curYear}`).then(r => r.json()),
    fetch(`/api/expenses?month=${curMonth}&year=${curYear}`).then(r => r.json())
  ]);

  // Stat cards
  document.getElementById('totalSpent').textContent = fmt(summary.total);
  document.getElementById('txCount').textContent    = summary.count;

  const daysInMonth = new Date(curYear, curMonth, 0).getDate();
  document.getElementById('avgDay').textContent = fmt(summary.total / daysInMonth);

  const topCat = summary.by_category[0];
  document.getElementById('topCat').textContent = topCat ? topCat.name : '—';

  const change = document.getElementById('spentChange');
  if (summary.prev_total > 0) {
    const diff = ((summary.total - summary.prev_total) / summary.prev_total * 100).toFixed(1);
    const sign = diff > 0 ? '↑' : '↓';
    change.textContent = `${sign} ${Math.abs(diff)}% vs last month`;
    change.className = 'stat-change ' + (diff > 0 ? 'up' : 'down');
  } else {
    change.textContent = '';
  }

  // Donut chart
  const catLabels  = summary.by_category.map(c => c.name);
  const catAmounts = summary.by_category.map(c => c.amount);
  const catColors  = summary.by_category.map(c => c.color);

  if (donutChart) donutChart.destroy();
  const ctx1 = document.getElementById('donutChart').getContext('2d');
  donutChart = new Chart(ctx1, {
    type: 'doughnut',
    data: { labels: catLabels, datasets: [{ data: catAmounts, backgroundColor: catColors, borderWidth: 0, hoverOffset: 8 }] },
    options: {
      cutout: '70%',
      plugins: { legend: { display: false }, tooltip: {
        callbacks: { label: (ctx) => ` ${ctx.label}: ${fmt(ctx.parsed)}` }
      }},
      responsive: true,
      maintainAspectRatio: true,
    }
  });

  // Legend
  const legend = document.getElementById('legendList');
  legend.innerHTML = summary.by_category.map(c => `
    <div class="legend-item">
      <span class="legend-dot" style="background:${c.color}"></span>
      <span class="legend-name">${c.name}</span>
      <span class="legend-amt">${fmt(c.amount)}</span>
    </div>`).join('');

  // Line chart
  const days    = summary.daily.map(d => d.date.slice(8));   // day number
  const amounts = summary.daily.map(d => d.amount);

  if (lineChart) lineChart.destroy();
  const ctx2 = document.getElementById('lineChart').getContext('2d');
  lineChart = new Chart(ctx2, {
    type: 'line',
    data: {
      labels: days,
      datasets: [{
        label: 'Daily Spending',
        data: amounts,
        borderColor: '#6c63ff',
        backgroundColor: 'rgba(108,99,255,.12)',
        fill: true,
        tension: .4,
        pointBackgroundColor: '#6c63ff',
        pointRadius: 4,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false }, tooltip: {
        callbacks: { label: (ctx) => ` ${fmt(ctx.parsed.y)}` }
      }},
      scales: {
        x: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } },
        y: { grid: { color: '#334155' }, ticks: { color: '#94a3b8', callback: v => '₹'+v } }
      }
    }
  });

  // Recent expenses (last 5)
  const list = document.getElementById('recentList');
  const recent = expenses.slice(0, 5);
  if (recent.length === 0) {
    list.innerHTML = '<p style="color:var(--text-muted);text-align:center;padding:20px">No expenses this month.</p>';
    return;
  }
  list.innerHTML = recent.map(e => `
    <div class="expense-item">
      <div class="exp-icon" style="background:${(e.color||'#6c63ff')}22;color:${e.color||'#6c63ff'}">
        <i class="bi bi-${e.icon||'tag'}"></i>
      </div>
      <div class="exp-info">
        <div class="exp-title">${e.title}</div>
        <div class="exp-cat">${e.category || 'Uncategorised'}</div>
      </div>
      <div>
        <div class="exp-amount">${fmt(e.amount)}</div>
        <div class="exp-date">${fmtDate(e.date)}</div>
      </div>
    </div>`).join('');
}

loadDashboard();
