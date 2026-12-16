# web.py — a tela de visual novel: moldura de janela, fundo
# procedural, silhueta da personagem e caixa de diálogo clássica
# (nome em placa, texto que avança no clique, escolhas no meio da
# tela). Objeto único do 876.
PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 876 — Visual Novels</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, "Times New Roman", serif; color:#f7e8f0;
    background:linear-gradient(#241631, #170e20); min-height:100vh; padding:26px 16px 48px; }
  header { text-align:center; margin-bottom:18px; }
  h1 { margin:0; font-size:34px; letter-spacing:2px; }
  .sub { font-style:italic; color:#d8c7e8; margin:6px 0 0; }
  .janela { max-width:920px; margin:0 auto; border:10px solid #4a2f4f; border-radius:14px;
    box-shadow:0 22px 48px rgba(0,0,0,.55), inset 0 0 0 3px #d8a8c8; overflow:hidden;
    background:#2b1d33; }
  .barra { display:flex; gap:8px; align-items:center; background:#4a2f4f;
    padding:7px 14px; font-size:14px; }
  .bolinha { width:12px; height:12px; border-radius:50%; }
  .tela { position:relative; aspect-ratio: 16/9; background-size:cover; background-position:center;
    cursor:pointer; }
  .personagem { position:absolute; bottom:118px; left:50%; transform:translateX(-50%);
    width:170px; filter:drop-shadow(0 10px 14px rgba(0,0,0,.45)); }
  .escolhas { position:absolute; inset:0; display:none; flex-direction:column;
    align-items:center; justify-content:center; gap:12px; background:rgba(23,14,32,.45); }
  .escolhas button { font-family:inherit; font-size:17px; min-width:340px; cursor:pointer;
    background:rgba(43,29,51,.92); color:#f7e8f0; border:2px solid #e88bb0;
    border-radius:24px; padding:11px 22px; }
  .escolhas button:hover { background:#e88bb0; color:#2b1d33; }
  .dialogo { position:absolute; left:22px; right:22px; bottom:18px;
    background:rgba(23,14,32,.88); border:2px solid rgba(216,168,200,.75);
    border-radius:12px; padding:20px 22px 14px; min-height:104px; }
  .nome { position:absolute; top:-15px; left:18px; background:#e88bb0; color:#2b1d33;
    font-weight:bold; padding:3px 18px; border-radius:14px; font-size:15px; }
  .fala { font-size:18.5px; line-height:1.55; margin:2px 0 0; }
  .avanco { text-align:right; color:#e88bb0; animation:pulsa 1.2s infinite; }
  @keyframes pulsa { 50% { opacity:.25; } }
  .controles { display:flex; gap:10px; justify-content:center; margin-top:16px; flex-wrap:wrap; }
  button.ctl { font-family:inherit; font-size:15px; cursor:pointer; border-radius:20px;
    border:2px solid #e88bb0; background:transparent; color:#f7e8f0; padding:7px 18px; }
  button.ctl:hover { background:#e88bb0; color:#2b1d33; }
  .ferramentas { max-width:920px; margin:26px auto 0; }
  textarea { width:100%; min-height:110px; border-radius:8px; border:1.5px solid #8a5a8a;
    background:#170e20; color:#f7e8f0; font-family:ui-monospace,monospace;
    font-size:13px; padding:10px; }
  #parecer { white-space:pre-wrap; background:rgba(255,255,255,.06);
    border-radius:8px; padding:12px 16px; }
  footer { text-align:center; color:#b89cc8; margin-top:26px; font-size:14px; }
  code { color:#f5c86e; }
</style>
</head>
<body>
<header>
  <h1 id="titulo">Visual Novels</h1>
  <p class="sub">ARA 876 · romances visuais do roteiro à arte — clique na tela para avançar</p>
</header>
<div class="janela">
  <div class="barra">
    <span class="bolinha" style="background:#e88bb0"></span>
    <span class="bolinha" style="background:#f5c86e"></span>
    <span class="bolinha" style="background:#9fe8b0"></span>
    <span id="cena-nome">cena —</span>
  </div>
  <div class="tela" id="tela" role="button" aria-label="Avançar diálogo">
    <svg class="personagem" viewBox="0 0 170 300" aria-hidden="true">
      <ellipse cx="85" cy="66" rx="40" ry="48" fill="#f2c9a8"/>
      <path d="M40 70 Q34 8 85 6 Q136 8 130 70 L138 150 Q112 128 85 132 Q58 128 32 150 Z" fill="#5b3a4a"/>
      <circle cx="70" cy="68" r="4.5" fill="#2b1d33"/>
      <circle cx="100" cy="68" r="4.5" fill="#2b1d33"/>
      <path d="M74 90 Q85 97 96 90" fill="none" stroke="#b05a6e" stroke-width="3" stroke-linecap="round"/>
      <path d="M38 300 Q44 170 85 158 Q126 170 132 300 Z" fill="#7a4a6e"/>
      <path d="M64 166 L85 196 L106 166 L96 158 L85 172 L74 158 Z" fill="#f7e8f0"/>
    </svg>
    <div class="escolhas" id="escolhas"></div>
    <div class="dialogo">
      <span class="nome" id="nome">—</span>
      <p class="fala" id="fala">Carregando o roteiro…</p>
      <div class="avanco" id="avanco">▼</div>
    </div>
  </div>
</div>
<div class="controles">
  <button class="ctl" id="btn-recomecar" type="button">Recomeçar a história</button>
  <button class="ctl" id="btn-fundo" type="button">Trocar o fundo da cena</button>
</div>
<section class="ferramentas">
  <h2>Analisador de roteiro</h2>
  <p>Cole seu roteiro em JSON (cenas, personagens, fundos, falas, escolhas) e receba duração estimada, participação de cada personagem e problemas estruturais — tudo local.</p>
  <textarea id="entrada" spellcheck="false" aria-label="Roteiro em JSON">{"titulo":"Minha VN","inicio":"a","personagens":["Ana"],"fundos":["praia"],"cenas":[{"id":"a","titulo":"Começo","fundo":"praia","falas":[{"personagem":"Ana","texto":"O mar chamou."}],"escolhas":[],"final":true}]}</textarea>
  <p><button class="ctl" id="btn-analisar" type="button">Analisar roteiro</button></p>
  <div id="parecer">O parecer aparece aqui.</div>
</section>
<footer>100% local em <code>127.0.0.1:8760</code> · API: <code>/api/health</code> · <code>/api/demo</code> · <code>POST /api/analisar</code> · <code>/api/fundo.svg?tipo=praia</code></footer>
<script>
let roteiro = null, cenaAtual = null, falaAtual = 0;
const fundos = ['praia','por-do-sol','floresta','cidade','escola','quarto','cafe','chuva'];
let fundoExtra = 0;
function cenaPorId(id) { return roteiro.cenas.find(function(c){ return c.id === id; }); }
function mostrarFala() {
  const cena = cenaAtual;
  document.getElementById('cena-nome').textContent = cena.titulo || cena.id;
  const fundo = fundoExtra ? fundos[fundoExtra % fundos.length] : (cena.fundo || 'quarto');
  document.getElementById('tela').style.backgroundImage =
    'url("/api/fundo.svg?tipo=' + encodeURIComponent(fundo) + '")';
  const fala = cena.falas[falaAtual];
  document.getElementById('nome').textContent = fala ? (fala.personagem || 'Narração') : '—';
  document.getElementById('fala').textContent = fala ? fala.texto : '';
  document.getElementById('avanco').style.visibility =
    (falaAtual < cena.falas.length - 1 || (cena.escolhas || []).length) ? 'visible' : 'hidden';
  document.getElementById('escolhas').style.display = 'none';
}
function mostrarEscolhas() {
  const caixa = document.getElementById('escolhas');
  caixa.innerHTML = '';
  cenaAtual.escolhas.forEach(function(e) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = e.texto;
    b.addEventListener('click', function(ev) {
      ev.stopPropagation();
      cenaAtual = cenaPorId(e.para);
      falaAtual = 0;
      mostrarFala();
    });
    caixa.appendChild(b);
  });
  caixa.style.display = 'flex';
}
function avancar() {
  if (!cenaAtual) return;
  if (falaAtual < cenaAtual.falas.length - 1) { falaAtual += 1; mostrarFala(); return; }
  if ((cenaAtual.escolhas || []).length) { mostrarEscolhas(); return; }
  if (cenaAtual.final) {
    document.getElementById('nome').textContent = 'Fim';
    document.getElementById('fala').textContent = '— fim da história. Obrigado por jogar! —';
    document.getElementById('avanco').style.visibility = 'hidden';
    return;
  }
  const i = roteiro.cenas.indexOf(cenaAtual);
  if (i + 1 < roteiro.cenas.length) { cenaAtual = roteiro.cenas[i + 1]; falaAtual = 0; mostrarFala(); }
}
document.getElementById('tela').addEventListener('click', avancar);
document.getElementById('btn-recomecar').addEventListener('click', function() {
  if (!roteiro) return;
  cenaAtual = cenaPorId(roteiro.inicio || roteiro.cenas[0].id);
  falaAtual = 0; fundoExtra = 0; mostrarFala();
});
document.getElementById('btn-fundo').addEventListener('click', function() {
  fundoExtra += 1; mostrarFala();
});
fetch('/api/demo').then(function(r){ return r.json(); }).then(function(d) {
  roteiro = d.roteiro;
  document.getElementById('titulo').textContent = roteiro.titulo;
  cenaAtual = cenaPorId(roteiro.inicio || roteiro.cenas[0].id);
  mostrarFala();
}).catch(function() {
  document.getElementById('fala').textContent = 'Não consegui carregar o roteiro da demo.';
});
document.getElementById('btn-analisar').addEventListener('click', function() {
  let corpo;
  try { corpo = JSON.parse(document.getElementById('entrada').value); }
  catch (e) { document.getElementById('parecer').textContent = 'JSON inválido: ' + e.message; return; }
  fetch('/api/analisar', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(corpo) })
    .then(function(r){ return r.json(); })
    .then(function(a) {
      let texto = '"' + a.titulo + '": ' + a.cenas + ' cenas, ' + a.falas + ' falas, ' +
        a.palavras + ' palavras, duração estimada ' + a.duracao + '.';
      texto += '\\nPersonagens: ' + Object.keys(a.personagens).map(function(n) {
        return n + ' ' + a.personagens[n].falas + ' falas (' + a.personagens[n].participacao + '%)';
      }).join(' · ');
      texto += a.problemas.length ? '\\nProblemas:\\n' + a.problemas.map(function(p){ return '  ! ' + p; }).join('\\n')
                                   : '\\nRoteiro são.';
      document.getElementById('parecer').textContent = texto;
    })
    .catch(function(){ document.getElementById('parecer').textContent = 'Erro ao analisar.'; });
});
</script>
</body>
</html>
"""
