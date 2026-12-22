load(arguments[0]+"/plib.js"); load(arguments[0]+"/psearch.js");
function W(L){ var k = 4/L; return {"+":1*k, "*":2*k, "/":5*k}; }
function graph(L){ var w=W(L); return {tasks:[[1,"/",w["/"]],[2,"/",w["/"]],[3,"+",w["+"]],[4,"+",w["+"]],[5,"+",w["+"]],[6,"+",w["+"]],[7,"*",w["*"]],[8,"+",w["+"]]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]}; }
var K = +arguments[1];
for each (var kind in ["dyn","stat"]) for each (var L in [2,4]) for each (var b in (L==1?[1]:[1,L])) {
  var t0=Date.now(); var r=psearch(kind,L,b,graph(L),K,999,240000);
  var s=preplay(kind,L,b,graph(L),r.plan);
  print(kind+" L="+L+" B="+b+" T="+r.T+" S="+s.cs.getAccelerationCoefficient()+" E="+s.cs.getEfficiency()+" nodes="+r.nodes+(r.aborted?" ABORTED":"")+" ms="+(Date.now()-t0)+" plan="+JSON.stringify(r.plan));
}
