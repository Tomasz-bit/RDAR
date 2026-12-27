(() => {
  // 1) Contenedor de Toasts
  let toastBox = document.getElementById('rdar-toast-container');
  if (!toastBox) {
    toastBox = document.createElement('div');
    toastBox.id = 'rdar-toast-container';
    document.body.appendChild(toastBox);
  }

  // Función global para lanzar notificaciones con estilo
  window.rdarToast = function(title, body, onClick) {
    const el = document.createElement('div');
    el.className = 'rdar-toast';
    el.innerHTML = '<div class="rdar-toast-title"></div><div class="rdar-toast-body"></div>';
    el.querySelector('.rdar-toast-title').textContent = title || 'RDAR';
    el.querySelector('.rdar-toast-body').textContent = body || '';
    if (typeof onClick === 'function') el.addEventListener('click', () => { onClick(); dismiss(); });
    toastBox.appendChild(el);

    const dismiss = () => {
      if (el.classList.contains('out')) return;
      el.classList.add('out');
      setTimeout(() => el.remove(), 260);
    };
    setTimeout(dismiss, 4200);
  };

  // 2) Indicador de "escribiendo..."
  let typingEl = document.getElementById('typing-indicator');
  if (!typingEl) {
    typingEl = document.createElement('div');
    typingEl.id = 'typing-indicator';
    typingEl.className = 'typing-indicator hidden';
    typingEl.innerHTML = '<span class="typing-text">Alguien está escribiendo</span><span class="typing-dots"><span></span><span></span><span></span></span>';
    const input = document.querySelector('textarea, input[type="text"]');
    if (input && input.parentElement) {
      input.parentElement.insertBefore(typingEl, input);
    } else {
      document.body.appendChild(typingEl);
    }
  }

  let hideTimer = null;
  window.rdarSetTyping = function(userName, isTyping = true) {
    const textEl = typingEl.querySelector('.typing-text');
    if (isTyping) {
      textEl.textContent = userName ? userName + ' está escribiendo' : 'Alguien está escribiendo';
      typingEl.classList.remove('hidden');
      clearTimeout(hideTimer);
      hideTimer = setTimeout(() => typingEl.classList.add('hidden'), 3200);
    } else {
      typingEl.classList.add('hidden');
    }
  };
})();