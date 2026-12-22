load(arguments[0]+"/plib.js"); load(arguments[0]+"/psearch.js");
function W(L){ var k = 4/L; return {"+":1*k, "*":2*k, "/":5*k}; }
function graphN(L){ var w=W(L); return {tasks:[[1,"/",w["/"]],[2,"/",w["/"]],[3,"+",w["+"]],[4,"+",w["+"]],[5,"+",w["+"]],[6,"+",w["+"]],[7,"*",w["*"]],[8,"+",w["+"]]], edges:[]}; }
for each (var kind in ["dyn","stat"]) for each (var L in [2,4]) for each (var b in [1,L]) {
  var r=psearch(kind,L,b,graphN(L),1,999,120000); print(kind+" L="+L+" B="+b+" T="+r.T+(r.aborted?" ABORTED":"")+" plan="+JSON.stringify(r.plan)); }
