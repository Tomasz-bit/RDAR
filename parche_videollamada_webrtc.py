from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_video.bak").write_text(text, encoding="utf-8")

# 1. CSS para el vídeo dentro del modal de llamada
video_css = """
    /* --- VIDEOLLAMADA WEBRTC EN #rdar-call-modal --- */
    #rdar-call-modal.video-on .call-card {
      width: min(760px, 95vw) !important;
      padding: 16px !important;
    }
    #rdar-call-modal.video-on .call-avatars-row { display: none !important; }
    #callVideoStage {
      display: none; position: relative; width: 100%; aspect-ratio: 16 / 9;
      background: #0a0a0c; border: 1px solid var(--border-strong);
      border-radius: 14px; overflow: hidden;
    }
    #rdar-call-modal.video-on #callVideoStage { display: block; }
    #callRemoteVideo {
      width: 100%; height: 100%; object-fit: cover; background: #0a0a0c;
    }
    #callLocalVideo {
      position: absolute; bottom: 12px; right: 12px; width: 150px; aspect-ratio: 16 / 9;
      object-fit: cover; border-radius: 10px; border: 1px solid rgba(255,255,255,0.22);
      background: #141418; transform: scaleX(-1); z-index: 2;
      box-shadow: 0 6px 18px rgba(0,0,0,0.45);
    }
"""

if "/* --- VIDEOLLAMADA WEBRTC EN #rdar-call-modal --- */" not in text:
    text = text.replace("</style>", video_css + "\n  </style>", 1)

# 2. Insertar los elementos <video> dentro de .call-card
if 'id="callVideoStage"' not in text:
    target = '<div class="call-avatars-row">'
    video_html = """<div id="callVideoStage">
        <video id="callRemoteVideo" autoplay playsinline></video>
        <video id="callLocalVideo" autoplay playsinline muted></video>
      </div>
      """ + target
    text = text.replace(target, video_html, 1)

# 3. Lógica WebRTC real sobre WebSocket
video_js = """
  <script>
    (() => {
      const modal = document.getElementById('rdar-call-modal');
      const localVid = document.getElementById('callLocalVideo');
      const remoteVid = document.getElementById('callRemoteVideo');
      const camBtn = document.getElementById('modalCamBtn');
      const micBtn = document.getElementById('modalMicBtn');
      const hangBtn = document.getElementById('modalHangBtn');
      const acceptBtn = document.getElementById('modalAcceptBtn');

      let pc = null;
      let localStream = null;
      let wantVideo = false;
      let rtcPeer = '';

      const getMyName = () => (typeof profile !== 'undefined' && profile.name ? profile.name : '').trim();

      const emitRtc = (kind, to, payload = {}) => {
        if (typeof ws === 'undefined' || ws.readyState !== 1 || !to) return;
        const me = getMyName();
        ws.send(JSON.stringify({
          type: 'chat',
          user: me,
          text: JSON.stringify({
            __r10: true, kind,
            clientId: typeof clientId !== 'undefined' ? clientId : '',
            server: 'social', channel: 'rtc',
            from: me, to, ...payload
          }),
          zone: null
        }));
      };

      const stopMediaAndPc = () => {
        if (localStream) {
          localStream.getTracks().forEach(t => t.stop());
          localStream = null;
        }
        if (localVid) localVid.srcObject = null;
        if (remoteVid) remoteVid.srcObject = null;
        if (pc) {
          pc.close();
          pc = null;
        }
        modal?.classList.remove('video-on');
        camBtn?.classList.remove('off');
        wantVideo = false;
        rtcPeer = '';
      };

      const ensureLocalStream = async (withVideo) => {
        if (!localStream) {
          localStream = await navigator.mediaDevices.getUserMedia({ audio: true, video: withVideo });
        } else if (withVideo && localStream.getVideoTracks().length === 0) {
          const vStream = await navigator.mediaDevices.getUserMedia({ video: true });
          const vTrack = vStream.getVideoTracks()[0];
          localStream.addTrack(vTrack);
          if (pc) pc.addTrack(vTrack, localStream);
        }
        if (localVid && withVideo) localVid.srcObject = localStream;
        if (withVideo) modal?.classList.add('video-on');
        return localStream;
      };

      const createPc = (peerName) => {
        rtcPeer = peerName;
        if (pc) pc.close();
        pc = new RTCPeerConnection({
          iceServers: [{ urls: 'stun:stun.l.google.com:19302' }]
        });
        pc.onicecandidate = (e) => {
          if (e.candidate) emitRtc('rtc_ice', peerName, { candidate: e.candidate });
        };
        pc.ontrack = (e) => {
          if (remoteVid && e.streams[0]) {
            remoteVid.srcObject = e.streams[0];
            if (e.streams[0].getVideoTracks().length > 0) modal?.classList.add('video-on');
          }
        };
        if (localStream) {
          localStream.getTracks().forEach(t => pc.addTrack(t, localStream));
        }
        return pc;
      };

      const startOffer = async (peerName, withVideo) => {
        try {
          await ensureLocalStream(withVideo);
          const conn = createPc(peerName);
          const offer = await conn.createOffer();
          await conn.setLocalDescription(offer);
          emitRtc('rtc_offer', peerName, { sdp: offer, video: withVideo });
        } catch (err) {
          if (typeof rdarToast === 'function') {
            rdarToast('Cámara / Micro', 'No se pudo acceder al dispositivo', 'error', 3500);
          }
        }
      };

      // Conectar botón de Videollamada en la cabecera del DM
      const hdrVideo = document.getElementById('dmHdrVideoBtn');
      if (hdrVideo) {
        hdrVideo.onclick = () => {
          const title = (document.getElementById('activeChannelTitle')?.textContent || '').trim();
          if (title.startsWith('@') && typeof window.rdarOpenCall === 'function') {
            wantVideo = true;
            window.rdarOpenCall(title.slice(1), false);
          }
        };
      }

      // Toggle de cámara durante la llamada
      if (camBtn) {
        camBtn.onclick = async () => {
          const peerName = (document.getElementById('callPeerName')?.textContent || '').trim();
          if (!localStream || localStream.getVideoTracks().length === 0) {
            try {
              await ensureLocalStream(true);
              if (peerName) await startOffer(peerName, true);
              camBtn.classList.remove('off');
            } catch {
              if (typeof rdarToast === 'function') rdarToast('Cámara', 'Permiso denegado o sin webcam', 'error', 3000);
            }
          } else {
            const vTrack = localStream.getVideoTracks()[0];
            vTrack.enabled = !vTrack.enabled;
            camBtn.classList.toggle('off', !vTrack.enabled);
          }
        };
      }

      if (micBtn) {
        micBtn.addEventListener('click', () => {
          if (!localStream) return;
          const aTrack = localStream.getAudioTracks()[0];
          if (aTrack) aTrack.enabled = !aTrack.enabled;
        });
      }

      if (acceptBtn) {
        acceptBtn.addEventListener('click', async () => {
          const peerName = (document.getElementById('callPeerName')?.textContent || '').trim();
          if (peerName) await startOffer(peerName, wantVideo);
        });
      }

      if (hangBtn) {
        hangBtn.addEventListener('click', stopMediaAndPc);
      }

      // Escuchar señales WebRTC en el WebSocket
      const hookRtcWs = () => {
        if (typeof ws === 'undefined' || !ws.onmessage || ws.__rtcHooked) return;
        ws.__rtcHooked = true;
        const prev = ws.onmessage;
        ws.onmessage = async (e) => {
          try {
            const d = JSON.parse(e.data);
            if (d.type === 'chat' && d.text) {
              const p = JSON.parse(d.text);
              if (p && p.__r10 && p.kind) {
                const me = getMyName().toLowerCase();
                const to = (p.to || '').toLowerCase();
                const from = (p.from || d.user || '').trim();
                if (to !== me || !from) return prev.call(ws, e);

                if (p.kind === 'call_accept' && wantVideo) {
                  await startOffer(from, true);
                  return;
                }
                if (p.kind === 'call_end' || p.kind === 'call_reject') {
                  stopMediaAndPc();
                }
                if (p.kind === 'rtc_offer') {
                  wantVideo = !!p.video;
                  await ensureLocalStream(wantVideo);
                  const conn = createPc(from);
                  await conn.setRemoteDescription(new RTCSessionDescription(p.sdp));
                  const answer = await conn.createAnswer();
                  await conn.setLocalDescription(answer);
                  emitRtc('rtc_answer', from, { sdp: answer });
                  return;
                }
                if (p.kind === 'rtc_answer' && pc) {
                  await pc.setRemoteDescription(new RTCSessionDescription(p.sdp));
                  return;
                }
                if (p.kind === 'rtc_ice' && pc && p.candidate) {
                  await pc.addIceCandidate(new RTCIceCandidate(p.candidate));
                  return;
                }
              }
            }
          } catch {}
          return prev.call(ws, e);
        };
      };
      setInterval(hookRtcWs, 400);
    })();
  </script>
"""

if "ws.__rtcHooked" not in text:
    text = text.replace("</body>", video_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Videollamadas WebRTC (audio + vídeo P2P) instaladas.")
