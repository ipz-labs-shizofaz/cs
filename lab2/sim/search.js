// generic B&B scheduler over Eucalyptus MatrixCS
function calcIntervals(sim){ // taskId -> {pe, start, end}
  var res={}; for each (var pe in sim.top.getAllProcessors()){ var cells=pe.getCells(); for (var i=0;i<cells.size();i++){ var c=cells.get(i); var st=c.getStatus(); if ((st==0||st==7||st==8) && c.getTaskId()>0){ var id=c.getTaskId(); if(!res[id]) res[id]={pe:pe.getId(),start:i,end:i}; else res[id].end=i; } } } return res; }
function transfers(sim){ var out=[]; for each (var pe in sim.top.getAllProcessors()){ var cells=pe.getCells(); for (var i=0;i<cells.size();i++){ var c=cells.get(i); if (c.getTransferStatus()==4 /*SEND*/) out.push({t:i, task:c.getTransferTaskId(), from:pe.getId(), to:null, src:c.getFromProcId(), dst:c.getToProcId()}); } } return out; }
function strictOK(iv, ops){ var ids=Object.keys(iv); for (var a=0;a<ids.length;a++) for (var b=a+1;b<ids.length;b++){ var x=iv[ids[a]], y=iv[ids[b]]; if (x.start<=y.end && y.start<=x.end){ if (x.start!=y.start || ops[ids[a]]!=ops[ids[b]]) return false; } } return true; }
function search(G, top, orders, strict, maxT){
  var ops={}; for each (var t in G.tasks) ops[t[0]]=t[1];
  var best={T:maxT||40, plan:null}; var nodes=0;
  var nPE=top.getAllProcessors().size();
  for each (var order in orders){
    var sim=new Sim(top, mkTree(G.tasks,G.edges));
    // need fresh topology PEs per sim: rebuild
    var plan=[];
    (function rec(k){
      nodes++;
      if (k==order.length){ var T=sim.cs.getExecutionTime(); if (T<best.T){ best={T:T, plan:plan.slice()}; } return; }
      var task=order[k];
      var usedPE={}; for each (var p in plan) usedPE[p[1]]=1;
      for (var pe=1; pe<=nPE; pe++){
        for (var t=1; t<best.T; t++){
          var r=sim.im(pe,t,task,true);
          if (r) continue;
          var T=sim.cs.getExecutionTime();
          var ok = T<best.T;
          if (ok && strict) ok = strictOK(calcIntervals(sim), ops);
          if (ok){ plan.push([task,pe,t]); rec(k+1); plan.pop(); }
          sim.cs.undo();
          break; // earliest feasible t only
        }
      }
    })(0);
  }
  return {best:best, nodes:nodes};
}
function replay(G, top, plan){ var sim=new Sim(top, mkTree(G.tasks,G.edges)); for each (var p in plan){ var r=sim.im(p[1],p[2],p[0],true); if (r) { print("REPLAY FAIL "+p+" "+r); return null; } } return sim; }
