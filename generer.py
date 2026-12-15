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
<title>adjuger.ca — l'outil de recherche des encans, faillites et ventes pour taxes au Québec</title>
<meta name="description" content="Outil de recherche gratuit qui regroupe au même endroit les encans, les ventes de syndics de faillite et les ventes pour taxes au Québec. Cherchez un bien, cliquez, et vous arrivez sur l'offre officielle du syndic ou de l'encanteur. Mis à jour du lundi au vendredi.">
<link rel="canonical" href="https://adjuger.ca/">
<link rel="icon" type="image/png" href="/logo.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="adjuger.ca">
<meta property="og:title" content="adjuger.ca — l'outil de recherche des encans, faillites et ventes pour taxes au Québec">
<meta property="og:description" content="__NB__ fiches : objets aux encans, actifs de faillite vendus par les syndics et ventes pour taxes, partout au Québec. Cherchez un objet, cliquez, et vous arrivez chez le syndic ou l'encanteur. Mis à jour du lundi au vendredi.">
<meta property="og:url" content="https://adjuger.ca/">
<meta property="og:locale" content="fr_CA">
<meta property="og:image" content="https://adjuger.ca/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Logo adjuger.ca : une main fermée lève une pancarte adjuger.ca">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="adjuger.ca — l'outil de recherche des encans, faillites et ventes pour taxes au Québec">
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
.alertes{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:16px;margin:0 0 14px}
.alertes h2{margin:0 0 6px;font-size:17px}
.alertes .bascule{width:100%;text-align:left;background:none;color:var(--text);padding:2px 0;font-size:16px}
.alertes .bascule small{display:block;font-weight:400;font-size:13px;color:var(--muted);margin-top:3px}
#al-corps{margin-top:12px}
.alertes p{margin:0 0 10px;font-size:14px;line-height:1.55;color:var(--muted)}
.alertes label{display:flex;flex-direction:column;gap:3px;font-size:11px;color:var(--muted)}
.alertes input,.alertes select{padding:9px;border:1px solid var(--border);border-radius:8px;background:var(--surface);color:var(--text);font-size:14px;width:100%}
.alertes .recherche{border:1px solid var(--border);border-radius:10px;padding:12px;margin:10px 0;background:var(--muted-bg)}
.alertes .recherche b{font-size:13px}
.alertes .grille{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
@media (max-width:560px){.alertes .grille{grid-template-columns:1fr}}
.alertes .consent{display:flex;flex-direction:row;gap:8px;align-items:flex-start;font-size:13px;color:var(--text);margin:12px 0}
.alertes .consent input{width:auto;margin-top:2px}
.alertes button{padding:11px 18px;border-radius:8px;border:0;background:var(--accent);color:var(--on-accent);font-size:14px;font-weight:600;cursor:pointer}
.alertes button.secondaire{background:var(--muted-bg);color:var(--text);border:1px solid var(--border);padding:8px 13px}
.alertes .retirer{background:none;border:0;color:#c0392b;cursor:pointer;padding:6px 0 0;font-size:13px}
#al-msg{margin-top:12px;font-size:14px;line-height:1.5}
</style>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "f4aab1bc43d94282bc1ed90586b576a7"}'></script><!-- End Cloudflare Web Analytics -->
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
  <section class="alertes" id="alertes">
    <button type="button" class="bascule" id="al-bascule" aria-expanded="false">🔔 Recevoir les nouveaux lots par courriel ▸<small>Alertes gratuites selon vos critères, au plus un courriel par jour. Touchez pour vous inscrire.</small></button>
    <div id="al-corps" hidden>
    <p>Choisissez vos critères et on vous écrit <b>seulement quand un nouveau lot les touche</b>, du lundi au vendredi, tout regroupé. Aucun compte à créer. Plusieurs recherches possibles sous la même inscription; modification et désinscription en un clic dans chaque courriel. Déjà inscrit? Resoumettez avec le même courriel : votre inscription sera mise à jour, sans doublon.</p>
    <label>Votre courriel<input id="al-email" type="email" autocomplete="email" placeholder="vous@exemple.ca"></label>
    <div id="al-recherches"></div>
    <button type="button" class="secondaire" id="al-ajouter">+ Ajouter une recherche</button>
    <input id="al-site-web" type="text" name="site_web" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
    <label class="consent"><input id="al-consent" type="checkbox"><span>J'accepte de recevoir par courriel les alertes d'adjuger.ca selon mes critères. Je pourrai me désinscrire en un clic dans chaque courriel.</span></label>
    <button type="button" id="al-envoyer">M'inscrire aux alertes</button>
    <div id="al-msg" role="status"></div>
    </div>
  </section>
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
    <nav aria-label="Pages par type de vente et par région" style="margin-bottom:12px;line-height:2">__LIENS_SEO__</nav>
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
  if(window.__obsPlus){ window.__obsPlus.disconnect(); window.__obsPlus=null; }
  if(list.length>affiches.length){ el.innerHTML += '<div style="text-align:center;margin:14px 0"><button type="button" class="itemsbtn" id="plus" style="padding:12px 22px;font-size:15px">Afficher plus de résultats ('+(list.length-affiches.length)+' restants)</button><div id="sentinelle" style="height:1px"></div></div>';
    const chargerPlus=()=>{ if(window.__chargementPlus) return; window.__chargementPlus=true; const b=document.getElementById('plus'); if(b) b.textContent='Chargement…'; setTimeout(()=>{ state.limite+=50; window.__chargementPlus=false; render(); }, 250); };
    document.getElementById('plus').addEventListener('click', chargerPlus);
    if('IntersectionObserver' in window){ window.__obsPlus=new IntersectionObserver(entrees=>{ if(entrees.some(e=>e.isIntersecting)) chargerPlus(); }, {rootMargin:'600px'}); window.__obsPlus.observe(document.getElementById('sentinelle')); } }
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

// --- Alertes courriel par critères (Worker adjuger-alertes, 2026-12-13) ---
const AL_CATEGORIES = ['','Immeuble résidentiel','Immeuble commercial ou industriel','Immeuble','Terrain','Fonds de commerce','Équipement et machinerie','Véhicules','Inventaire','Autre'];
const AL_REGIONS = ['','Bas-Saint-Laurent','Saguenay–Lac-Saint-Jean','Capitale-Nationale','Mauricie','Estrie','Montréal','Outaouais','Abitibi-Témiscamingue','Côte-Nord','Nord-du-Québec','Gaspésie–Îles-de-la-Madeleine','Chaudière-Appalaches','Laval','Lanaudière','Laurentides','Montérégie','Centre-du-Québec'];
const AL_VENTES = ['','Vente de syndic','Vente par encan',"Appel d'offres",'Vente pour taxes'];
function alOptions(liste, vide){ return liste.map(v=>'<option value="'+v.replace(/"/g,'&quot;')+'">'+(v||vide)+'</option>').join(''); }
function alBloc(i){
  const div=document.createElement('div'); div.className='recherche';
  div.innerHTML='<b>Recherche '+(i+1)+'</b><div class="grille">'
    +'<label>Mot-clé (optionnel)<input class="al-mot" placeholder="Ex. génératrice, camion…"></label>'
    +'<label>Catégorie<select class="al-cat">'+alOptions(AL_CATEGORIES,'Toutes les catégories')+'</select></label>'
    +'<label>Région<select class="al-reg">'+alOptions(AL_REGIONS,'Toutes les régions')+'</select></label>'
    +'<label>Type de vente<select class="al-vente">'+alOptions(AL_VENTES,'Tous les types de vente')+'</select></label>'
    +'</div>'+(i>0?'<button type="button" class="retirer">Retirer cette recherche</button>':'');
  const btn=div.querySelector('.retirer');
  if(btn) btn.addEventListener('click',()=>{ div.remove(); alRenumeroter(); });
  return div;
}
function alRenumeroter(){ document.querySelectorAll('#al-recherches .recherche b').forEach((b,i)=>b.textContent='Recherche '+(i+1)); }
document.getElementById('al-bascule').addEventListener('click',()=>{
  const corps=document.getElementById('al-corps');
  const ouvert=corps.hidden;
  corps.hidden=!ouvert;
  document.getElementById('al-bascule').setAttribute('aria-expanded', ouvert?'true':'false');
  document.getElementById('al-bascule').firstChild.textContent=ouvert?'🔔 Recevoir les nouveaux lots par courriel ▾':'🔔 Recevoir les nouveaux lots par courriel ▸';
});
const alConteneur=document.getElementById('al-recherches');
alConteneur.appendChild(alBloc(0));
document.getElementById('al-ajouter').addEventListener('click',()=>{
  if(alConteneur.children.length>=10) return;
  alConteneur.appendChild(alBloc(alConteneur.children.length));
});
document.getElementById('al-envoyer').addEventListener('click',async()=>{
  const msg=document.getElementById('al-msg');
  const email=document.getElementById('al-email').value.trim();
  if(!email){ msg.textContent='Entrez votre adresse courriel.'; return; }
  if(!document.getElementById('al-consent').checked){ msg.textContent='Cochez la case de consentement pour vous inscrire.'; return; }
  const recherches=[...alConteneur.querySelectorAll('.recherche')].map(div=>({
    motCle:div.querySelector('.al-mot').value,
    categorie:div.querySelector('.al-cat').value,
    region:div.querySelector('.al-reg').value,
    typeVente:div.querySelector('.al-vente').value
  }));
  msg.textContent='Envoi…';
  try{
    const rep=await fetch('https://adjuger-alertes.fredwalt.workers.dev/inscription',{
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:email, recherches:recherches, consentement:true,
        site_web:document.getElementById('al-site-web').value})
    });
    const d=await rep.json();
    msg.textContent=d.message||d.erreur||'Réponse inattendue, réessayez.';
  }catch(e){ msg.textContent="Échec de l'envoi, réessayez dans un moment."; }
});
</script>
</body>
</html>'''

MOIS_FR = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
aujourdhui = datetime.date.today()
date_fr = f"{aujourdhui.day} {MOIS_FR[aujourdhui.month-1]} {aujourdhui.year}"

# --- Pages SEO par type de vente, région et ville (2026-12-15) ---
# Générées à chaque passage à partir des données du jour. Une page
# n'existe que s'il y a des lots réels derrière (régions : 3 lots et
# plus, villes : 5 lots et plus) — pas de page vide pour Google.
# Les anciens dossiers générés sont effacés avant régénération pour
# ne pas laisser de page orpheline quand les lots disparaissent.
import html as html_mod, re, shutil, unicodedata
from collections import Counter

def slug(texte):
    s = unicodedata.normalize('NFD', texte or '')
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def esc(texte):
    return html_mod.escape(str(texte or ''), quote=True)

def date_courte(iso):
    if not iso:
        return None
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MOIS_FR[d.month-1]} {d.year}"

ANALYTICS = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "f4aab1bc43d94282bc1ed90586b576a7"}'></script><!-- End Cloudflare Web Analytics -->"""

def carte_lot(o):
    badges = [o.get('typeVente'), o.get('type')]
    limite = date_courte(o.get('dateLimite'))
    badges.append(f"Limite : {limite}" if limite else
                  ('Date de vente à déterminer' if o.get('typeVente') == 'Vente pour taxes'
                   else 'Gré à gré — pas de date limite'))
    lieu = ' · '.join(x for x in (o.get('ville'), o.get('region')) if x)
    vendeur = ('Encanteur' if o.get('typeVente') == 'Vente par encan'
               else 'Municipalité / MRC' if o.get('typeVente') == 'Vente pour taxes'
               else 'Syndic')
    bouton = ('Voir l’objet et le prix chez l’encanteur' if o.get('typeVente') == 'Vente par encan'
              else 'Voir l’avis officiel' if o.get('typeVente') == 'Vente pour taxes'
              else 'Voir l’offre chez le syndic')
    prix = ''
    if o.get('typeVente') != 'Vente par encan' and o.get('evaluation') is not None:
        prix = f"<div class=\"price\">{o['evaluation']:,}".replace(',', ' ') + " $<small>Évaluation du syndic</small></div>"
    items = o.get('items') or []
    items_html = ''
    if items:
        items_html = ('<details><summary>Voir les items (' + str(len(items)) + ')</summary><ul class="items">'
                      + ''.join(f'<li>{esc(it)}</li>' for it in items) + '</ul></details>')
    return ('<div class="card"><h3>' + esc(o.get('titre')) + '</h3>'
            + '<div class="badges">' + ''.join(f'<span class="badge">{esc(b)}</span>' for b in badges if b) + '</div>'
            + (f'<div class="meta">{esc(o["note"])}</div>' if o.get('note') else '')
            + '<div class="meta">'
            + (f"<b>{esc(o['entreprise'])}</b><br>" if o.get('entreprise') else '')
            + (f"{esc(lieu)}<br>" if lieu else '')
            + f"{vendeur} : {esc(o.get('syndic'))}</div>"
            + items_html
            + f'<div class="row">{prix}<a class="btn" href="{esc(o.get("url"))}" target="_blank" rel="noopener">{bouton}</a></div></div>')

def page_seo(chemin, titre, description, intro, lots, liens_nav):
    lots = sorted(lots, key=lambda o: o.get('dateLimite') or '9999')
    affiches = lots[:100]
    reste = len(lots) - len(affiches)
    url = 'https://adjuger.ca/' + chemin
    nav = ' · '.join(f'<a href="/{c}">{esc(t)}</a>' for c, t in liens_nav)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="/logo.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="adjuger.ca">
<meta property="og:title" content="{esc(titre)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="fr_CA">
<meta property="og:image" content="https://adjuger.ca/og-image.png">
<style>
:root{{--bg:#f6f7f9;--surface:#fff;--muted-bg:#eef1f4;--text:#1c2530;--muted:#5b6a78;--border:#d8dee5;--accent:#0a5c6e;--on-accent:#fff}}
@media (prefers-color-scheme: dark){{:root{{--bg:#12181d;--surface:#1b232a;--muted-bg:#232e37;--text:#e8edf1;--muted:#9db0bf;--border:#33414d;--accent:#3d9db5;--on-accent:#0b1418}}}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text)}}
.wrap{{max-width:880px;margin:0 auto;padding:20px 14px 40px}}
header{{display:flex;gap:14px;align-items:center;margin-bottom:6px}}
header img.logo{{width:64px;height:64px;border-radius:12px;background:#fff;flex:0 0 auto}}
h1{{margin:0 0 4px;font-size:22px;line-height:1.3}}
.intro{{color:var(--muted);font-size:14px;line-height:1.6}}
.count{{font-size:13px;color:var(--muted);margin:14px 0 12px}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:14px 16px;margin-bottom:10px}}
.card h3{{margin:0 0 6px;font-size:16px;line-height:1.35}}
.meta{{font-size:13px;color:var(--muted);line-height:1.55}}
.meta b{{color:var(--text)}}
.badges{{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}}
.badge{{font-size:11px;padding:2px 8px;border-radius:99px;border:1px solid var(--border);background:var(--muted-bg)}}
.row{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-top:8px}}
.price{{font-size:16px;font-weight:700}}
.price small{{font-weight:400;color:var(--muted);font-size:11px;display:block}}
a.btn{{display:inline-block;padding:8px 13px;border-radius:8px;background:var(--accent);color:var(--on-accent);text-decoration:none;font-size:13px;font-weight:600}}
details{{margin-top:8px;font-size:13px}}
ul.items{{margin:8px 0 2px;padding-left:20px;line-height:1.55}}
footer{{margin-top:26px;font-size:12px;color:var(--muted);line-height:1.9;border-top:1px solid var(--border);padding-top:14px}}
footer a{{color:var(--accent)}}
</style>
{ANALYTICS}
</head>
<body>
<div class="wrap">
  <header>
    <a href="/"><img class="logo" src="/logo.png" alt="Logo adjuger.ca" width="64" height="64"></a>
    <div><h1>{esc(titre)}</h1></div>
  </header>
  <p class="intro">{esc(intro)} Mise à jour : {date_fr}. <a href="/">Chercher dans tout le répertoire</a> · <a href="/#alertes">Recevoir les nouveaux lots par courriel</a></p>
  <div class="count">{len(lots)} lot{'s' if len(lots) > 1 else ''} ouvert{'s' if len(lots) > 1 else ''}{' — les ' + str(len(affiches)) + ' premiers par date limite sont affichés, le reste est dans la recherche' if reste else ''}.</div>
  {''.join(carte_lot(o) for o in affiches)}
  <footer>
    <nav aria-label="Autres pages">{nav}</nav>
    <p>adjuger.ca est un outil de recherche : il regroupe des renseignements publiés par les syndics, les encanteurs et les municipalités et pointe vers leurs offres officielles. Il ne vend rien et n'affiche aucun prix d'encan. Vérifiez toujours la date limite et les conditions sur la page officielle avant de soumissionner ou de miser.</p>
  </footer>
</div>
</body>
</html>
"""

# Définition des pages : (chemin, libellé nav, titre, description, intro, lots)
pages = []
par_type = Counter(o['typeVente'] for o in offres)
if par_type.get('Vente pour taxes'):
    lots = [o for o in offres if o['typeVente'] == 'Vente pour taxes']
    pages.append(('ventes-pour-taxes/', 'Ventes pour taxes au Québec',
                  'Ventes pour taxes au Québec — adjuger.ca',
                  f"Les {len(lots)} ventes pour taxes présentement annoncées au Québec : municipalités et MRC, dates de vente et avis officiels. Outil de recherche gratuit, mis à jour du lundi au vendredi.",
                  "Les ventes d'immeubles pour défaut de paiement des taxes annoncées par les municipalités et les MRC du Québec. Les listes d'immeubles paraissent surtout au printemps ; les ventes déjà annoncées sont ci-dessous, avec le lien vers l'avis officiel.",
                  lots))
if par_type.get('Vente de syndic'):
    lots = [o for o in offres if o['typeVente'] == 'Vente de syndic']
    pages.append(('ventes-de-syndics/', 'Ventes de syndics de faillite',
                  'Ventes de syndics de faillite au Québec — adjuger.ca',
                  f"Les {len(lots)} actifs présentement vendus par les syndics autorisés en insolvabilité au Québec : immeubles, équipements, véhicules et fonds de commerce. Liens vers les offres officielles.",
                  "Les actifs d'entreprises en faillite ou en insolvabilité vendus par les syndics autorisés au Québec. Chaque fiche pointe vers l'offre officielle du syndic, où se trouvent les conditions et les documents.",
                  lots))
if par_type.get('Vente par encan'):
    lots = [o for o in offres if o['typeVente'] == 'Vente par encan']
    pages.append(('encans/', 'Encans au Québec',
                  'Encans au Québec : objets présentement aux enchères — adjuger.ca',
                  f"Les {len(lots)} objets présentement aux encans au Québec, sans prix affiché : cherchez un objet et cliquez pour voir le prix en cours chez l'encanteur. Mis à jour du lundi au vendredi.",
                  "Les objets présentement offerts aux encans au Québec. Aucun prix n'est affiché ici : le prix en cours et les conditions sont chez l'encanteur, en cliquant sur la fiche.",
                  lots))
for region, nb in Counter(o.get('region') for o in offres if o.get('region') and ',' not in o['region']).most_common():
    if nb < 3:
        continue
    lots = [o for o in offres if o.get('region') == region]
    pages.append((f'region/{slug(region)}/', f'Encans et faillites — {region}',
                  f'Encans, faillites et ventes pour taxes — {region} | adjuger.ca',
                  f"Les {nb} lots présentement ouverts dans la région {region} : ventes de syndics de faillite, objets aux encans et ventes pour taxes, avec liens vers les offres officielles.",
                  f"Tous les lots présentement ouverts dans la région {region} : actifs vendus par les syndics de faillite, objets aux encans et ventes pour taxes.",
                  lots))
for ville, nb in Counter(o.get('ville') for o in offres if o.get('ville') and ',' not in o['ville']).most_common():
    if nb < 5:
        continue
    lots = [o for o in offres if o.get('ville') == ville]
    pages.append((f'ville/{slug(ville)}/', f'Encans et faillites — {ville}',
                  f'Encans, faillites et ventes pour taxes à {ville} | adjuger.ca',
                  f"Les {nb} lots présentement ouverts à {ville} : ventes de syndics de faillite, objets aux encans et ventes pour taxes, avec liens vers les offres officielles.",
                  f"Tous les lots présentement ouverts à {ville} : actifs vendus par les syndics de faillite, objets aux encans et ventes pour taxes.",
                  lots))

liens_nav = [(c, t) for c, t, *_ in pages]
for dossier in ('ventes-pour-taxes', 'ventes-de-syndics', 'encans', 'region', 'ville'):
    chemin_dossier = os.path.join(BASE, dossier)
    if os.path.isdir(chemin_dossier):
        shutil.rmtree(chemin_dossier)
for chemin, _libelle, titre, description, intro, lots in pages:
    sortie = os.path.join(BASE, chemin, 'index.html')
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    open(sortie, 'w', encoding='utf-8').write(
        page_seo(chemin, titre, description, intro, lots, liens_nav))

sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for chemin in [''] + [c for c, *_ in pages]:
    sitemap += ['  <url>', f'    <loc>https://adjuger.ca/{chemin}</loc>',
                f'    <lastmod>{aujourdhui.isoformat()}</lastmod>',
                '    <changefreq>daily</changefreq>', '  </url>']
sitemap.append('</urlset>')
open(os.path.join(BASE, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sitemap) + '\n')

liens_accueil = ' · '.join(f'<a href="/{c}">{esc(t)}</a>' for c, t in liens_nav)
html = (html.replace('__DATA__', data_js).replace('__DATE__', date_fr)
        .replace('__NB__', str(len(offres))).replace('__LIENS_SEO__', liens_accueil))
out = os.path.join(BASE, 'index.html')
open(out, 'w', encoding='utf-8').write(html)
print('page écrite:', out, len(html), 'caractères | lots:', html.count('"dateLimite"'))
print('pages SEO:', len(pages), [c for c, *_ in pages])
