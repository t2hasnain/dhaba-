/**
 * Shared client utilities for Dhaba Express (CSRF, secure fetch, toasts, lockouts).
 * Strictly uses textContent (never innerHTML) for dynamic data to prevent DOM XSS.
 */
window.DhabaClient = (() => {
  const state = {
    csrfToken: '',
    user: null,
    security: {
      stoves: 2,
      payment_timeout: 2,
      max_failed_logins: 5,
      lockout_seconds: 60,
    },
  };

  async function apiFetch(url, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (options.body) headers['Content-Type'] = 'application/json';
    if (options.method && options.method !== 'GET') {
      headers['X-CSRF-Token'] = state.csrfToken;
    }

    const res = await fetch(url, {
      ...options,
      headers,
      credentials: 'same-origin',
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      let detail = data.detail || `Request failed (${res.status})`;
      if (Array.isArray(detail) && detail.length > 0) {
        detail = detail[0].msg || 'Please check your input.';
      }
      const err = new Error(String(detail));
      err.status = res.status;
      err.retryAfter = res.headers.get('Retry-After');
      throw err;
    }
    return data;
  }

  async function initSession() {
    const data = await apiFetch('/api/csrf');
    state.csrfToken = data.csrf_token;
    state.user = data.user;
    if (data.security) state.security = data.security;
    return data;
  }

  function showBanner(el, message, tone = 'error') {
    if (!el) return;
    el.textContent = message;
    el.classList.remove(
      'hidden',
      'bg-red-50', 'text-red-800', 'border-red-200',
      'bg-emerald-50', 'text-emerald-800', 'border-emerald-200',
      'bg-amber-50', 'text-amber-900', 'border-amber-200'
    );
    if (tone === 'success') {
      el.classList.add('bg-emerald-50', 'text-emerald-800', 'border-emerald-200');
    } else if (tone === 'warn') {
      el.classList.add('bg-amber-50', 'text-amber-900', 'border-amber-200');
    } else {
      el.classList.add('bg-red-50', 'text-red-800', 'border-red-200');
    }
  }

  function hideBanner(el) {
    if (!el) return;
    el.textContent = '';
    el.classList.add('hidden');
  }

  function startCooldown(button, seconds, defaultLabel) {
    let left = Math.max(1, Number(seconds) || 10);
    button.disabled = true;
    const tick = () => {
      if (left <= 0) {
        clearInterval(timer);
        button.disabled = false;
        button.textContent = defaultLabel;
        return;
      }
      button.textContent = `Locked — retry in ${left}s`;
      left -= 1;
    };
    tick();
    const timer = setInterval(tick, 1000);
    return timer;
  }

  function showToast(message, tone = 'success') {
    let host = document.getElementById('toastHost');
    if (!host) {
      host = document.createElement('div');
      host.id = 'toastHost';
      host.className = 'fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-sm';
      document.body.appendChild(host);
    }
    const toast = document.createElement('div');
    const palette =
      tone === 'error'
        ? 'bg-[#C84B31] text-white border-[#a83b24]'
        : tone === 'warn'
        ? 'bg-amber-500 text-[#0A2422] border-amber-600'
        : 'bg-[#103431] text-[#F9F6EE] border-[#E9A825]';
    toast.className = `px-4 py-3 rounded-xl shadow-xl border text-sm font-medium transition-all duration-200 ${palette}`;
    toast.textContent = message;
    host.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(8px)';
      setTimeout(() => toast.remove(), 220);
    }, 3400);
  }

  return {
    state,
    apiFetch,
    initSession,
    showBanner,
    hideBanner,
    startCooldown,
    showToast,
  };
})();
