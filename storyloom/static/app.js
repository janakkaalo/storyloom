// StoryLoom client: inventory, visited, search, map, locked choices
(function(){
  const INV_KEY = "storyloom:inv";
  const VISITED_KEY = "storyloom:visited";

  function getInv(){ try{ return JSON.parse(localStorage.getItem(INV_KEY)||"[]"); }catch{ return [];} }
  function setInv(v){ localStorage.setItem(INV_KEY, JSON.stringify(v)); }
  function getVisited(){ try{ return JSON.parse(localStorage.getItem(VISITED_KEY)||"[]"); }catch{ return [];} }
  function setVisited(v){ localStorage.setItem(VISITED_KEY, JSON.stringify(v)); }

  const nodeId = document.body.dataset.node;
  if(nodeId){
    let visited = getVisited();
    if(!visited.includes(nodeId)){
      visited.push(nodeId);
      setVisited(visited);
    }
    // auto-collect inventory_add if page contains it (parse from DOM)
    const adds = [...document.querySelectorAll(".inv:not(.req)")].map(e=>e.textContent.trim());
    if(adds.length){
      let inv = getInv();
      let changed=false;
      adds.forEach(item=>{
        if(!inv.includes(item)){ inv.push(item); changed=true; }
      });
      if(changed) setInv(inv);
    }
  }

  function renderInv(){
    const inv = getInv();
    const list = document.getElementById("inventory-list");
    const count = document.getElementById("inv-count");
    if(count) count.textContent = inv.length;
    if(list){
      if(inv.length===0) list.innerHTML="<li><em>Empty — find items on your journey</em></li>";
      else list.innerHTML = inv.map(i=>`<li>◆ ${i}</li>`).join("");
    }
    const vcount = document.getElementById("visited-count");
    if(vcount) vcount.textContent = getVisited().length;
  }

  function lockChoices(){
    const inv = getInv();
    document.querySelectorAll(".choice-link[data-requires]").forEach(a=>{
      const reqs = a.dataset.requires.split(",").filter(Boolean);
      const missing = reqs.filter(r=>!inv.includes(r));
      if(missing.length){
        a.classList.add("locked");
        a.title = "Requires: " + missing.join(", ");
        const orig = a.textContent;
        a.textContent = orig + " (needs " + missing.join(", ") + ")";
      }
    });
  }

  document.addEventListener("DOMContentLoaded", ()=>{
    renderInv();
    lockChoices();
    const foot = document.getElementById("foot-node");
    if(foot && nodeId) foot.textContent = nodeId;

    const reset = document.getElementById("reset-progress");
    if(reset) reset.addEventListener("click", (e)=>{
      e.preventDefault();
      localStorage.removeItem(INV_KEY);
      localStorage.removeItem(VISITED_KEY);
      renderInv();
      lockChoices();
      alert("Progress reset.");
      location.reload();
    });
    const clearBtn = document.getElementById("clear-history");
    if(clearBtn) clearBtn.addEventListener("click", ()=>{
      localStorage.removeItem(VISITED_KEY);
      renderInv();
    });

    // Search
    const searchInput = document.getElementById("search");
    const results = document.getElementById("search-results");
    if(searchInput && results){
      let index=[];
      fetch("search.json").then(r=>r.json()).then(data=>{ index=data; }).catch(()=>{});
      searchInput.addEventListener("input", ()=>{
        const q = searchInput.value.toLowerCase().trim();
        if(!q){ results.innerHTML=""; return; }
        const hits = index.filter(x=> (x.title+x.description+x.body+x.tags.join(" ")).toLowerCase().includes(q)).slice(0,8);
        results.innerHTML = hits.map(h=>`<li><a href="${h.id}.html"><strong>${h.title}</strong></a> <code>${h.id}</code><br/><small>${h.description||h.body.slice(0,90)}</small></li>`).join("") || "<li><em>No results</em></li>";
      });
    }

    // Map rendering
    const mapContainer = document.getElementById("map-container");
    const graphDataEl = document.getElementById("graph-data");
    if(mapContainer && graphDataEl){
      try{
        const graph = JSON.parse(graphDataEl.textContent);
        // Simple canvas-like rendering with divs + arrows
        let html = '<div style="display:flex;flex-wrap:wrap;gap:12px;">';
        for(const [id, node] of Object.entries(graph)){
          html += `<div style="border:1px solid #2a2740;background:#232136;padding:10px;border-radius:10px;min-width:180px;flex:1 1 200px;">
            <strong><a href="${id}.html">${node.title}</a></strong> <code>${id}</code>
            ${node.ending?'<span class="badge">ENDING</span>':''}
            <div style="margin-top:6px;font-size:0.85rem;color:#a0a0b8;">${node.choices.length} choices</div>
            <ul style="margin:6px 0 0 16px;padding:0;">${node.choices.map(c=>`<li>${c.text} → <a href="${c.target}.html">${c.target}</a></li>`).join("")}</ul>
          </div>`;
        }
        html += '</div>';
        // also render SVG edges overview
        html += '<svg width="100%" height="120" style="margin-top:12px;background:#0f0e17;border-radius:8px;"><text x="10" y="20" fill="#a0a0b8" font-size="12">Interactive map — click any passage to jump</text>';
        // crude line: just decorative
        html += '<line x1="20" y1="40" x2="95%" y2="90" stroke="#ff8906" stroke-dasharray="6 4" opacity="0.4"/></svg>';
        mapContainer.innerHTML = html;
      }catch(e){
        mapContainer.textContent = "Map failed to load: "+e;
      }
    }
  });
})();
