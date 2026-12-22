// Branch & bound over (ready task, PE, tick) on the real Eucalyptus DF / VLIW engine.
function taskEnd(s, id){ var e=-1; for (var p=0;p<s.n;p++){ var cells=s.pes[p].getCells(); for (var i=0;i<cells.size();i++){ var c=cells.get(i); if (c.getTaskId()==id && c.getStatus()!=1 && c.getStatus()!=6) e=i; } } return e+1; }
function taskPE(s, id){ for (var p=0;p<s.n;p++){ var cells=s.pes[p].getCells(); for (var i=0;i<cells.size();i++){ var c=cells.get(i); if (c.getTaskId()==id && c.getStatus()==0) return p+1; } } return 0; }
function dsearch(kind, nPE, banks, G, K, maxT, timeLimitMs){
  var s=new DSim(kind,nPE,banks,G);
  var parents={}, children={}, W={}; for each (var t in G.tasks){ parents[t[0]]=[]; children[t[0]]=[]; W[t[0]]=t[2]; }
  for each (var e in G.edges){ parents[e[1]].push(e[0]); children[e[0]].push(e[1]); }
  var n=G.tasks.length, best={T:maxT||999, plan:null}, nodes=0, done={}, fin={}, plan=[], t0=Date.now(), aborted=false, totalW=0;
  for (var id in W) totalW+=W[id];
  function lb(){ var memo={}; function f(id){ if (done[id]) return fin[id]; if (memo[id]!=null) return memo[id]; var r = parents[id].length==0 ? 1 : 0; for each (var p in parents[id]) r=Math.max(r,f(p)); return memo[id]=r+W[id]+1; }
    var m=0; for (var id in W) m=Math.max(m,f(id)); return m; }
  (function rec(k, usedPE){
    nodes++;
    if (timeLimitMs && (nodes & 255)==0 && Date.now()-t0>timeLimitMs) aborted=true;
    if (aborted) return;
    var T=s.cs.getExecutionTime();
    if (k==n){ if (T<best.T) best={T:T, plan:plan.slice()}; return; }
    if (lb()>=best.T) return;
    for each (var tk in G.tasks){ var id=tk[0]; if (done[id]) continue;
      var ok=true; for each (var p in parents[id]) if(!done[p]) ok=false; if(!ok) continue;
      for (var pe=1; pe<=Math.min(nPE,usedPE+1); pe++){
        var found=0, seen={};
        for (var t=1; t<best.T && found<K; t++){
          var r=s.im(pe,t,id,true); if (r) continue;
          var e=taskEnd(s,id);
          if (seen[e]){ s.cs.undo(); continue; } seen[e]=1; found++;
          if (s.cs.getExecutionTime()<best.T){ done[id]=1; fin[id]=e; plan.push([id,pe,t]); rec(k+1, Math.max(usedPE,pe)); plan.pop(); delete done[id]; delete fin[id]; }
          s.cs.undo();
        }
      }
    }
  })(0, 0);
  return {T:best.T, plan:best.plan, nodes:nodes, aborted:aborted};
}
function dreplay(kind, nPE, banks, G, plan){ var s=new DSim(kind,nPE,banks,G); for each (var p in plan){ var r=s.im(p[1],p[2],p[0],true); if (r){ print("REPLAY FAIL "+p+" "+r); return null; } } return s; }
