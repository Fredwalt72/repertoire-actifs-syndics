import json, datetime

import os
BASE = os.path.dirname(os.path.abspath(__file__))
offres = json.load(open(os.path.join(BASE, 'offres.json'), encoding='utf-8'))
for o in offres:
    o.setdefault('typeVente', 'Vente de syndic')
# Pilote encans (Continental) : objets sans prix, lien sortant seulement.
# Fraîcheur : tout objet dont la date de fin est passée disparaît de la page.
auj = datetime.date.today().isoformat()
for nom in ('encans.json', 'encans-vortex.json', 'taxes.json'):
    chemin_encans = os.path.join(BASE, nom)
    if os.path.exists(chemin_encans):
        offres += [o for o in json.load(open(chemin_encans, encoding='utf-8'))
                   if (o.get('dateLimite') or '9999') >= auj]
data_js = json.dumps(offres, ensure_ascii=False)

html = r'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Encans, faillites et ventes pour taxes au Québec — adjuger.ca</title>
<meta name="description" content="Encans, ventes de syndics de faillite et ventes pour taxes au Québec, regroupés au même endroit : immeubles, terrains, fonds de commerce, équipements, véhicules et objets aux encans. Mis à jour du lundi au vendredi, avec liens vers les offres officielles des syndics et des encanteurs.">
<link rel="canonical" href="https://adjuger.ca/">
<link rel="icon" type="image/png" href="/logo.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="adjuger.ca">
<meta property="og:title" content="adjuger.ca — les encans et faillites du Québec, au même endroit">
<meta property="og:description" content="__NB__ fiches : objets aux encans, actifs de faillite vendus par les syndics et ventes pour taxes, partout au Québec. Cherchez un objet, cliquez, et vous arrivez chez le syndic ou l'encanteur. Mis à jour du lundi au vendredi.">
<meta property="og:url" content="https://adjuger.ca/">
<meta property="og:locale" content="fr_CA">
<meta property="og:image" content="https://adjuger.ca/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Logo adjuger.ca : une main fermée lève une pancarte adjuger.ca">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="adjuger.ca — les encans et faillites du Québec, au même endroit">
<meta name="twitter:description" content="Objets aux encans, actifs de faillite et ventes pour taxes au Québec, au même endroit.">
<meta name="twitter:image" content="https://adjuger.ca/og-image.png">
<style>
:root{--bg:#f6f7f9;--surface:#fff;--muted-bg:#eef1f4;--text:#1c2530;--muted:#5b6a78;--border:#d8dee5;--accent:#0a5c6e;--on-accent:#fff}
@media (prefers-color-scheme: dark){:root{--bg:#12181d;--surface:#1b232a;--muted-bg:#232e37;--text:#e8edf1;--muted:#9db0bf;--border:#33414d;--accent:#3d9db5;--on-accent:#0b1418}}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text)}
.wrap{max-width:880px;margin:0 auto;padding:20px 14px 40px}
header{display:flex;gap:14px;align-items:center;margin-bottom:6px}
header img.logo{width:76px;height:76px;border-radius:14px;background:#fff;flex:0 0 auto}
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
.bandeau{background:#fff3d6;border:1px solid #e3b341;color:#5b4300;border-radius:10px;padding:12px 14px;font-size:14px;line-height:1.5;margin:0 0 14px}
@media (prefers-color-scheme:dark){.bandeau{background:#3a2f10;border-color:#8a6d1f;color:#f3d98b}}
footer{margin-top:26px;font-size:12px;color:var(--muted);line-height:1.6;border-top:1px solid var(--border);padding-top:14px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <img class="logo" src="/logo.png" alt="Logo adjuger.ca" width="76" height="76">
    <div>
    <h1>Répertoire des actifs des syndics du Québec</h1>
    <p>Index des actifs présentement offerts en vente au Québec : ventes de syndics autorisés en insolvabilité et objets aux encans. Cherchez un objet, filtrez par type de vente, catégorie et région. Le prix et les conditions se trouvent chez le syndic ou l'encanteur, en cliquant. Mise à jour : __DATE__.</p>
    </div>
  </header>
  <div class="bandeau">🏛️ <b>Ventes pour taxes.</b> Les quelques ventes déjà annoncées sont fichées ci-dessous, dans le filtre « Vente pour taxes ». Les listes d'immeubles ne sont pas encore affichées par les municipalités et les MRC ; elles seront publiées ici dès qu'elles les auront affichées, surtout au printemps.</div>
  <div class="filters">
    <label style="flex:1 1 100%">Que cherchez-vous ?<input id="f-q" type="search" placeholder="Ex. génératrice, compresseur, haut-parleur, camion…"></label>
    <label>Type de vente<select id="f-vente">
      <option value="">Tous les types de vente</option>
      <option value="Vente de syndic">Vente de syndic</option>
      <option value="Vente par encan">Vente par encan</option>
      <option value="Appel d'offres">Appel d'offres</option>
      <option value="Vente pour taxes">Vente pour taxes</option>
    </select></label>
    <label>Catégorie<select id="f-type"></select></label>
    <label>Région<select id="f-region"></select></label>
    <label>Syndic / encanteur<select id="f-syndic"></select></label>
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
  </div>
  <div class="count" id="count"></div>
  <div id="list"></div>
  <footer>
    Ce répertoire est un index de recherche : il regroupe des renseignements publiés par les syndics et les encanteurs et pointe vers leurs offres officielles. Il ne vend rien, n'affiche aucun prix d'encan et ne remplace pas les documents du vendeur. Les biens sont vendus selon les conditions de chaque syndic ou encanteur, habituellement « tels quels, sans garantie ». Vérifiez toujours la date limite et les conditions sur la page officielle avant de soumissionner ou de miser.
  </footer>
</div>
<script>
const OFFRES = __DATA__;
const AUJ = new Date(); AUJ.setHours(0,0,0,0);
const MOIS = ['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'];
const state = {type:'', region:'', syndic:'', eval:'', tri:'date', q:'', vente:'', open:[], limite:50};
function fmtDate(iso){ if(!iso) return null; const d=new Date(iso+'T00:00:00'); return d.getDate()+' '+MOIS[d.getMonth()]+' '+d.getFullYear(); }
function jours(iso){ if(!iso) return null; return Math.round((new Date(iso+'T00:00:00')-AUJ)/86400000); }
function fmtPrix(n){ return n==null?null:n.toLocaleString('fr-CA')+' $'; }
function uniq(key){ return [...new Set(OFFRES.map(o=>o[key]).filter(Boolean))].sort(); }
function fillSelect(id, vals, allLabel){ const s=document.getElementById(id); s.innerHTML='<option value="">'+allLabel+'</option>'+vals.map(v=>'<option value="'+v+'">'+v+'</option>').join(''); }
fillSelect('f-type', uniq('type'), 'Toutes les catégories');
fillSelect('f-region', uniq('region'), 'Toutes les régions');
fillSelect('f-syndic', uniq('syndic'), 'Tous');
function esc(s){ return (s==null?'':String(s)).replace(/&/g,'&amp;').replace(/</g,'&lt;'); }
function render(){
  let list = OFFRES.map((o,i)=>({o:o, idx:i})).filter(({o})=>{
    if(state.vente && o.typeVente!==state.vente) return false;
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
    if(state.q){ const norm=s=>(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(); const hay=norm((o.titre||'')+' '+(o.entreprise||'')+' '+(o.ville||'')+' '+(o.syndic||'')+' '+(o.type||'')+' '+((o.items||[]).join(' '))); if(!state.q.split(/\s+/).every(w=>hay.includes(norm(w)))) return false; }
    return true;
  });
  list.sort((x,y)=>{ const a=x.o, b=y.o;
    if(state.tri==='desc') return (b.evaluation||-1)-(a.evaluation||-1);
    if(state.tri==='asc') return (a.evaluation==null?Infinity:a.evaluation)-(b.evaluation==null?Infinity:b.evaluation);
    const da=a.dateLimite||'9999', db=b.dateLimite||'9999'; return da<db?-1:da>db?1:0;
  });
  const affiches = list.slice(0, state.limite);
  document.getElementById('count').textContent = list.length+' résultat'+(list.length>1?'s':'')+' sur '+OFFRES.length+' fiches ouvertes au Québec'+(list.length>affiches.length?' — '+affiches.length+' affichés':'');
  const el = document.getElementById('list');
  if(!list.length){ el.innerHTML='<div class="empty">Aucun lot ne correspond à ces critères.</div>'; return; }
  el.innerHTML = affiches.map(({o, idx})=>{
    const j = jours(o.dateLimite);
    let dateBadge='';
    if(o.dateLimite){ const cls = j<=2?'badge urgent':(j<=7?'badge soon':'badge'); const lbl = j<0?'Date passée':(j===0?"Ferme aujourd'hui":(j===1?'Ferme demain':'Ferme dans '+j+' jours')); dateBadge='<span class="'+cls+'">Limite : '+fmtDate(o.dateLimite)+' — '+lbl+'</span>'; }
    else { dateBadge='<span class="badge">'+(o.typeVente==='Vente pour taxes'?'Date de vente à déterminer':'Gré à gré — pas de date limite')+'</span>'; }
    const lieu = [o.ville, o.region].filter(Boolean).join(' · ');
    const items = o.items || [];
    const isOpen = state.open.includes(idx);
    let itemsHtml = '';
    if(items.length){
      itemsHtml = '<div><button type="button" class="itemsbtn" data-toggle="'+idx+'">'+(isOpen?'Masquer les items':'Voir les items ('+items.length+')')+'</button>'
        + (isOpen ? '<ul class="items">'+items.map(it=>'<li>'+esc(it)+'</li>').join('')+'</ul>' : '') + '</div>';
    }
    return '<div class="card"><h3>'+esc(o.titre)+'</h3>'
      +'<div class="badges"><span class="badge">'+esc(o.typeVente)+'</span><span class="badge">'+esc(o.type)+'</span>'+dateBadge+'</div>'
      +(o.note?'<div class="meta">'+esc(o.note)+'</div>':'')+'<div class="meta">'+(o.entreprise?'<b>'+esc(o.entreprise)+'</b><br>':'')+(lieu?esc(lieu)+'<br>':'')+(o.typeVente==='Vente par encan'?'Encanteur : ':(o.typeVente==='Vente pour taxes'?'Municipalité / MRC : ':'Syndic : '))+esc(o.syndic)+'</div>'
      + itemsHtml
      +'<div class="row"><div class="price">'+(o.typeVente==='Vente par encan'?'':(o.evaluation!=null?fmtPrix(o.evaluation):'—'))+'<small>'+(o.typeVente==='Vente par encan'?'Prix en cours chez l’encanteur':(o.typeVente==='Vente pour taxes'?'Taxes dues dans l’avis officiel':(o.evaluation!=null?'Évaluation du syndic':'Évaluation non publiée')))+'</small></div>'
      +'<a class="btn" href="'+o.url+'" target="_blank" rel="noopener">'+(o.typeVente==='Vente par encan'?'Voir l’objet et le prix chez l’encanteur':(o.typeVente==='Vente pour taxes'?'Voir l’avis officiel':'Voir l’offre chez le syndic'))+'</a></div></div>';
  }).join('');
  if(list.length>affiches.length){ el.innerHTML += '<div style="text-align:center;margin:14px 0"><button type="button" class="itemsbtn" id="plus" style="padding:12px 22px;font-size:15px">Afficher plus de résultats ('+(list.length-affiches.length)+' restants)</button></div>';
    document.getElementById('plus').addEventListener('click', ()=>{ state.limite+=50; render(); }); }
  el.querySelectorAll('[data-toggle]').forEach(btn=>{
    btn.addEventListener('click', ()=>{
      const i = parseInt(btn.getAttribute('data-toggle'), 10);
      const k = state.open.indexOf(i);
      if(k>=0) state.open.splice(k,1); else state.open.push(i);
      render();
    });
  });
}
document.getElementById('f-vente').addEventListener('change', e=>{ state.vente=e.target.value; state.limite=50; render(); });
document.getElementById('f-type').addEventListener('change', e=>{ state.type=e.target.value; state.limite=50; render(); });
document.getElementById('f-region').addEventListener('change', e=>{ state.region=e.target.value; state.limite=50; render(); });
document.getElementById('f-syndic').addEventListener('change', e=>{ state.syndic=e.target.value; state.limite=50; render(); });
document.getElementById('f-eval').addEventListener('change', e=>{ state.eval=e.target.value; state.limite=50; render(); });
document.getElementById('f-tri').addEventListener('change', e=>{ state.tri=e.target.value; state.limite=50; render(); });
document.getElementById('f-q').addEventListener('input', e=>{ state.q=e.target.value; state.limite=50; render(); });
render();
</script>
</body>
</html>'''

MOIS_FR = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
aujourdhui = datetime.date.today()
date_fr = f"{aujourdhui.day} {MOIS_FR[aujourdhui.month-1]} {aujourdhui.year}"
html = html.replace('__DATA__', data_js).replace('__DATE__', date_fr).replace('__NB__', str(len(offres)))
out = os.path.join(BASE, 'index.html')
open(out, 'w', encoding='utf-8').write(html)
print('page écrite:', out, len(html), 'caractères | lots:', html.count('"dateLimite"'))
