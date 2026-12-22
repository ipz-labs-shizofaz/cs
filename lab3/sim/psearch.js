// Branch & bound over (ready task, immerse tick) on the real Eucalyptus pipeline engine.
// K = how many feasible ticks (starting from the earliest) are tried for each task.
// Lower bound: the next op enters layer 1 only after the previous leaves it, every op spends
// at least w ticks in layer 1, and the last op needs P*w ticks from entering layer 1 to its write.
function psearch(kind, layers, banks, G, K, maxT, timeLimitMs){
  var s=new PSim(kind,layers,banks,G);
  var n=G.tasks.length, parents={}, W={}; for each (var t in G.tasks){ parents[t[0]]=[]; W[t[0]]=t[2]; }
  for each (var e in G.edges) parents[e[1]].push(e[0]);
  var best={T:maxT||999, plan:null}, nodes=0, done={}, plan=[], t0=Date.now(), aborted=false;
  function lb(tLast, wLast){ var sum=0, mn=1e9; for (var id in W) if(!done[id]){ sum+=W[id]; if (W[id]<mn) mn=W[id]; }
    if (mn==1e9) return 0; return tLast + wLast + sum + (layers-1)*mn; }
  (function rec(k, tLast, wLast){
    nodes++;
    if (timeLimitMs && (nodes & 255)==0 && Date.now()-t0>timeLimitMs){ aborted=true; }
    if (aborted) return;
    if (k==n){ var T=s.cs.getExecutionTime(); if (T<best.T) best={T:T, plan:plan.slice()}; return; }
    if (k>0 && lb(tLast,wLast)>=best.T) return;
    for each (var tk in G.tasks){ var id=tk[0]; if (done[id]) continue;
      var ok=true; for each (var p in parents[id]) if(!done[p]) ok=false; if(!ok) continue;
      var found=0;
      for (var t=Math.max(1,tLast+1); t<best.T && found<K; t++){
        var r=s.im(t,id,true); if (r) continue;
        found++;
        var T=s.cs.getExecutionTime();
        if (T<best.T){ done[id]=1; plan.push([id,t]); rec(k+1, t, W[id]); plan.pop(); delete done[id]; }
        s.cs.undo();
      }
    }
  })(0, 0, 0);
  return {T:best.T, plan:best.plan, nodes:nodes, aborted:aborted};
}
function preplay(kind, layers, banks, G, plan){ var s=new PSim(kind,layers,banks,G); for each (var p in plan){ var r=s.im(p[1],p[0],true); if (r){ print("REPLAY FAIL "+p+" "+r); return null; } } return s; }
