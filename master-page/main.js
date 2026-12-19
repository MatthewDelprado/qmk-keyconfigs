(function(){
var S=JSON.parse(document.getElementById('state').textContent);
var saved=JSON.stringify(S);
var editing=false,sel=null,artifactApi=null,readOnly=false,saving=false,statusMsg='',statusWarn=false;
var space='solid';try{if(localStorage.getItem('mk-space')==='split')space='split';}catch(e){}
var ghost=false;try{ghost=localStorage.getItem('mk-ghost')==='on';}catch(e){}
var TYPES=[['alpha','Letter / plain'],['mod','Modifier'],['sym','Symbol'],['num','Number'],['act','Action / nav'],['held','Key you hold'],['pass','Pass-through (uses base)']];
var STATE_TEXT={ok:'Done',warn:'Needs a fix',no:'Not yet'};
var side=document.getElementById('side'),app=document.getElementById('app');
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;}
function dirty(){return JSON.stringify(S)!==saved;}
function baseKey(r,c){return S.layers[0].keys[r][c]||{};}
function setStatus(m,w){statusMsg=m;statusWarn=!!w;render();}
function drawing(id){if(id==='hhkb')return {id:'hhkb',name:'Master',widths:true};var bs=S.boards||[];for(var i=0;i<bs.length;i++)if(bs[i].id===id)return bs[i];return null;}
function fleet(id){for(var i=0;i<S.fleet.length;i++)if(S.fleet[i].id===id)return S.fleet[i];return null;}
function extra(id){var bs=S.boards||[];for(var i=0;i<bs.length;i++)if(bs[i].id===id&&!fleetByView(id))return bs[i];return null;}
function fleetByView(v){for(var i=0;i<S.fleet.length;i++)if(S.fleet[i].view===v)return S.fleet[i];return null;}
function view(){var h=(location.hash||'').replace(/^#\/?/,'');if(h==='master'||fleet(h)||extra(h))return h;try{var v=localStorage.getItem('mk-view');if(v&&(fleet(v)||extra(v)))return v;}catch(e){}return 'master';}
function go(v){try{localStorage.setItem('mk-view',v);}catch(e){}if(location.hash!=='#/'+v)history.replaceState(null,'','#/'+v);sel=null;editing=false;render();window.scrollTo(0,0);}
function slotsFor(b){
  if(b.rows){if(space==='split'&&b.split)return b.rows.map(function(row,i){return b.split.rows[i]||row;});return b.rows;}
  return S.widths.map(function(row,r){return row.map(function(w,c){return {r:r,c:c,w:w};});});
}
function resolve(L,sl){
  if(sl.g!=null)return {gap:true,w:sl.g};
  if(sl.x){
    var xb=(sl.k&&sl.k.base)||{l:''};var xk=sl.k&&sl.k[L.id];
    return {w:sl.w||1,id:'k-'+L.id+'-x-'+sl.x,key:xk||(L.id===S.layers[0].id?xb:null),base:xb,editable:false,board:sl.own!==false};
  }
  var ov=sl.o&&sl.o[L.id];
  var k=ov||L.keys[sl.r][sl.c];
  if(k&&k.t==='gap')return {gap:true,w:sl.w};
  return {w:sl.w,id:'k-'+L.id+'-'+sl.r+'-'+sl.c,key:k,base:baseKey(sl.r,sl.c),editable:!ov,board:!!ov,r:sl.r,c:sl.c};
}
function renderKey(li,sl){
  var L=S.layers[li],R=resolve(L,sl);
  var b=el('button','key');b.type='button';b.style.flexGrow=R.w;
  if(R.gap){b.className='key gap';b.tabIndex=-1;b.setAttribute('aria-hidden','true');return b;}
  b.id=R.id;
  var k=R.key,lab,sub,t;
  if(k===null||k===undefined){var bk=R.base||{};lab=bk.l||'';sub='';t='pass';b.classList.add('pass');if(bk.t&&bk.t!=='alpha')b.classList.add(bk.t);}
  else{lab=k.l||'';sub=k.s||'';t=k.t||'alpha';if(t!=='alpha')b.classList.add(t);if(t==='held')b.classList.add('mod');}
  if(R.board)b.classList.add('board');
  b.appendChild(document.createTextNode(lab));
  if(sub)b.appendChild(el('small',null,sub));
  var gl='';
  if(ghost&&li>0&&t!=='pass'){var gk=sl.x?R.base:((sl.o&&sl.o.base)||R.base);gl=(gk&&gk.l)||'';if(gl===lab||gl==='spare')gl='';}
  if(gl){var gs=el('span','ghost',gl);gs.setAttribute('aria-hidden','true');b.appendChild(gs);}
  b.setAttribute('aria-label',L.name+' layer: '+(lab||'blank')+(sub?' ('+sub+')':'')+(gl?', on the '+gl+' key':'')+(t==='pass'?', passes through to base':'')+(R.board?', specific to this board':''));
  if(R.editable&&sel&&sel.L===li&&sel.r===R.r&&sel.c===R.c)b.classList.add('sel');
  if(editing&&R.editable){b.addEventListener('click',function(){sel={L:li,r:R.r,c:R.c};render();var p=document.getElementById('key-legend');if(p)p.focus();});}
  else{b.tabIndex=-1;if(editing)b.classList.add('locked');}
  return b;
}
function boardLegends(rows){
  var set={};
  S.layers.forEach(function(L){rows.forEach(function(row){row.forEach(function(sl){var R=resolve(L,sl);if(R.gap||!R.key)return;if(R.key.l)set[R.key.l]=1;});});});
  return set;
}
function lostFor(L,rows,set){
  var shown={};
  rows.forEach(function(row){row.forEach(function(sl){if(sl.r!=null&&!(sl.o&&sl.o[L.id]))shown[sl.r+','+sl.c]=1;});});
  var lost=[],moved=[];
  L.keys.forEach(function(row,r){row.forEach(function(k,c){
    if(!k||k.t==='gap'||k.t==='held'||!k.l||shown[r+','+c])return;
    var list=set[k.l]?moved:lost;if(list.indexOf(k.l)<0)list.push(k.l);
  });});
  return {lost:lost,moved:moved};
}
function renderPanel(layerIdx){
  var L=S.layers[layerIdx],k=L.keys[sel.r][sel.c];
  var p=el('div','panel');var bk=baseKey(sel.r,sel.c);
  p.appendChild(el('div','where','Editing the master '+L.name+' layer, base key "'+(bk.l||'?')+'" (row '+(sel.r+1)+', key '+(sel.c+1)+')'));
  var f1=el('label','field','Legend');var i1=el('input');i1.id='key-legend';i1.value=k?k.l||'':'';f1.appendChild(i1);
  var f2=el('label','field','Second line (hold, note)');var i2=el('input');i2.id='key-sub';i2.value=k?k.s||'':'';f2.appendChild(i2);
  var f3=el('label','field','Type');var s3=el('select');s3.id='key-type';
  TYPES.forEach(function(t){if(t[0]==='pass'&&layerIdx===0)return;var o=el('option',null,t[1]);o.value=t[0];s3.appendChild(o);});
  s3.value=k?(k.t||'alpha'):'pass';f3.appendChild(s3);
  var act=el('div','actions');
  var ap=el('button','btn primary','Apply');ap.type='button';
  ap.addEventListener('click',function(){var t=s3.value;
    if(t==='pass'){L.keys[sel.r][sel.c]=null;}else{var nk={l:i1.value.trim()};if(i2.value.trim())nk.s=i2.value.trim();if(t!=='alpha')nk.t=t;L.keys[sel.r][sel.c]=nk;}
    sel=null;render();});
  var cn=el('button','btn','Close');cn.type='button';cn.addEventListener('click',function(){sel=null;render();});
  act.appendChild(ap);act.appendChild(cn);
  [i1,i2].forEach(function(i){i.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();ap.click();}});});
  p.appendChild(f1);p.appendChild(f2);p.appendChild(f3);p.appendChild(act);return p;
}
function dot(s,title){var d=el('i','dot '+(s||'no'));if(title)d.title=title;d.setAttribute('aria-hidden','true');return d;}
function stateOf(f,key){return (f[key]&&f[key][0])||'no';}
function renderSide(cur){
  side.innerHTML='';
  side.appendChild(el('div','brand','Keymaps'));
  function link(id,name,f){var a=el('a',id===cur?'on':'');a.href='#/'+id;a.id='nav-'+id;a.appendChild(el('span',null,name));
    if(f){var ds=el('span','dots');ds.appendChild(dot(stateOf(f,'sym'),'Symbols layers: '+STATE_TEXT[stateOf(f,'sym')]));ds.appendChild(dot(stateOf(f,'mouse'),'Mouse layer: '+STATE_TEXT[stateOf(f,'mouse')]));
      if(f.open&&f.open.length){ds.appendChild(dot('warn','Open: '+f.open.length));}a.appendChild(ds);
      a.setAttribute('aria-label',name+'. Symbols '+STATE_TEXT[stateOf(f,'sym')]+', mouse '+STATE_TEXT[stateOf(f,'mouse')]+(f.open&&f.open.length?', '+f.open.length+' open':''));}
    if(id===cur)a.setAttribute('aria-current','page');
    a.addEventListener('click',function(e){e.preventDefault();go(id);});side.appendChild(a);}
  link('master','Master',null);
  side.appendChild(el('div','grp','Boards'));
  S.fleet.forEach(function(f){link(f.id,f.name,f);});
  var lg=el('div','grp');lg.id='dot-key';lg.textContent='Dots: Symbols layers, mouse layer, anything open. Green done, amber needs a fix, grey not yet.';side.appendChild(lg);
  var ex=(S.boards||[]).filter(function(b){return !fleetByView(b.id);});
  if(ex.length){side.appendChild(el('div','grp','Layouts, no board yet'));ex.forEach(function(b){link(b.id,b.name,null);});}
}
function toolbar(B,isMaster){
  var bar=el('div','bar');
  if(B.split){var sp=el('div','jump');[['solid','Solid space'],['split','Split space']].forEach(function(o){var x=el('button','btn'+(space===o[0]?' on':''),o[1]);x.type='button';x.id='space-'+o[0];x.setAttribute('aria-pressed',String(space===o[0]));
    x.addEventListener('click',function(){space=o[0];try{localStorage.setItem('mk-space',space);}catch(e){}render();});sp.appendChild(x);});bar.appendChild(sp);}
  var gb=el('button','btn'+(ghost?' on':''),'Base keys');gb.type='button';gb.id='toggle-ghost';gb.setAttribute('aria-pressed',String(ghost));
  gb.title='Show each key’s Base legend in its corner on the other layers';
  gb.addEventListener('click',function(){ghost=!ghost;try{localStorage.setItem('mk-ghost',ghost?'on':'off');}catch(e){}render();});bar.appendChild(gb);
  if(!B.geo||isMaster){var eb=el('button','btn'+(editing?' primary':''),editing?'Done editing':'Edit master keys');eb.type='button';eb.id='toggle-edit';
    eb.addEventListener('click',function(){editing=!editing;sel=null;render();});bar.appendChild(eb);}
  if(editing||dirty()){var sb=el('button','btn primary',saving?'Saving…':'Save changes');sb.type='button';sb.id='save';sb.disabled=!dirty()||saving||readOnly;sb.addEventListener('click',save);bar.appendChild(sb);}
  if(dirty()){var rb=el('button','btn','Discard');rb.type='button';rb.id='discard';rb.addEventListener('click',function(){S=JSON.parse(saved);sel=null;setStatus('Changes discarded.');});bar.appendChild(rb);}
  var st=el('span','status'+(statusWarn?' warn':''),statusMsg||(dirty()?'Unsaved changes.':(editing?'Click a master key to change it. Dashed keys belong to this board only.':'')));st.setAttribute('role','status');bar.appendChild(st);
  var lg=el('div','legend');
  [['Symbol','var(--sym)'],['Number','var(--num)'],['Action','var(--act)'],['Modifier','var(--mod)']].forEach(function(x){var s=el('span');var w=el('i','sw');w.style.background=x[1];s.appendChild(w);s.appendChild(document.createTextNode(x[0]));lg.appendChild(s);});
  var hs=el('span');var hw=el('i','sw');hw.style.outline='3px solid var(--held)';hw.style.outlineOffset='-3px';hw.style.background='var(--mod)';hs.appendChild(hw);hs.appendChild(document.createTextNode('Held'));lg.appendChild(hs);
  var ps=el('span');var pw=el('i','sw');pw.style.background='var(--cap)';pw.style.opacity='.35';pw.style.border='1px solid var(--line)';ps.appendChild(pw);ps.appendChild(document.createTextNode('Faded = same as Base'));lg.appendChild(ps);
  bar.appendChild(lg);return bar;
}
function layers(B,isMaster){
  var rows=slotsFor(B),set=isMaster?null:boardLegends(rows),out=[];
  var j=el('nav','jump');j.setAttribute('aria-label','Layers');S.layers.forEach(function(L){var a=el('a',null,L.name);a.href='#layer-'+L.id;a.addEventListener('click',function(e){e.preventDefault();var t=document.getElementById('layer-'+L.id);if(t)t.scrollIntoView({block:'start'});});j.appendChild(a);});out.push(j);
  S.layers.forEach(function(L,li){
    var sec=el('section','layer');sec.id='layer-'+L.id;
    var head=el('div','layer-head');head.appendChild(el('h2',null,L.name));head.appendChild(el('span','how',(B&&B.how&&B.how[L.id])||L.how));sec.appendChild(head);
    if(editing&&isMaster){var le=el('div','layer-edit');
      var f=el('label','field','How you reach it');var i=el('input');i.id='how-'+L.id;i.value=L.how;i.addEventListener('change',function(){L.how=i.value;render();});f.appendChild(i);
      var f2=el('label','field','Description');var i2=el('input');i2.id='desc-'+L.id;i2.value=L.desc;i2.addEventListener('change',function(){L.desc=i2.value;render();});f2.appendChild(i2);
      le.appendChild(f);le.appendChild(f2);sec.appendChild(le);}
    else if(isMaster)sec.appendChild(el('p','desc',L.desc));
    var sc=el('div','scroll');var pl=el('div','plate');
    if(B.geo){var G=B.geo,gw0=G.size[0],gh0=G.size[1],gin=el('div','geo-in');pl.classList.add('geo');gin.style.aspectRatio=gw0+' / '+gh0;
      rows.forEach(function(row){row.forEach(function(sl){if(sl.g!=null)return;var g=G.keys[sl.x||(sl.r+','+sl.c)];if(!g)return;
        var w=el('div','gk');w.style.left=(g[0]/gw0*100)+'%';w.style.top=(g[1]/gh0*100)+'%';w.style.width=(g[2]/gw0*100)+'%';w.style.height=(g[3]/gh0*100)+'%';
        if(g[4]){w.style.transformOrigin=(g[5]/g[2]*100)+'% '+(g[6]/g[3]*100)+'%';w.style.transform='rotate('+g[4]+'deg)';}
        w.appendChild(renderKey(li,sl));gin.appendChild(w);});});pl.appendChild(gin);}
    else rows.forEach(function(row){var rw=el('div','row');row.forEach(function(sl){rw.appendChild(renderKey(li,sl));});pl.appendChild(rw);});
    sc.appendChild(pl);sec.appendChild(sc);
    if(!isMaster){var lf=lostFor(L,rows,set);
      var ln=el('p','lost'+(lf.lost.length?' warn':''));ln.id='lost-'+L.id;
      ln.textContent=lf.lost.length?('Not anywhere on this board: '+lf.lost.join('  ')):'Every key of the master’s '+L.name+' layer is somewhere on this board.';sec.appendChild(ln);
      var hasRC=rows.some(function(r){return r.some(function(sl){return sl.r!=null;});});
      if(hasRC&&lf.moved.length){var mv=el('p','lost');mv.textContent='On this board, but in another spot or layer: '+lf.moved.join('  ');sec.appendChild(mv);}}
    if(editing&&sel&&sel.L===li)sec.appendChild(renderPanel(li));
    out.push(sec);});
  return out;
}
function changeLog(since){
  var list=S.changes.filter(function(c){return !since||c.date>since;});
  var box=el('div','log');
  if(!list.length){box.appendChild(el('p','desc','None: this board is up to date with the master.'));return box;}
  list.forEach(function(c){var i=S.changes.indexOf(c);var d=el('div',since?'new':'');d.id='change-'+i;var t=el('time',null,c.date);t.dateTime=c.date;d.appendChild(t);d.appendChild(el('span',null,c.text));box.appendChild(d);});
  return box;
}
function statusTable(){
  var w=el('div','tbl');var t=el('table');t.id='fleet';
  var hr=el('tr');['Board','Symbols layers','Mouse layer','Open','Last changed'].forEach(function(h){hr.appendChild(el('th',null,h));});var th=el('thead');th.appendChild(hr);t.appendChild(th);
  var tb=el('tbody');
  S.fleet.forEach(function(f){var tr=el('tr');tr.id='status-'+f.id;
    var a=el('a',null,f.name);a.href='#/'+f.id;a.addEventListener('click',function(e){e.preventDefault();go(f.id);});var c0=el('td');c0.appendChild(a);tr.appendChild(c0);
    ['sym','mouse'].forEach(function(k){var td=el('td');var s=el('span','st');s.appendChild(dot(stateOf(f,k)));s.appendChild(document.createTextNode(STATE_TEXT[stateOf(f,k)]));td.appendChild(s);tr.appendChild(td);});
    tr.appendChild(el('td','mut',(f.open||[]).join(' · ')||'—'));
    tr.appendChild(el('td','mut nw',f.checked||'—'));tb.appendChild(tr);});
  t.appendChild(tb);w.appendChild(t);return w;
}
function count(k,s){return S.fleet.filter(function(f){return stateOf(f,k)===s;}).length;}
function renderMaster(){
  var B=drawing('hhkb');var hd=el('header');
  hd.appendChild(el('p','crumb','Last saved '+S.updated+' · comment on any key, rule or board'));
  hd.appendChild(el('h1',null,S.title));
  var n=S.fleet.length,fix=S.fleet.filter(function(f){return stateOf(f,'sym')==='warn'||stateOf(f,'mouse')==='warn'||(f.src&&f.src[0]==='warn');}).length;
  hd.appendChild(el('p','lead',count('sym','ok')+' of '+n+' boards have the Symbols layers and '+count('mouse','ok')+' have the mouse layer'+(fix?'; '+fix+' need'+(fix===1?'s':'')+' a fix':'')+'. '+S.intro));
  app.appendChild(hd);
  var s1=el('section','sec');s1.id='where';s1.appendChild(el('h2',null,'Where each board stands'));s1.appendChild(statusTable());app.appendChild(s1);
  var two=el('div','two');
  var r=el('section','sec');r.id='rules';r.appendChild(el('h2',null,'Rules for every board'));var rl=el('ul');S.rules.forEach(function(t,i){var li=el('li',null,t);li.id='rule-'+i;rl.appendChild(li);});r.appendChild(rl);two.appendChild(r);
  var c=el('section','sec');c.id='changes';c.appendChild(el('h2',null,'Master changes'));c.appendChild(changeLog(null));two.appendChild(c);
  app.appendChild(two);
  var t=el('section','sec');t.id='master-layers';t.appendChild(el('h2',null,'The master, drawn on the Rama Kara'));app.appendChild(t);
  app.appendChild(toolbar(B,true));
  layers(B,true).forEach(function(x){app.appendChild(x);});
  var nt=el('section','sec notes');nt.id='open-questions';nt.appendChild(el('h2',null,'Open questions'));
  if(editing){var lab=el('label','field','One question per line');var ta=el('textarea');ta.id='notes-text';ta.value=S.notes.join('\n');
    ta.addEventListener('change',function(){S.notes=ta.value.split('\n').map(function(s){return s.trim();}).filter(Boolean);render();});lab.appendChild(ta);nt.appendChild(lab);}
  else{var ul=el('ul');S.notes.forEach(function(q,i){var li=el('li',null,q);li.id='note-'+i;ul.appendChild(li);});nt.appendChild(ul);}
  app.appendChild(nt);
}
function card(title,s,text,id){var c=el('div','card');c.id=id;var b=el('b');b.appendChild(dot(s));b.appendChild(document.createTextNode(title));c.appendChild(b);c.appendChild(el('span',null,text));return c;}
function renderBoard(v){
  var f=fleet(v),B=f?(f.view?drawing(f.view):null):drawing(v);
  var hd=el('header');
  if(f){hd.appendChild(el('p','crumb',[f.kind,f.fw,'last changed '+f.checked].filter(Boolean).join(' · ')));hd.appendChild(el('h1',null,f.name));}
  else{hd.appendChild(el('p','crumb','A layout drawn to plan the master, no board set up'));hd.appendChild(el('h1',null,B.name));}
  app.appendChild(hd);
  if(f){var cs=el('div','cards');cs.id='board-status';
    cs.appendChild(card('Symbols layers',stateOf(f,'sym'),(f.sym&&f.sym[1])||'',  'st-sym'));
    cs.appendChild(card('Mouse layer',stateOf(f,'mouse'),(f.mouse&&f.mouse[1])||'','st-mouse'));
    if(f.src)cs.appendChild(card(f.src[2]||'Matches its records',f.src[0],f.src[1],'st-src'));
    cs.appendChild(card('Open',(f.open&&f.open.length)?'warn':'ok',(f.open&&f.open.length)?f.open.join(' · '):'Nothing open','st-open'));
    app.appendChild(cs);}
  var two=el('div','two');
  var d=el('section','sec');d.id='board-note';d.appendChild(el('h2',null,f?'How it differs from the master':'About this layout'));
  var txt=(B&&B.desc)||(f&&f.desc)||'';(f&&f.desc&&B&&B.desc&&f.desc!==B.desc?[f.desc,B.desc]:[txt]).forEach(function(p){if(p)d.appendChild(el('p','desc',p));});
  if(f&&f.dir){var p=el('p','desc');p.appendChild(document.createTextNode('Records: '));p.appendChild(el('code',null,'matt-keyboards/'+f.dir+'/KEYMAP.md'));if(B&&B.drawn_from){p.appendChild(document.createTextNode(' · drawn from '));p.appendChild(el('code',null,B.drawn_from));}d.appendChild(p);}
  if(f&&f.link){var p2=el('p','desc');var a=el('a',null,'This board’s own page');a.href=f.link;a.target='_blank';a.rel='noopener';p2.appendChild(a);d.appendChild(p2);}
  two.appendChild(d);
  if(f){var c=el('section','sec');c.id='changes-since';c.appendChild(el('h2',null,'Master changes since '+f.checked));c.appendChild(changeLog(f.checked));two.appendChild(c);}
  app.appendChild(two);
  if(B){if(B.split&&space==='split'){var sn=el('p','desc','Split space: both halves type Space, and holding either half gives Nav. While one half is held, the other half taps Backspace and holds Symbols. '+(B.split.desc||''));sn.id='split-note';app.appendChild(sn);}
    app.appendChild(toolbar(B,false));layers(B,false).forEach(function(x){app.appendChild(x);});}
  else{var e=el('p','empty','No drawing of this board yet. Its keymap is in its records.');e.id='no-drawing';app.appendChild(e);}
}
function render(){
  var y=window.scrollY,v=view();
  renderSide(v);app.innerHTML='';app.classList.toggle('editing',editing);
  if(v==='master')renderMaster();else renderBoard(v);
  window.scrollTo(0,y);
}
function buildDoc(){
  var st=JSON.parse(JSON.stringify(S));
  var d=new Date();st.updated=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  var json=JSON.stringify(st,null,0).replace(/</g,'\\u003c');
  var css=document.getElementById('css').textContent,main=document.getElementById('main').textContent;
  var reset=':root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}';
  var fonts=document.querySelector('link[rel=stylesheet]'),srch=document.querySelector('meta[name="claude:search"]');
  var C='<'+'/script>',q=function(s){return String(s).replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');};
  return '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>'+reset+'</style></head><body>'+
    '<title>Master Keymap</title>'+(srch?'<meta name="claude:search" content="'+q(srch.content)+'">':'')+'<meta name="claude:viewport-fit-sides" content="cover">'+
    '<link rel="stylesheet" href="'+(fonts?fonts.href:'')+'">'+
    '<style id="css">'+css+'</style><div class="shell"><nav class="side" id="side" aria-label="Boards"></nav><main class="main" id="app"></main></div>'+
    '<script type="application/json" id="state">'+json+C+'<script id="main">'+main+C+'</body></html>';
}
function save(){
  if(!dirty()||saving)return;
  if(!artifactApi){setStatus('Saving isn\'t available in this view. Your edits stay on this page until you reload.',true);return;}
  saving=true;setStatus('Saving…');
  artifactApi.publish(buildDoc()).then(function(){saving=false;saved=JSON.stringify(S);setStatus('Saved. Reloading to the new version…');})
  .catch(function(e){saving=false;var c=e&&e.code;
    if(c==='conflict')setStatus('Someone saved a newer version first. Reloading to it; your edits weren\'t saved.',true);
    else if(c==='not_writer'||c==='not_granted'||c==='consent_required'||c==='capability_disabled'||c==='not_declared'){readOnly=true;setStatus('This view is read-only, so edits can\'t be saved. Leave a comment instead.',true);}
    else if(c==='rate_limited')setStatus('Saving too often. Wait a moment, then save again.',true);
    else setStatus('Couldn\'t save ('+(c||'unknown error')+'). Try again in a moment.',true);});
}
window.addEventListener('hashchange',function(){sel=null;editing=false;render();window.scrollTo(0,0);});
render();
if(window.claude&&window.claude.use){window.claude.use('artifact').then(function(a){artifactApi=a;}).catch(function(){});}
})();
