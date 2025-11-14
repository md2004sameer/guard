// Transaction state stored after Init
let currentTxn = null;
let processing = false;

function makeUUID() {
  if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
  return 'txn-' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
}

function setProcessing(state) {
  processing = state;
  document.getElementById('process').disabled = state;
  document.getElementById('init').disabled = state;
  const label = document.getElementById('score-label');
  if (state) label.innerHTML = '<span class="spinner"></span> Processing...';
}

function renderTxn(txn) {
  document.getElementById('txn-id').textContent = txn.transaction_id || '--';
  document.getElementById('txn-ts').textContent = txn.timestamp || '--';
  document.getElementById('txn-receiver').textContent = txn.receiver_name || '--';
  document.getElementById('txn-receiver-id').textContent = txn.receiver_id || '--';
  document.getElementById('txn-method').textContent = txn.method || '--';
  document.getElementById('txn-amount').textContent = (txn.amount !== undefined) ? Number(txn.amount).toFixed(2) : '--';
}

function saveHistory(record) {
  try {
    const key = 'fd_history_v1';
    const cur = JSON.parse(localStorage.getItem(key) || '[]');
    cur.unshift(record);
    // keep last 25
    localStorage.setItem(key, JSON.stringify(cur.slice(0,25)));
    renderHistory();
  } catch (e) {
    console.warn('history save failed', e);
  }
}

function renderHistory() {
  const key = 'fd_history_v1';
  const cur = JSON.parse(localStorage.getItem(key) || '[]');
  const container = document.getElementById('history-list');
  container.innerHTML = '';
  if (!cur.length) {
    container.innerHTML = '<div class="muted">No recent checks</div>';
    return;
  }
  cur.forEach(it => {
    const el = document.createElement('div');
    el.className = 'history-item';
    const left = document.createElement('div');
    left.innerHTML = `<div style="font-weight:700">${it.receiver_name||'--'}</div><div class="small muted">${it.method} • ₹${Number(it.amount||0).toFixed(0)}</div>`;
    const right = document.createElement('div');
    right.innerHTML = `<div style="text-align:right"><span style="font-weight:800">${it.score}</span></div><div class="small muted">${new Date(it.timestamp).toLocaleString()}</div>`;
    el.appendChild(left);
    el.appendChild(right);
    container.appendChild(el);
  });
}

document.getElementById('init').addEventListener('click', () => {
  const txnId = makeUUID();
  const ts = new Date().toISOString();
  const receiverName = document.getElementById('receiver_name').value || 'Unknown';
  const receiverId = document.getElementById('receiver_id').value || '';
  const method = document.getElementById('method').value;
  const amount = Number(document.getElementById('amount').value) || 0;

  currentTxn = {
    transaction_id: txnId,
    timestamp: ts,
    receiver_name: receiverName,
    receiver_id: receiverId,
    method: method,
    amount: amount,
  };

  renderTxn(currentTxn);
  document.getElementById('score-number').textContent = '--';
  document.getElementById('score-label').textContent = 'Initialized';
  document.getElementById('score-fill').style.width = '0%';
  document.getElementById('prob').textContent = '';
});

document.getElementById('process').addEventListener('click', async () => {
  if (!currentTxn) {
    alert('Please Init Payment first to generate a transaction.');
    return;
  }

  // basic validation
  const merchantRisk = Number(document.getElementById('merchant_risk').value);
  if (isNaN(merchantRisk) || merchantRisk < 0 || merchantRisk > 1) {
    alert('Merchant risk must be a number between 0 and 1');
    return;
  }

  const payload = Object.assign({}, currentTxn, {
    merchant_risk: merchantRisk,
    transactions_24h: Number(document.getElementById('transactions_24h').value),
    location_distance: Number(document.getElementById('location_distance').value),
    time_delta: Number(document.getElementById('time_delta').value),
    user_age: Number(document.getElementById('user_age').value),
  });

  setProcessing(true);
  try {
    const r = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await r.json();
    if (r.ok) {
      const txn = data.transaction || payload;
      renderTxn(txn);

      const score = Number(data.score || Math.round((data.probability||0)*100));
      document.getElementById('score-number').textContent = score;
      const pct = Math.max(1, Math.min(100, score));
      const fill = document.getElementById('score-fill');
      fill.style.width = pct + '%';
      if (pct < 40) fill.style.background = 'linear-gradient(90deg,var(--success),#06b6d4)';
      else if (pct < 70) fill.style.background = 'linear-gradient(90deg,var(--warning),#f97316)';
      else fill.style.background = 'linear-gradient(90deg,var(--danger),#ef4444)';

      document.getElementById('score-label').textContent = data.verdict || (data.is_fraud ? 'FRAUD' : 'OK');
      document.getElementById('prob').textContent = `Probability: ${(data.probability*100).toFixed(2)}%`;

      // save to history
      saveHistory({
        transaction_id: txn.transaction_id,
        timestamp: txn.timestamp,
        receiver_name: txn.receiver_name,
        method: txn.method,
        amount: txn.amount,
        score: score,
      });
    } else {
      document.getElementById('score-label').textContent = 'Error';
      document.getElementById('prob').textContent = 'Error: ' + (data.error || JSON.stringify(data));
    }
  } catch (err) {
    document.getElementById('score-label').textContent = 'Network error';
    document.getElementById('prob').textContent = err.message;
  } finally {
    setProcessing(false);
  }
});

// initialize history on load
renderHistory();
