// Capa de gráficos compartida para los 4 estilos de Guineo Animación
const UI = (() => {
  const css = `
  @font-face{font-family:Anton;src:url(Anton.ttf)}
  #ui{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;font-family:Anton;overflow:hidden}
  #ui *{box-sizing:border-box}
  .tag{position:absolute;left:60px;top:70px;background:#7ed321;color:#0b0b0b;font-size:34px;padding:6px 18px;letter-spacing:2px;border:4px solid #0b0b0b}
  .h{position:absolute;left:60px;top:150px;width:960px;color:#fff;font-size:88px;line-height:1.12;text-shadow:0 6px 0 rgba(0,0,0,.55)}
  .h span{display:inline-block;margin-right:20px;transform-origin:50% 80%}
  .h span.k{background:#ffd200;color:#111;padding:0 14px;text-shadow:none}
  .handle{position:absolute;right:50px;bottom:56px;color:#fff;font-family:'Inter';font-weight:800;font-size:28px;letter-spacing:1px;text-shadow:0 2px 6px rgba(0,0,0,.7)}
  .card{position:absolute;color:#fff;text-align:center}
  .big{font-size:190px;line-height:1}
  .lab{font-family:'Inter';font-weight:800;font-size:38px;letter-spacing:3px}
  .chip{position:absolute;left:0;font-size:58px;padding:10px 30px}
  .bar{width:860px;height:70px;margin:20px auto 0;position:relative}
  .bar i{position:absolute;left:0;top:0;bottom:0}
  .bar b{position:absolute;left:50%;top:-24px;bottom:-24px;width:6px;background:#fff}
  .stamp{display:inline-block;font-size:70px;padding:6px 30px;border:8px solid #e53935;color:#e53935;transform:rotate(-8deg)}
  .cand{position:absolute;width:430px;padding:28px 20px}
  .cand .n{font-size:54px;line-height:1.05}
  .cand .b{display:inline-block;margin-top:16px;font-size:70px;padding:4px 36px;background:#ffd200;color:#111}
  .btn{display:inline-block;width:380px;font-size:150px;line-height:1.25;margin:0 20px}
  .flash{position:absolute;inset:0;background:#fff}
  /* temas */
  .cine .panel{background:linear-gradient(180deg,rgba(14,18,40,.78),rgba(5,6,16,.86));border:3px solid rgba(255,210,0,.85);border-radius:28px;box-shadow:0 0 50px rgba(255,190,0,.35),inset 0 0 40px rgba(255,210,0,.12)}
  .cine .big{color:#ffd200;text-shadow:0 0 40px rgba(255,200,0,.7)}
  .cine .bar{background:rgba(255,255,255,.15);border-radius:40px;overflow:hidden}.cine .bar i{background:linear-gradient(90deg,#ffb300,#ffe14d);box-shadow:0 0 30px #ffc400}
  .cine .chip{background:rgba(10,12,30,.85);border:3px solid #ffd200;color:#ffd200;border-radius:16px}
  .cine .btn.si{color:#57e36b;border:6px solid #57e36b}.cine .btn.no{color:#ff5252;border:6px solid #ff5252}
  .ilus .panel{background:linear-gradient(160deg,rgba(60,20,70,.82),rgba(25,10,35,.88));border-radius:36px;box-shadow:0 20px 50px rgba(255,120,50,.35);border-top:6px solid #ff9a3d}
  .ilus .big{color:#ffc400;text-shadow:0 8px 0 #7a3a00}
  .ilus .bar{background:rgba(0,0,0,.4);border-radius:12px}.ilus .bar i{background:linear-gradient(90deg,#ff8a3d,#ffd200);border-radius:12px}
  .ilus .chip{background:#ffc400;color:#2a0f30;border-radius:40px;box-shadow:0 10px 0 #7a3a00}
  .ilus .btn.si{background:#2fbf4a;color:#fff;border-radius:40px;box-shadow:0 14px 0 #136b25}.ilus .btn.no{background:#e53935;color:#fff;border-radius:40px;box-shadow:0 14px 0 #7d1513}
  .papel .panel{background:#fbf5e6;color:#3a2a20;border-radius:6px;box-shadow:14px 18px 0 rgba(70,40,25,.35);border:3px solid #3a2a20}
  .papel .card{color:#3a2a20}.papel .big{color:#d89b00;-webkit-text-stroke:5px #3a2a20}
  .papel .bar{background:#e9dcc0;border:4px solid #3a2a20}.papel .bar i{background:#ffc400}.papel .bar b{background:#3a2a20}
  .papel .chip{background:#fbf5e6;color:#3a2a20;border:4px solid #3a2a20;box-shadow:10px 12px 0 rgba(70,40,25,.35)}
  .papel .btn{background:#fbf5e6;border:5px solid #3a2a20;box-shadow:12px 14px 0 rgba(70,40,25,.35)}.papel .btn.si{color:#2a9d3a}.papel .btn.no{color:#d32f2f}
  .papel .cand .n{color:#3a2a20}
  .mini .panel{background:rgba(255,255,255,.94);color:#16202c;border-radius:30px;box-shadow:0 24px 60px rgba(0,40,80,.3);border-top:14px solid #ffc400}
  .mini .card{color:#16202c}.mini .big{color:#16202c}
  .mini .bar{background:#e3e8ef;border-radius:40px;overflow:hidden}.mini .bar i{background:#ffc400}.mini .bar b{background:#16202c}
  .mini .chip{background:#fff;color:#16202c;border-left:14px solid #ffc400;border-radius:12px;box-shadow:0 12px 30px rgba(0,40,80,.25)}
  .mini .btn{background:#fff;border-radius:30px;box-shadow:0 16px 40px rgba(0,40,80,.3)}.mini .btn.si{color:#2a9d3a}.mini .btn.no{color:#d32f2f}
  .tiza .panel{background:rgba(20,45,34,.85);border:5px dashed #eef0e6;border-radius:18px}.tiza .card,.tiza .h{color:#eef0e6}.tiza .big{color:#ffe36b}
  .tiza .bar{border:4px solid #eef0e6}.tiza .bar i{background:repeating-linear-gradient(45deg,#ffe36b 0 14px,transparent 14px 26px)}.tiza .chip{border:4px dashed #ffe36b;color:#ffe36b;background:rgba(20,45,34,.85)}
  .tiza .btn{border:6px dashed #eef0e6}.tiza .btn.si{color:#8ef08e}.tiza .btn.no{color:#ff8a8a}
  .comic .panel{background:#fff7d6;color:#111;border:7px solid #111;border-radius:0;box-shadow:14px 14px 0 #111}.comic .card{color:#111}.comic .big{color:#e53935;-webkit-text-stroke:5px #111}
  .comic .bar{border:6px solid #111;background:#fff}.comic .bar i{background:#ffd200}.comic .bar b{background:#111}.comic .chip{background:#ffd200;color:#111;border:6px solid #111;box-shadow:10px 10px 0 #111}
  .comic .btn{background:#fff;border:8px solid #111;box-shadow:12px 12px 0 #111}.comic .btn.si{color:#2a9d3a}.comic .btn.no{color:#e53935}
  .mini .h{text-shadow:0 4px 14px rgba(0,30,60,.6)}
  `;
  let G = null, root;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const eo = x => 1 - Math.pow(1 - cl(x), 3);
  const back = x => { x = cl(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const fmt = n => Math.round(n).toLocaleString('es-EC').replace(/,/g, '.');
  function chunks(words) { const n = words.length, k = Math.ceil(n / 5), out = []; let i = 0; for (let c = 0; c < k; c++) { const sz = Math.ceil((n - i) / (k - c)); out.push(words.slice(i, i + sz)); i += sz; } return out; }
  async function init(theme) {
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    root = document.createElement('div'); root.id = 'ui'; root.className = theme; document.body.appendChild(root);
    G = await (await fetch('guion.json')).json();
    G.lineas.forEach(l => { l.ch = chunks(l.palabras); });
    await document.fonts.load('80px Anton');
    return G;
  }
  function scene(t) { let i = G.lineas.findIndex(l => t >= l.ini && t < l.fin); if (i < 0) i = t < G.lineas[0].ini ? 0 : G.lineas.length - 1; const l = G.lineas[i]; return { i, l, lt: t - l.ini, d: l.fin - l.ini }; }
  function headline(t, l) {
    let cur = l.ch[0]; for (const c of l.ch) if (t >= c[0][1] - 0.05) cur = c;
    const key = l.clave.map(k => k.toUpperCase());
    return '<div class="h">' + cur.map(([w, wt]) => {
      const p = cl((t - wt + 0.08) / 0.22); if (p <= 0) return '';
      const W = w.toUpperCase(), k = key.includes(W.replace(/[¿?.,:;!]/g, ''));
      return `<span class="${k ? 'k' : ''}" style="opacity:${p};transform:translateY(${(1 - eo(p)) * 40}px) scale(${0.85 + 0.15 * back(p)})">${W}</span>`;
    }).join('') + '</div>';
  }
  function pop(lt, delay = 0.15) { const p = cl((lt - delay) / 0.45); return `opacity:${cl(p * 2)};transform:translateX(-50%) scale(${back(p)})`; }
  const SC = [];
  SC[0] = (lt, d) => { const v = 4037 * eo((lt - .4) / 2.2); return `<div class="card panel" style="left:540px;top:1290px;width:820px;padding:40px;${pop(lt)}"><div class="big">${fmt(v)}</div><div class="lab">SOCIOS HABILITADOS</div></div>`; };
  SC[1] = (lt, d) => `<div class="card" style="left:540px;top:1260px;${pop(lt, .2)}"><img src="logo.png" style="width:330px;height:330px;border-radius:50%;box-shadow:0 20px 50px rgba(0,0,0,.45);transform:rotate(${(1 - eo(lt / 1.2)) * -180}deg)"><div class="lab" style="margin-top:22px;text-shadow:0 3px 10px rgba(0,0,0,.7)">GUINEO COMUNICACIONES</div></div>`;
  SC[2] = (lt, d, l) => { const sp = l.palabras[l.palabras.length - 1][1] - l.ini + .4, fr = [.12, .45, .72], tx = ['SÁB 26 DIC', '08:30', 'EXPLANADA · MONUMENTAL'];
    return `<div style="position:absolute;left:90px;top:1220px;width:900px;height:460px">` + tx.map((s, i) => { const p = cl((lt - sp * fr[i]) / .35); if (p <= 0) return ''; return `<div class="chip" style="top:${i * 150}px;opacity:${cl(p * 3)};transform:translateY(${(1 - back(p)) * -260}px) rotate(${(i - 1) * 1.5}deg)">${s}</div>`; }).join('') + '</div>'; };
  SC[3] = (lt, d) => { const p = eo((lt - .6) / 2.2); return `<div class="card panel" style="left:540px;top:1290px;width:940px;padding:40px 30px;${pop(lt)}"><div class="lab">MITAD + 1 PARA INSTALAR</div><div class="bar"><i style="width:${p * 50}%"></i><b></b></div><div style="font-size:110px;margin-top:20px">${fmt(2019 * p)} <span style="opacity:.6">/ 4.037</span></div></div>`; };
  SC[4] = (lt, d) => { const p = eo((lt - .3) / 2.0), a = p * 180, s = cl((lt - d * .62) / .25);
    return `<div class="card panel" style="left:540px;top:1230px;width:760px;padding:34px;${pop(lt)}"><div style="width:300px;height:300px;margin:0 auto;border-radius:50%;background:conic-gradient(#ffc400 ${a}deg,rgba(255,255,255,.85) ${a}deg);border:10px solid #111;position:relative"><div style="position:absolute;left:50%;top:50%;width:8px;height:130px;background:#111;transform-origin:50% 0;transform:translate(-50%,0) rotate(${180 + a}deg)"></div></div><div style="font-size:90px;margin-top:14px">+30 MIN</div>${s > 0 ? `<div class="stamp" style="opacity:${s};transform:rotate(-8deg) scale(${2 - s})">2.ª CONVOCATORIA</div>` : ''}</div>`; };
  SC[5] = (lt, d) => { const v = 53 * eo((lt - 1.4) / 1.8); return `<div class="card panel" style="left:540px;top:1260px;width:840px;padding:36px;${pop(lt)}"><div class="lab">MANDATO 2027–2030</div><div class="big" style="color:#ff4d4d;text-shadow:0 0 30px rgba(255,60,60,.5);-webkit-text-stroke:0">${Math.round(v)} M</div><div class="lab">DE PASIVO</div></div>`; };
  const cand = (x, n, b, lt) => { const p = cl(lt / .45); return `<div class="cand card panel" style="left:${x}px;top:1300px;opacity:${cl(p * 2)};transform:translateY(${(1 - back(p)) * 200}px)"><div class="n">${n}</div><div class="b">${b}</div></div>`; };
  SC[6] = (lt) => cand(80, 'RAFAEL<br>VERDUGA', 'SAD', lt - .2);
  SC[7] = (lt) => cand(80, 'RAFAEL<br>VERDUGA', 'SAD', 9) + cand(570, 'LUIS<br>NOBOA', '¿?', lt - .1);
  SC[8] = (lt, d) => { const a = cl((lt - .2) / .4), b = cl((lt - .45) / .4), pul = 1 + Math.sin(lt * 7) * .03;
    return `<div class="card" style="left:540px;top:1330px;transform:translateX(-50%);width:1000px"><div class="btn si" style="opacity:${a};transform:scale(${back(a) * pul})">SÍ</div><div class="btn no" style="opacity:${b};transform:scale(${back(b) * (2 - pul)})">NO</div></div>`; };
  SC[9] = (lt, d) => { const s = cl((lt - .8) / .4); return `<div class="card" style="left:540px;top:1180px;${pop(lt, .1)}"><img src="logo.png" style="width:360px;height:360px;border-radius:50%;box-shadow:0 20px 60px rgba(0,0,0,.5)"><div style="font-size:110px;margin-top:10px;opacity:${s};transform:scale(${back(s)});color:#ffd200;text-shadow:0 6px 0 #111">SÍGUENOS</div></div>`; };
  function render(t) {
    const { i, l, lt, d } = scene(t);
    let h = '<div class="tag">GUINEO ANIMACIÓN</div>' + headline(t, l) + SC[i](lt, d, l) + '<div class="handle">@GUINEOCOMUNICACIONES</div>';
    const f = i > 0 ? cl(1 - lt / .18) : 0; if (f > 0) h += `<div class="flash" style="opacity:${f * .8}"></div>`;
    root.innerHTML = h;
  }
  return { init, render, scene, cl, eo };
})();
