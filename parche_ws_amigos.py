from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html.")

text = html_path.read_text(encoding="utf-8")

# Reemplazar el bloque JS de amigos para añadir sincronización real por WebSocket
ws_social_patch = """
  <script>
    (() => {
      // Sincronización en tiempo real de solicitudes de amistad por WebSocket
      const origSend = WebSocket.prototype.send;
      const getMyName = () => (typeof profile !== 'undefined' && profile.name ? profile.name : '').trim();

      const loadArr = (k) => {
        try { return JSON.parse(localStorage.getItem(k) || '[]'); } catch { return []; }
      };
      const saveArr = (k, v) => localStorage.setItem(k, JSON.stringify(v));

      const emitSocial = (kind, to, extra = {}) => {
        if (typeof ws === 'undefined' || ws.readyState !== 1) return;
        const me = getMyName();
        ws.send(JSON.stringify({
          type: 'chat',
          user: me,
          text: JSON.stringify({
            __r10: true,
            kind,
            clientId: typeof clientId !== 'undefined' ? clientId : '',
            server: 'social',
            channel: 'friends',
            from: me,
            to,
            ...extra
          }),
          zone: null
        }));
      };

      // Interceptar el clic en "Enviar solicitud" para emitirla por WebSocket
      const addBtn = document.getElementById('frAddSubmit');
      if (addBtn) {
        const oldClick = addBtn.onclick;
        addBtn.onclick = () => {
          const inp = document.getElementById('frAddInput');
          const target = (inp?.value || '').trim().replace(/^@/, '');
          if (oldClick) oldClick();
          if (target && target.toLowerCase() !== getMyName().toLowerCase()) {
            emitSocial('friend_req', target);
          }
        };
      }

      // Escuchar eventos de amistad entrantes en ws.onmessage
      const attachWsSocial = () => {
        if (typeof ws === 'undefined' || !ws.onmessage || ws.__socialHooked) return;
        ws.__socialHooked = true;
        const prevOnMsg = ws.onmessage;
        ws.onmessage = async (e) => {
          try {
            const d = JSON.parse(e.data);
            if (d.type === 'chat' && d.text) {
              const parsed = JSON.parse(d.text);
              if (parsed && parsed.__r10 && parsed.kind && parsed.kind.startsWith('friend_')) {
                const me = getMyName().toLowerCase();
                const to = (parsed.to || '').toLowerCase();
                const from = (parsed.from || d.user || '').trim();
                if (!from || to !== me) return;

                let friends = loadArr('rdar_friends');
                let pending = loadArr('rdar_pending');
                let openDms = loadArr('rdar_open_dms');

                if (parsed.kind === 'friend_req') {
                  if (!friends.some(f => f.name.toLowerCase() === from.toLowerCase()) &&
                      !pending.some(p => p.name.toLowerCase() === from.toLowerCase())) {
                    pending.push({ name: from, status: 'online', incoming: true });
                    saveArr('rdar_pending', pending);
                    renderIncomingHint();
                  }
                } else if (parsed.kind === 'friend_accept') {
                  pending = pending.filter(p => p.name.toLowerCase() !== from.toLowerCase());
                  if (!friends.some(f => f.name.toLowerCase() === from.toLowerCase())) {
                    friends.push({ name: from, status: 'online' });
                  }
                  if (!openDms.includes(from)) openDms.unshift(from);
                  saveArr('rdar_pending', pending);
                  saveArr('rdar_friends', friends);
                  saveArr('rdar_open_dms', openDms);
                  renderIncomingHint();
                } else if (parsed.kind === 'friend_reject') {
                  pending = pending.filter(p => p.name.toLowerCase() !== from.toLowerCase());
                  saveArr('rdar_pending', pending);
                  renderIncomingHint();
                }
                return;
              }
            }
          } catch {}
          return prevOnMsg.call(ws, e);
        };
      };

      const renderIncomingHint = () => {
        const badge = document.getElementById('frPendingBadge');
        const pending = loadArr('rdar_pending');
        if (badge) {
          badge.style.display = pending.length > 0 ? 'inline-block' : 'none';
          badge.textContent = String(pending.length);
        }
        // Si estamos en la pestaña Pendientes, pintar botones Aceptar/Rechazar para las entrantes
        const activeTab = document.querySelector('.fr-tab.active')?.dataset?.frtab;
        const frList = document.getElementById('frList');
        if (activeTab === 'pending' && frList) {
          frList.innerHTML = '';
          if (!pending.length) {
            frList.innerHTML = '<div class="fr-empty">No tienes solicitudes pendientes.</div>';
            return;
          }
          pending.forEach(p => {
            const row = document.createElement('div');
            row.className = 'fr-row';
            row.innerHTML = `
              <div class="avatar-wrap">
                <div class="avatar" style="width:32px;height:32px;font-size:12px;">${(p.name || '?')[0].toUpperCase()}</div>
                <span class="status-dot ${p.incoming ? '' : 'offline'}" style="width:9px;height:9px;"></span>
              </div>
              <div style="min-width:0;">
                <div style="font-size:13px;font-weight:700;">@${p.name}</div>
                <div style="font-size:11px;color:var(--muted);">${p.incoming ? 'Solicitud entrante' : 'Solicitud enviada'}</div>
              </div>
              <div class="fr-actions" style="opacity:1;"></div>
            `;
            const acts = row.querySelector('.fr-actions');
            if (p.incoming) {
              const okBtn = document.createElement('button');
              okBtn.className = 'pill primary';
              okBtn.style.padding = '4px 10px';
              okBtn.style.fontSize = '11.5px';
              okBtn.textContent = 'Aceptar';
              okBtn.onclick = () => {
                let friends = loadArr('rdar_friends');
                let pend = loadArr('rdar_pending').filter(x => x.name.toLowerCase() !== p.name.toLowerCase());
                let openDms = loadArr('rdar_open_dms');
                if (!friends.some(f => f.name.toLowerCase() === p.name.toLowerCase())) {
                  friends.push({ name: p.name, status: 'online' });
                }
                if (!openDms.includes(p.name)) openDms.unshift(p.name);
                saveArr('rdar_pending', pend);
                saveArr('rdar_friends', friends);
                saveArr('rdar_open_dms', openDms);
                emitSocial('friend_accept', p.name);
                renderIncomingHint();
              };
              const noBtn = document.createElement('button');
              noBtn.className = 'icon-btn';
              noBtn.title = 'Rechazar';
              noBtn.textContent = '✕';
              noBtn.onclick = () => {
                const pend = loadArr('rdar_pending').filter(x => x.name.toLowerCase() !== p.name.toLowerCase());
                saveArr('rdar_pending', pend);
                emitSocial('friend_reject', p.name);
                renderIncomingHint();
              };
              acts.append(okBtn, noBtn);
            } else {
              const cancelBtn = document.createElement('button');
              cancelBtn.className = 'icon-btn';
              cancelBtn.title = 'Cancelar';
              cancelBtn.textContent = '✕';
              cancelBtn.onclick = () => {
                const pend = loadArr('rdar_pending').filter(x => x.name.toLowerCase() !== p.name.toLowerCase());
                saveArr('rdar_pending', pend);
                renderIncomingHint();
              };
              acts.appendChild(cancelBtn);
            }
            frList.appendChild(row);
          });
        }
      };

      setInterval(attachWsSocial, 400);
      document.querySelectorAll('.fr-tab').forEach(t => {
        t.addEventListener('click', () => setTimeout(renderIncomingHint, 10));
      });
    })();
  </script>
"""

if "ws.__socialHooked" not in text:
    text = text.replace("</body>", ws_social_patch + "\n</body>", 1)
    html_path.write_text(text, encoding="utf-8")
    print("Listo. Sincronización de amigos por WebSocket añadida.")
else:
    print("Ya estaba aplicada la sincronización de amigos por WebSocket.")
