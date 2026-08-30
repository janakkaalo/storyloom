// StoryLoom — glass, reveals, inventory, search, map
(function(){
  const INV_KEY="storyloom:inv", VISITED_KEY="storyloom:visited";
  const getInv=()=>{try{return JSON.parse(localStorage.getItem(INV_KEY)||"[]")}catch{return[]}};
  const setInv=v=>localStorage.setItem(INV_KEY,JSON.stringify(v));
  const getVisited=()=>{try{return JSON.parse(localStorage.getItem(VISITED_KEY)||"[]")}catch{return[]}};
  const setVisited=v=>localStorage.setItem(VISITED_KEY,JSON.stringify(v));

  const nodeId=document.body.dataset.node;
  if(nodeId){
    let visited=getVisited();
    if(!visited.includes(nodeId)){visited.push(nodeId);setVisited(visited)}
    const adds=[...document.querySelectorAll(".inv:not(.req)")].map(e=>e.textContent.trim());
    if(adds.length){
      let inv=getInv(),changed=false;
      adds.forEach(item=>{if(!inv.includes(item)){inv.push(item);changed=true}});
      if(changed)setInv(inv);
    }
  }

  function renderInv(){
    const inv=getInv(), visited=getVisited();
    const list=document.getElementById("inventory-list");
    const count=document.getElementById("inv-count");
    if(count) count.textContent=inv.length;
    if(list){
      if(inv.length===0) list.innerHTML="<li><em>Empty — find items on your journey</em></li>";
      else list.innerHTML=inv.map(i=>`<li>◆ ${i}</li>`).join("");
    }
    const vcount=document.getElementById("visited-count");
    if(vcount) vcount.textContent=visited.length;
    const fill=document.getElementById("progress-fill");
    if(fill){
      // try to get total from search.json or fallback 22
      let total=22;
      // if graph data exists, use its size
      const gd=document.getElementById("graph-data");
      if(gd){try{total=Object.keys(JSON.parse(gd.textContent)).length}catch{}}
      const pct=Math.min(100, Math.round(visited.length/total*100));
      fill.style.width=pct+"%";
      fill.title=pct+"% explored";
    }
  }
  function lockChoices(){
    const inv=getInv();
    document.querySelectorAll(".choice-link[data-requires]").forEach(a=>{
      const reqs=a.dataset.requires.split(",").filter(Boolean);
      const missing=reqs.filter(r=>!inv.includes(r));
      if(missing.length){
        a.classList.add("locked");
        a.title="Requires: "+missing.join(", ");
        if(!a.dataset.orig) a.dataset.orig=a.textContent;
        a.innerHTML=`<span class="choice-arrow">🔒</span> ${a.dataset.orig} <small>(needs ${missing.join(", ")})</small>`;
      }
    });
  }

  // Reveal on scroll
  function initReveal(){
    const els=[...document.querySelectorAll(".reveal")];
    if(!els.length) return;
    if(!("IntersectionObserver" in window)){
      els.forEach(e=>e.classList.add("visible"));
      return;
    }
    const io=new IntersectionObserver((entries)=>{
      entries.forEach(ent=>{
        if(ent.isIntersecting){
          ent.target.classList.add("visible");
          io.unobserve(ent.target);
        }
      });
    },{threshold:.12});
    els.forEach((el,i)=>{
      el.style.transitionDelay=(i*45)+"ms";
      io.observe(el);
    });
    // also reveal immediately if already in viewport after short delay
    setTimeout(()=>els.forEach(e=>{
      const r=e.getBoundingClientRect();
      if(r.top < window.innerHeight) e.classList.add("visible");
    }), 300);
  }

  // Parallax for hero images
  function initParallax(){
    const heroes=[...document.querySelectorAll(".hero-bg, .page-hero-bg, .passage-hero img")];
    if(!heroes.length) return;
    let ticking=false;
    window.addEventListener("scroll",()=>{
      if(ticking) return;
      ticking=true;
      requestAnimationFrame(()=>{
        const y=window.scrollY;
        heroes.forEach(el=>{
          const rect=el.getBoundingClientRect();
          // subtle parallax: translateY based on scroll
          const speed = el.classList.contains("hero-bg") ? 0.12 : 0.06;
          const off = (y * speed);
          if(el.tagName==="IMG"){
            el.style.transform=`scale(1.06) translateY(${off*0.2}px)`;
          } else {
            el.style.transform=`translateY(${off}px) scale(1.02)`;
          }
        });
        ticking=false;
      });
    },{passive:true});
  }

  document.addEventListener("DOMContentLoaded",()=>{
    renderInv(); lockChoices(); initReveal(); initParallax();
    const foot=document.getElementById("foot-node");
    if(foot && nodeId) foot.textContent=nodeId;

    document.getElementById("reset-progress")?.addEventListener("click",e=>{
      e.preventDefault();
      localStorage.removeItem(INV_KEY);localStorage.removeItem(VISITED_KEY);
      renderInv(); lockChoices(); alert("Progress reset — the loom is fresh.");
      location.reload();
    });
    document.getElementById("clear-history")?.addEventListener("click",()=>{
      localStorage.removeItem(VISITED_KEY); renderInv();
    });

    // Search
    const searchInput=document.getElementById("search");
    const results=document.getElementById("search-results");
    if(searchInput && results){
      let index=[];
      fetch("search.json").then(r=>r.json()).then(d=>index=d).catch(()=>{});
      searchInput.addEventListener("input",()=>{
        const q=searchInput.value.toLowerCase().trim();
        if(!q){results.innerHTML="";return}
        const hits=index.filter(x=>(x.title+x.description+x.body+x.tags.join(" ")).toLowerCase().includes(q)).slice(0,8);
        results.innerHTML=hits.map(h=>`<li class="glass" style="padding:10px"><a href="${h.id}.html"><strong>${h.title}</strong></a> <code>${h.id}</code><br><small>${h.description||h.body.slice(0,90)}</small></li>`).join("") || "<li><em>No results</em></li>";
      });
    }

    // Map rendering
    const mapContainer=document.getElementById("map-container");
    const graphDataEl=document.getElementById("graph-data");
    if(mapContainer && graphDataEl){
      try{
        const graph=JSON.parse(graphDataEl.textContent);
        let html='<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;">';
        for(const [id,node] of Object.entries(graph)){
          const imgSrc = document.querySelector(`.map-thumb`) ? "" : ""; // placeholder
          // find thumb via list item already has it, but for card we generate fresh thumb via fallback map
          html+=`<div class="glass" style="padding:12px;display:flex;flex-direction:column;gap:8px;">
            <div style="display:flex;justify-content:space-between;align-items:center;"><strong><a href="${id}.html">${node.title}</a></strong> ${node.ending?'<span class="badge">ENDING</span>':''}</div>
            <code style="color:#94a3b8">${id}</code>
            <div style="font-size:.85rem;color:#cbd5e1">${node.choices.length} threads</div>
            <ul style="margin:6px 0 0 16px;padding:0;font-size:.88rem;">${node.choices.map(c=>`<li>${c.text} → <a href="${c.target}.html">${c.target}</a></li>`).join("")}</ul>
          </div>`;
        }
        html+='</div>';
        html+=`<div class="glass" style="margin-top:14px;padding:14px;text-align:center;color:#94a3b8">✦ Click any passage to travel — your inventory persists across the loom ✦</div>`;
        mapContainer.innerHTML=html;
        // stagger reveal for map cards
        mapContainer.querySelectorAll(".glass").forEach((el,i)=>{
          el.classList.add("reveal"); el.style.transitionDelay=(i*30)+"ms";
          setTimeout(()=>el.classList.add("visible"), 100+i*30);
        });
      }catch(e){mapContainer.textContent="Map failed: "+e}
    }

    // Add subtle hover tilt to glass cards
    document.querySelectorAll(".glass").forEach(card=>{
      card.addEventListener("mousemove", (e)=>{
        const r=card.getBoundingClientRect();
        const x=(e.clientX - r.left)/r.width - .5;
        const y=(e.clientY - r.top)/r.height - .5;
        card.style.transform=`perspective(800px) rotateX(${(-y*4).toFixed(2)}deg) rotateY(${(x*4).toFixed(2)}deg) translateZ(0)`;
      });
      card.addEventListener("mouseleave", ()=>{card.style.transform=""});
    });
  });
})();
