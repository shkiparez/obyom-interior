const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)], H=document.documentElement, PAGE=document.body.dataset.page;
const calm=matchMedia("(prefers-reduced-motion:reduce)").matches, small=matchMedia("(max-width:900px)").matches;
const money=n=>Math.round(n).toLocaleString("ru-RU").replace(/\s/g,"\u00a0")+"\u00a0₸";
const wa=t=>`https://wa.me/${STUDIO.whatsapp}?text=${encodeURIComponent(t)}`, HELLO="Здравствуйте! Хочу обсудить дизайн квартиры.";
const plural=(n,a,b,c)=>n%10==1&&n%100!=11?a:n%10>1&&n%10<5&&(n%100<10||n%100>20)?b:c, weeks=n=>`${n} ${plural(n,"неделя","недели","недель")}`;
H.style.setProperty("--ar",ROOM.w+"/"+ROOM.h);

/* шапка и подвал */
const LINKS=[["projects","Проекты"],["price","Цены"],["contacts","Контакты"]];
$("header").innerHTML=`<a class="logo" href="index.html"><svg viewBox="0 0 30 30" aria-hidden="true"><path d="M3 9 13 3v14L3 24zM13 3l14 5v14l-14-5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M13 17 27 22 17 28 3 24z" fill="#b5583d"/></svg>${STUDIO.name}</a><nav id="nav">${LINKS.map(([p,t])=>`<a href="${p}.html"${p==PAGE?' aria-current="page"':""}>${t}</a>`).join("")}</nav><a class="btn" href="${wa(HELLO)}" target="_blank" rel="noopener">Написать нам</a><button class="burger" aria-label="Меню" aria-expanded="false" aria-controls="nav"><i></i></button>`;
$("footer").innerHTML=`<div class="big"><h2>Покажите нам свои стены</h2><a class="btn lamp" href="${wa(HELLO)}" target="_blank" rel="noopener">Написать в WhatsApp</a></div><div class="cols"><a href="tel:${STUDIO.phone.replace(/[^+\d]/g,"")}">${STUDIO.phone}</a><a href="${STUDIO.map}" target="_blank" rel="noopener">${STUDIO.address}</a><span>${STUDIO.hours}</span>${STUDIO.demo?"<p>Демонстрационный макет. Студия, проекты и цены вымышлены.</p>":""}</div>`;
$(".burger").onclick=e=>{const o=H.classList.toggle("menu");e.currentTarget.setAttribute("aria-expanded",o);document.body.style.overflow=o?"hidden":""};
addEventListener("keydown",e=>e.key=="Escape"&&H.classList.contains("menu")&&$(".burger").click());

/* шапка белая только над тёмными блоками, над светлыми тёмная */
const isDark=s=>s.matches("footer,.calc,.case.nt")||s.matches(".pro")&&!s.classList.contains("sun")||s.matches(".hero")&&H.classList.contains("eve");
const tone=()=>{const s=$$("main>section,.case,footer").find(s=>{const r=s.getBoundingClientRect();return r.top<=38&&r.bottom>38});$("header").classList.toggle("dk",!!s&&isDark(s))};
addEventListener("scroll",tone,{passive:true});addEventListener("resize",tone);addEventListener("click",()=>requestAnimationFrame(tone));

/* первый экран: чертёж → бетон → комната → вечер */
const hero=$(".hero"); let heroTick=()=>{};
if(hero){
  const cv=$("canvas",hero), g=cv.getContext("2d"), dir=small?"img/m/":"img/d/", step=small?2:1, A=ROOM.a, B=ROOM.b, C=ROOM.c;
  const blobs={}, bmp=new Map(), busy=new Set(); let cur=A, goal=A, lastDraw="", err=0;
  $(".room svg").innerHTML=ROOM.lines.map(l=>`<polyline pathLength="1" points="${l.map(p=>p.join()).join(" ")}"/>`).join("");
  const get=(f,n=3)=>fetch(dir+f+".webp").then(r=>{if(!r.ok)throw 0;return r.blob()}).then(b=>blobs[f]=b).catch(e=>{if(!n)throw e;return new Promise(r=>setTimeout(r,250*(4-n))).then(()=>get(f,n-1))});
  const decode=f=>{if(bmp.has(f)||busy.has(f)||!blobs[f])return;busy.add(f);createImageBitmap(blobs[f]).then(b=>{bmp.set(f,b);lastDraw=""},()=>{}).finally(()=>busy.delete(f))};
  /* в памяти держим только кадры рядом с текущим */
  const KEEP=small?46:26, AHEAD=small?14:12;
  const near=(f,d)=>{const s=Math.round((f-A)/step)*step+A;for(let i=0;i<=AHEAD;i++){const q=s+i*step*d;if(q>=A&&q<=C)decode(q)}decode(s-step*d);decode(s+step*d);
    if(bmp.size>KEEP)for(const k of [...bmp.keys()].sort((a,b)=>Math.abs(b-f)-Math.abs(a-f)).slice(0,bmp.size-KEEP)){if(k==B)continue;bmp.get(k).close();bmp.delete(k)}};
  const size=()=>{const r=cv.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2),w=Math.min(Math.round(r.width*d),small?900:1500);if(w&&cv.width!=w){cv.width=w;cv.height=Math.round(w*ROOM.h/ROOM.w);lastDraw=""}};
  const draw=f=>{
    const s=Math.min(C-step,Math.floor((f-A)/step)*step+A), t=(f-s)/step; let a=bmp.get(s), b=bmp.get(s+step);
    if(!a&&!b){let k=null;for(const q of bmp.keys())if(k===null||Math.abs(q-f)<Math.abs(k-f))k=q;a=bmp.get(k)}
    if(!a&&!b)return; const id=[s,t.toFixed(2),!!a,!!b,cv.width].join(); if(id==lastDraw)return; lastDraw=id;
    g.clearRect(0,0,cv.width,cv.height);
    if(a&&b&&t>.02){g.globalCompositeOperation="lighter";g.globalAlpha=1-t;g.drawImage(a,0,0,cv.width,cv.height);g.globalAlpha=t;g.drawImage(b,0,0,cv.width,cv.height);g.globalAlpha=1;g.globalCompositeOperation="source-over"}
    else g.drawImage(a||b,0,0,cv.width,cv.height)};
  /* прокрутка ведёт всё: вверху бетон, дальше комната собирается, потом вечер. Доли пути по первому экрану: */
  const btn=$$(".when button"), stage=$(".stage",hero), P0=.03, P1=.56, P2=.66, P3=.92, STOP=[0,.61,.96]; let state="", full=true;
  const path=()=>Math.max(1,hero.offsetHeight-stage.offsetHeight), top0=()=>hero.getBoundingClientRect().top+scrollY;
  const prog=()=>Math.min(1,Math.max(0,(scrollY-top0())/path())), part=(p,a,b)=>Math.min(1,Math.max(0,(p-a)/(b-a)));
  const frameAt=p=>p<P2?(full?A+(B-A)*part(p,P0,P1):B):B+(C-B)*part(p,P2,P3);
  const paint=()=>{const n=part(cur,B,C), b=part(cur,A,B-6), i=n>.5?2:cur<B-8?0:1, id=n.toFixed(3)+b.toFixed(3); if(id==state)return; state=id;
    H.style.setProperty("--n",n.toFixed(3)); H.style.setProperty("--b",b.toFixed(3)); H.classList.toggle("eve",n>.5); tone(); btn.forEach((x,k)=>x.setAttribute("aria-pressed",k==i))};
  let last=performance.now(), go=null, ready=false;
  /* кнопки просто прокручивают страницу к нужному месту, поэтому кнопка и прокрутка всегда совпадают */
  btn.forEach((b,i)=>b.onclick=()=>{const from=scrollY,to=top0()+path()*STOP[i];go={from,to,t0:performance.now(),ms:Math.min(2400,Math.max(500,Math.abs(to-from)*1.5))}});
  for(const e of ["wheel","touchstart","keydown"])addEventListener(e,()=>go=null,{passive:true});
  heroTick=now=>{const dt=Math.min(60,now-last);last=now;if(!ready)return;
    if(go){const t=Math.min(1,Math.max(0,(now-go.t0)/go.ms));scrollTo({top:go.from+(go.to-go.from)*(t<.5?2*t*t:1-(2-2*t)**2/2),behavior:"instant"});if(t>=1)go=null}
    if(hero.getBoundingClientRect().bottom<0){H.style.setProperty("--n",0);state="";return}
    const was=cur; goal=frameAt(prog()); cur+=(goal-cur)*(1-Math.exp(-dt/90)); if(Math.abs(goal-cur)<.02)cur=goal;
    near(cur,cur>=was?1:-1);draw(cur);paint()};
  addEventListener("resize",size);size();
  /* загрузка */
  const all=[];for(let f=A;f<=C;f+=step)all.push(f); const first=all.filter(f=>f<=B&&f!=B), rest=all.filter(f=>f>B);
  const pool=async(l,cb,n=8)=>{let i=0;await Promise.all(Array.from({length:n},async()=>{while(i<l.length){const f=l[i++];try{await get(f)}catch{err++}cb&&cb()}}))};
  const need=()=>get(B).then(b=>createImageBitmap(b)).then(b=>{bmp.set(B,b);lastDraw=""}).catch(()=>{});
  const warm=()=>{if(small)all.forEach(decode)}; /* на телефоне все кадры помещаются в память: быстрый свайп не показывает пропусков */
  if(H.classList.contains("load")){
    scrollTo(0,0); const pct=$(".pct"), svg=$(".room svg"), t0=performance.now(), MIN=1400, MAX=9000; let done=0, ok=false;
    need(); pool(first,()=>done++).then(()=>ok=err<4);
    const tick=()=>{const t=performance.now()-t0,p=Math.min(1,t/MIN,Math.max(done/first.length,t/MAX));svg.style.setProperty("--p",p);pct.textContent=Math.round(p*100);
      if(p<1)return requestAnimationFrame(tick);
      full=ok||Object.keys(blobs).length>first.length-4; cur=full?A:B; ready=true; near(cur,1);
      setTimeout(()=>{H.classList.remove("load");pool(rest).then(warm)},180)};
    requestAnimationFrame(tick);
  }else{cur=frameAt(prog());ready=true;const s=Math.round((cur-A)/step)*step+A;
    get(s).then(()=>decode(s),()=>{}).then(()=>pool(all.filter(f=>f!=s).sort((a,b)=>Math.abs(a-s)-Math.abs(b-s)))).then(warm)}
}

/* проекты с выключателем */
const two=(p,e="")=>`<img class="da" src="img/${p.img}.webp" alt="${p.name}, день"${e}><img class="ni" src="img/${p.img}-n.webp" alt="" aria-hidden="true"${e}>`;
if($(".pro")){
  const s=$(".pro"),pic=$(".pic",s),info=$(".info",s),pk=$(".pick",s),sw=$(".switch",s);let at=0;
  pk.innerHTML=PROJECTS.map(p=>`<button><img src="img/${p.img}-n.webp" alt="" loading="lazy">${p.name}</button>`).join("");
  const go=(i,an=true)=>{at=(i+PROJECTS.length)%PROJECTS.length;const p=PROJECTS[at];pic.innerHTML=two(p);info.innerHTML=`<h3>${p.name}</h3><p>${p.text}</p><div class="nums"><div><b>${p.area} м²</b><span>площадь</span></div><div><b>${p.weeks}</b><span>${plural(p.weeks,"неделя","недели","недель")} работы</span></div></div><a class="link" href="projects.html#${p.id}">Подробнее о проекте</a>`;
    $$("button",pk).forEach((b,k)=>b.setAttribute("aria-pressed",k==at));if(an&&!calm){pic.classList.remove("in");void pic.offsetWidth;pic.classList.add("in")}};
  $$("button",pk).forEach((b,i)=>b.onclick=()=>go(i));go(0,false);
  sw.onclick=()=>{const d=s.classList.toggle("sun");$("span",sw).textContent=d?"Вечер":"День";$$("img",pk).forEach((im,i)=>im.src=`img/${PROJECTS[i].img}${d?"":"-n"}.webp`)};
  let x0=null;pic.onpointerdown=e=>x0=e.clientX;pic.onpointerup=e=>{if(x0!==null&&Math.abs(e.clientX-x0)>40)go(at+(e.clientX<x0?1:-1));x0=null};pic.onpointercancel=()=>x0=null;
}
if($("#cases")){$("#cases").innerHTML=PROJECTS.map(p=>`<article class="case" id="${p.id}"><div class="pic">${two(p,' loading="lazy"')}</div><div class="info rv"><h2>${p.name}</h2><p>${p.text}</p><div class="nums"><div><b>${p.area} м²</b><span>площадь</span></div><div><b>${p.weeks}</b><span>${plural(p.weeks,"неделя","недели","недель")} работы</span></div></div><ul class="mats">${p.mat.map(m=>`<li>${m}</li>`).join("")}</ul><button class="lt" aria-pressed="false">Включить вечер</button></div></article>`).join("");
  $$(".case").forEach(c=>$(".lt",c).onclick=e=>{const n=c.classList.toggle("nt");e.target.textContent=n?"Вернуть день":"Включить вечер";e.target.setAttribute("aria-pressed",n)});if(location.hash)requestAnimationFrame(()=>$(location.hash)?.scrollIntoView())}

/* до и после */
if($(".cmp")){const c=$(".cmp"),r=$("input",c),set=v=>{v=Math.min(97,Math.max(3,v));c.style.setProperty("--x",v+"%");r.value=v};let on=false,touched=false;
  const at=e=>{const b=c.getBoundingClientRect();set((e.clientX-b.left)/b.width*100)};
  c.onpointerdown=e=>{on=touched=true;try{c.setPointerCapture(e.pointerId)}catch{}at(e)};c.onpointermove=e=>on&&at(e);c.onpointerup=c.onpointercancel=()=>on=false;r.oninput=()=>{touched=true;set(+r.value)};
  if(!calm)new IntersectionObserver((e,o)=>{if(!e[0].isIntersecting)return;o.disconnect();const t0=performance.now();(function f(t){if(touched)return;const k=Math.min(1,(t-t0)/2200);set(k<0?92:92-44*(1-(1-k)**3));k<1&&requestAnimationFrame(f)})(t0)},{threshold:.45}).observe(c)}

/* палитры */
if($(".pal")){const s=$(".pal"),pic=$(".pic",s),sw=$(".sw",s);
  sw.innerHTML=PALETTES.map(p=>`<button style="--c:${p.color}"><span></span><b>${p.name}</b><small>${p.text}</small></button>`).join("");
  let n=0;const go=(i,first)=>{const p=PALETTES[i],id=++n,im=new Image();im.alt=`Гостиная, палитра «${p.name}»`;im.src=`img/${p.img}.webp`;$$("button",sw).forEach((b,k)=>b.setAttribute("aria-pressed",k==i));
    im.decode().catch(()=>{}).then(()=>{if(id!=n)return;s.style.setProperty("--pb",p.bg);if(!first&&!calm)im.className="new";pic.append(im);const old=$$("img",pic).slice(0,-1);first||calm?old.forEach(o=>o.remove()):setTimeout(()=>old.forEach(o=>o.remove()),1050)})};
  $$("button",sw).forEach((b,i)=>b.onclick=()=>go(i));go(0,true);new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();PALETTES.forEach(p=>new Image().src=`img/${p.img}.webp`)}},{rootMargin:"600px"}).observe(s)}

/* этапы */
if($(".steps ol"))$(".steps ol").innerHTML=STEPS.map(([t,x],i)=>`<li class="rv" style="--i:${i}"><img src="img/step${i+1}.webp" alt="" loading="lazy"><h3>${t}</h3><p>${x}</p></li>`).join("");

/* калькулятор */
if($(".calc")){const c=$(".calc"),op=$(".opt",c),r=$("#m2"),sum=$(".res strong",c);let at=1,shown=0,raf=0;
  op.innerHTML=PLANS.map(p=>`<button><span>${p.name}</span><small>${money(p.price)} за м²</small></button>`).join("");
  const go=()=>{const p=PLANS[at],m=+r.value,t=p.price*m,w=Math.round(p.w+p.k*m/10);$$("button",op).forEach((b,k)=>b.setAttribute("aria-pressed",k==at));$("#m2o").textContent=m+" м²";r.style.setProperty("--v",(m-r.min)/(r.max-r.min)*100+"%");
    $(".term",c).textContent=`Примерно ${weeks(w)}. Точную сумму назовём после замера.`;$(".res .btn",c).href=wa(`Здравствуйте! Интересует «${p.name}», квартира ${m} м². По калькулятору ${money(t)}.`);
    cancelAnimationFrame(raf);const from=shown,t0=performance.now();(function f(n){const k=calm?1:Math.min(1,Math.max(0,(n-t0)/420));shown=from+(t-from)*(1-(1-k)**3);sum.textContent=money(k<1?Math.round(shown/1000)*1000:t);if(k<1)raf=requestAnimationFrame(f)})(t0)};
  $$("button",op).forEach((b,i)=>b.onclick=()=>{at=i;go()});r.oninput=go;go()}
if($(".plans"))$(".plans").innerHTML=PLANS.map((p,i)=>`<article class="rv" style="--i:${i}"><h3>${p.name}</h3><div class="cost">${money(p.price)} за м²</div><p>${p.text}</p><ul>${p.list.map(l=>`<li>${l}</li>`).join("")}</ul></article>`).join("");
if($("#faq"))$("#faq").innerHTML=FAQ.map(([q,a])=>`<details name="q"><summary>${q}</summary><p>${a}</p></details>`).join("");
if($(".cont dl"))$(".cont dl").innerHTML=`<div><dt>Телефон</dt><dd><a href="tel:${STUDIO.phone.replace(/[^+\d]/g,"")}">${STUDIO.phone}</a></dd></div><div><dt>Студия</dt><dd>${STUDIO.city}, ${STUDIO.address}</dd></div><div><dt>Часы работы</dt><dd>${STUDIO.hours}</dd></div><div><a class="btn" href="${wa(HELLO)}" target="_blank" rel="noopener">Написать в WhatsApp</a></div>`;
$$("[data-wa]").forEach(a=>{a.href=wa(a.dataset.wa||HELLO);a.target="_blank";a.rel="noopener"});

/* появление блоков и шапка */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}}),{rootMargin:"0px 0px -8% 0px"});$$(".rv").forEach(e=>io.observe(e));
const hd=$("header");let y0=scrollY;
const head=()=>{const y=scrollY,end=hero?hero.offsetHeight-innerHeight-10:10;hd.classList.toggle("on",y>end);if(Math.abs(y-y0)>6){hd.classList.toggle("up",y>y0&&y>end);y0=y}};addEventListener("scroll",head,{passive:true});head();tone();
if(hero)(function loop(t){heroTick(t);requestAnimationFrame(loop)})(performance.now());
