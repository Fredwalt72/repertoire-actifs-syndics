import json, datetime

import os
BASE = os.path.dirname(os.path.abspath(__file__))
offres = json.load(open(os.path.join(BASE, 'offres.json'), encoding='utf-8'))
data_js = json.dumps(offres, ensure_ascii=False)

html = r'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Actifs de faillite à vendre au Québec — Répertoire des actifs des syndics</title>
<meta name="description" content="Tous les actifs de faillite présentement à vendre au Québec, regroupés en un seul endroit : appels d'offres et ventes des syndics autorisés en insolvabilité — immeubles, terrains, fonds de commerce, équipements, véhicules. Mis à jour chaque jour, avec liens vers les offres officielles.">
<link rel="canonical" href="https://fredwalt72.github.io/repertoire-actifs-syndics/">
<meta property="og:type" content="website">
<meta property="og:title" content="Actifs de faillite à vendre au Québec — Répertoire des actifs des syndics">
<meta property="og:description" content="Immeubles, terrains, fonds de commerce, équipements et véhicules vendus par les syndics du Québec : tous les appels d'offres ouverts, au même endroit, mis à jour chaque jour.">
<meta property="og:url" content="https://fredwalt72.github.io/repertoire-actifs-syndics/">
<meta property="og:locale" content="fr_CA">
<style>
:root{--bg:#f6f7f9;--surface:#fff;--muted-bg:#eef1f4;--text:#1c2530;--muted:#5b6a78;--border:#d8dee5;--accent:#0a5c6e;--on-accent:#fff}
@media (prefers-color-scheme: dark){:root{--bg:#12181d;--surface:#1b232a;--muted-bg:#232e37;--text:#e8edf1;--muted:#9db0bf;--border:#33414d;--accent:#3d9db5;--on-accent:#0b1418}}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text)}
.wrap{max-width:880px;margin:0 auto;padding:20px 14px 40px}
header h1{margin:0 0 4px;font-size:23px}
header p{margin:0;color:var(--muted);font-size:14px;line-height:1.5}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 6px}
.filters label{display:flex;flex-direction:column;gap:3px;font-size:11px;color:var(--muted);flex:1 1 140px}
.filters select,.filters input{padding:8px;border:1px solid var(--border);border-radius:8px;background:var(--surface);color:var(--text);font-size:14px;width:100%}
.count{font-size:13px;color:var(--muted);margin:6px 0 12px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:14px 16px;margin-bottom:10px}
.card h3{margin:0 0 6px;font-size:16px;line-height:1.35}
.meta{font-size:13px;color:var(--muted);line-height:1.55}
.meta b{color:var(--text)}
.badges{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.badge{font-size:11px;padding:2px 8px;border-radius:99px;border:1px solid var(--border);background:var(--muted-bg)}
.badge.urgent{border-color:#c0392b;color:#c0392b;font-weight:600}
.badge.soon{border-color:#d4820a;color:#d4820a;font-weight:600}
.row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-top:8px}
.price{font-size:16px;font-weight:700}
.price small{font-weight:400;color:var(--muted);font-size:11px;display:block}
a.btn{display:inline-block;padding:8px 13px;border-radius:8px;background:var(--accent);color:var(--on-accent);text-decoration:none;font-size:13px;font-weight:600}
button.itemsbtn{margin-top:10px;padding:6px 10px;border-radius:8px;border:1px solid var(--border);background:var(--muted-bg);color:var(--text);font-size:13px;cursor:pointer}
ul.items{margin:8px 0 2px;padding-left:20px;font-size:13px;line-height:1.55}
.empty{padding:22px;text-align:center;color:var(--muted)}
footer{margin-top:26px;font-size:12px;color:var(--muted);line-height:1.6;border-top:1px solid var(--border);padding-top:14px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Répertoire des actifs des syndics du Québec</h1>
    <p>Index des actifs présentement offerts en vente par les syndics autorisés en insolvabilité au Québec. Le détail complet de chaque offre — documents, conditions et soumission — se trouve sur le site du syndic responsable. Mise à jour : __DATE__.</p>
  </header>
  <div class="filters">
    <label>Type de bien<select id="f-type"></select></label>
    <label>Région<select id="f-region"></select></label>
    <label>Syndic<select id="f-syndic"></select></label>
    <label>Évaluation<select id="f-eval">
      <option value="">Toutes</option><option value="np">Non publiée</option>
      <option value="a">Moins de 25 000 $</option><option value="b">25 000 $ à 100 000 $</option>
      <option value="c">100 000 $ à 500 000 $</option><option value="d">Plus de 500 000 $</option>
    </select></label>
    <label>Tri<select id="f-tri">
      <option value="date">Date limite (la plus proche)</option>
      <option value="desc">Évaluation (la plus élevée)</option>
      <option value="asc">Évaluation (la plus basse)</option>
    </select></label>
    <label>Mot-clé<input id="f-q" type="text" placeholder="Ex. génératrice, compresseur, TigerCat…"></label>
  </div>
  <div class="count" id="count"></div>
  <div id="list"></div>
  <footer>
    Ce répertoire est un index de recherche : il regroupe des renseignements publiés par les syndics et pointe vers leurs offres officielles. Il ne vend rien et ne remplace pas les documents du syndic. Les biens sont vendus selon les conditions de chaque syndic, habituellement « tels quels, sans garantie ». Vérifiez toujours la date limite et les conditions sur la page du syndic avant de soumissionner.
  </footer>
</div>
<script>
const OFFRES = __DATA__;
const AUJ = new Date(); AUJ.setHours(0,0,0,0);
const MOIS = ['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'];
const state = {type:'', region:'', syndic:'', eval:'', tri:'date', q:'', open:[]};
function fmtDate(iso){ if(!iso) return null; const d=new Date(iso+'T00:00:00'); return d.getDate()+' '+MOIS[d.getMonth()]+' '+d.getFullYear(); }
function jours(iso){ if(!iso) return null; return Math.round((new Date(iso+'T00:00:00')-AUJ)/86400000); }
function fmtPrix(n){ return n==null?null:n.toLocaleString('fr-CA')+' $'; }
function uniq(key){ return [...new Set(OFFRES.map(o=>o[key]).filter(Boolean))].sort(); }
function fillSelect(id, vals, allLabel){ const s=document.getElementById(id); s.innerHTML='<option value="">'+allLabel+'</option>'+vals.map(v=>'<option value="'+v+'">'+v+'</option>').join(''); }
fillSelect('f-type', uniq('type'), 'Tous les types');
fillSelect('f-region', uniq('region'), 'Toutes les régions');
fillSelect('f-syndic', uniq('syndic'), 'Tous les syndics');
function esc(s){ return (s==null?'':String(s)).replace(/&/g,'&amp;').replace(/</g,'&lt;'); }
function render(){
  let list = OFFRES.map((o,i)=>({o:o, idx:i})).filter(({o})=>{
    if(state.type && o.type!==state.type) return false;
    if(state.region && o.region!==state.region) return false;
    if(state.syndic && o.syndic!==state.syndic) return false;
    if(state.eval){
      if(state.eval==='np' && o.evaluation!==null) return false;
      if(state.eval==='a' && !(o.evaluation!==null && o.evaluation<25000)) return false;
      if(state.eval==='b' && !(o.evaluation!==null && o.evaluation>=25000 && o.evaluation<100000)) return false;
      if(state.eval==='c' && !(o.evaluation!==null && o.evaluation>=100000 && o.evaluation<=500000)) return false;
      if(state.eval==='d' && !(o.evaluation!==null && o.evaluation>500000)) return false;
    }
    if(state.q){ const hay=((o.titre||'')+' '+(o.entreprise||'')+' '+(o.ville||'')+' '+(o.syndic||'')+' '+((o.items||[]).join(' '))).toLowerCase(); if(!hay.includes(state.q.toLowerCase())) return false; }
    return true;
  });
  list.sort((x,y)=>{ const a=x.o, b=y.o;
    if(state.tri==='desc') return (b.evaluation||-1)-(a.evaluation||-1);
    if(state.tri==='asc') return (a.evaluation==null?Infinity:a.evaluation)-(b.evaluation==null?Infinity:b.evaluation);
    const da=a.dateLimite||'9999', db=b.dateLimite||'9999'; return da<db?-1:da>db?1:0;
  });
  document.getElementById('count').textContent = list.length+' lot'+(list.length>1?'s':'')+' affiché'+(list.length>1?'s':'')+' sur '+OFFRES.length+' ouverts au Québec';
  const el = document.getElementById('list');
  if(!list.length){ el.innerHTML='<div class="empty">Aucun lot ne correspond à ces critères.</div>'; return; }
  el.innerHTML = list.map(({o, idx})=>{
    const j = jours(o.dateLimite);
    let dateBadge='';
    if(o.dateLimite){ const cls = j<=2?'badge urgent':(j<=7?'badge soon':'badge'); const lbl = j<0?'Date passée':(j===0?"Ferme aujourd'hui":(j===1?'Ferme demain':'Ferme dans '+j+' jours')); dateBadge='<span class="'+cls+'">Limite : '+fmtDate(o.dateLimite)+' — '+lbl+'</span>'; }
    else { dateBadge='<span class="badge">Gré à gré — pas de date limite</span>'; }
    const lieu = [o.ville, o.region].filter(Boolean).join(' · ');
    const items = o.items || [];
    const isOpen = state.open.includes(idx);
    let itemsHtml = '';
    if(items.length){
      itemsHtml = '<div><button type="button" class="itemsbtn" data-toggle="'+idx+'">'+(isOpen?'Masquer les items':'Voir les items ('+items.length+')')+'</button>'
        + (isOpen ? '<ul class="items">'+items.map(it=>'<li>'+esc(it)+'</li>').join('')+'</ul>' : '') + '</div>';
    }
    return '<div class="card"><h3>'+esc(o.titre)+'</h3>'
      +'<div class="badges"><span class="badge">'+esc(o.type)+'</span><span class="badge">'+esc(o.mode)+'</span>'+dateBadge+'</div>'
      +'<div class="meta">'+(o.entreprise?'<b>'+esc(o.entreprise)+'</b><br>':'')+(lieu?esc(lieu)+'<br>':'')+'Syndic : '+esc(o.syndic)+'</div>'
      + itemsHtml
      +'<div class="row"><div class="price">'+(o.evaluation!=null?fmtPrix(o.evaluation):'—')+'<small>'+(o.evaluation!=null?'Évaluation du syndic':'Évaluation non publiée')+'</small></div>'
      +'<a class="btn" href="'+o.url+'" target="_blank" rel="noopener">Voir l’offre chez le syndic</a></div></div>';
  }).join('');
  el.querySelectorAll('[data-toggle]').forEach(btn=>{
    btn.addEventListener('click', ()=>{
      const i = parseInt(btn.getAttribute('data-toggle'), 10);
      const k = state.open.indexOf(i);
      if(k>=0) state.open.splice(k,1); else state.open.push(i);
      render();
    });
  });
}
document.getElementById('f-type').addEventListener('change', e=>{ state.type=e.target.value; render(); });
document.getElementById('f-region').addEventListener('change', e=>{ state.region=e.target.value; render(); });
document.getElementById('f-syndic').addEventListener('change', e=>{ state.syndic=e.target.value; render(); });
document.getElementById('f-eval').addEventListener('change', e=>{ state.eval=e.target.value; render(); });
document.getElementById('f-tri').addEventListener('change', e=>{ state.tri=e.target.value; render(); });
document.getElementById('f-q').addEventListener('input', e=>{ state.q=e.target.value; render(); });
render();
</script>
</body>
</html>'''

MOIS_FR = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
aujourdhui = datetime.date.today()
date_fr = f"{aujourdhui.day} {MOIS_FR[aujourdhui.month-1]} {aujourdhui.year}"
html = html.replace('__DATA__', data_js).replace('__DATE__', date_fr)
out = os.path.join(BASE, 'index.html')
open(out, 'w', encoding='utf-8').write(html)
print('page écrite:', out, len(html), 'caractères | lots:', html.count('"dateLimite"'))
