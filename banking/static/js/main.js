// NexusBank Main JS

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initAlerts();
  initSidebar();
  initCopyButtons();
  initAccountValidation();
  initPinInputs();
});

// ===================== THEME =====================
function initTheme() {
  const saved = localStorage.getItem('theme') || 'dark';
  setTheme(saved);
  const toggle = document.getElementById('themeToggle');
  if (toggle) {
    toggle.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme') || 'dark';
      setTheme(current === 'dark' ? 'light' : 'dark');
    });
  }
}

function setTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  const toggle = document.getElementById('themeToggle');
  if (toggle) toggle.textContent = theme === 'dark' ? '☀️' : '🌙';
}

// ===================== ALERTS =====================
function initAlerts() {
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach((alert, i) => {
    const dismissBtn = alert.querySelector('.alert-dismiss');
    if (dismissBtn) {
      dismissBtn.addEventListener('click', () => dismissAlert(alert));
    }
    // Auto dismiss after 5s
    setTimeout(() => dismissAlert(alert), 5000 + i * 500);
  });
}

function dismissAlert(alert) {
  alert.style.opacity = '0';
  alert.style.transform = 'translateX(20px)';
  alert.style.transition = 'all 0.3s ease';
  setTimeout(() => alert.remove(), 300);
}

function showAlert(message, type = 'info') {
  const container = document.querySelector('.messages-container') || createAlertContainer();
  const alert = document.createElement('div');
  alert.className = `alert alert-${type}`;
  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  alert.innerHTML = `<span>${icons[type] || 'ℹ️'}</span><span>${message}</span><button class="alert-dismiss" onclick="this.parentElement.remove()">✕</button>`;
  container.appendChild(alert);
  setTimeout(() => dismissAlert(alert), 5000);
}

function createAlertContainer() {
  const c = document.createElement('div');
  c.className = 'messages-container';
  document.body.appendChild(c);
  return c;
}

// ===================== SIDEBAR =====================
function initSidebar() {
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.querySelector('.sidebar');
  const overlay = document.querySelector('.sidebar-overlay');
  if (!toggle || !sidebar) return;

  toggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
    overlay && overlay.classList.toggle('visible');
  });

  overlay && overlay.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('visible');
  });
}

// ===================== COPY BUTTONS =====================
function initCopyButtons() {
  document.querySelectorAll('[data-copy]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const text = btn.getAttribute('data-copy');
      try {
        await navigator.clipboard.writeText(text);
        const orig = btn.textContent;
        btn.textContent = '✓';
        btn.style.color = 'var(--green)';
        setTimeout(() => { btn.textContent = orig; btn.style.color = ''; }, 2000);
        showAlert('Account number copied!', 'success');
      } catch {
        const input = document.createElement('input');
        input.value = text;
        document.body.appendChild(input);
        input.select();
        document.execCommand('copy');
        document.body.removeChild(input);
        showAlert('Copied!', 'success');
      }
    });
  });
}

// ===================== ACCOUNT VALIDATION (TRANSFER) =====================
function initAccountValidation() {
  const input = document.getElementById('id_receiver_account_number');
  if (!input) return;
  const verifyBox = document.getElementById('accountVerify');
  if (!verifyBox) return;

  let timer;
  input.addEventListener('input', () => {
    clearTimeout(timer);
    const val = input.value.replace(/\s/g, '');
    verifyBox.className = 'account-verify';
    verifyBox.textContent = '';
    if (val.length < 10) return;
    verifyBox.className = 'account-verify';
    verifyBox.innerHTML = '<span style="animation:pulse 1s infinite">🔍 Verifying...</span>';
    verifyBox.style.display = 'flex';
    timer = setTimeout(() => validateAccount(val, verifyBox), 700);
  });
}

async function validateAccount(number, box) {
  try {
    const resp = await fetch(`/ajax/validate-account/?account=${encodeURIComponent(number)}`);
    const data = await resp.json();
    if (data.valid) {
      box.className = 'account-verify valid';
      box.innerHTML = `✅ Account found — <strong>${data.name}</strong>`;
    } else {
      box.className = 'account-verify invalid';
      box.innerHTML = `❌ ${data.message}`;
    }
  } catch {
    box.className = 'account-verify invalid';
    box.innerHTML = '❌ Verification failed';
  }
}

// ===================== PIN INPUTS =====================
function initPinInputs() {
  document.querySelectorAll('input[inputmode="numeric"]').forEach(input => {
    input.addEventListener('input', () => {
      input.value = input.value.replace(/\D/g, '');
    });
  });
}

// ===================== AMOUNT FORMATTER =====================
window.formatCurrency = (val) => {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val);
};

// ===================== AMOUNT INPUT PREVIEW =====================
document.querySelectorAll('input[name="amount"]').forEach(input => {
  const preview = document.createElement('div');
  preview.style.cssText = 'font-size:0.8rem;color:var(--text-muted);margin-top:0.25rem;';
  input.parentNode.appendChild(preview);
  input.addEventListener('input', () => {
    const val = parseFloat(input.value);
    preview.textContent = isNaN(val) ? '' : formatCurrency(val);
  });
});

// ===================== FORM SUBMISSION LOADING =====================
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', () => {
    const btn = form.querySelector('button[type="submit"]');
    if (btn) {
      btn.disabled = true;
      const orig = btn.innerHTML;
      btn.innerHTML = '<span style="display:inline-block;animation:spin 0.8s linear infinite">⟳</span> Processing...';
      setTimeout(() => { btn.disabled = false; btn.innerHTML = orig; }, 8000);
    }
  });
});
