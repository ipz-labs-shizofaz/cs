load(arguments[0]+"/plib.js"); load(arguments[0]+"/psearch.js");
function W(L,addK){ var k = 4/L; return {"+":(addK?1:k), "*":2*k, "/":5*k}; }
function graphT(L,a){ var w=W(L,a); return {tasks:[[1,"/",w["/"]],[2,"/",w["/"]],[3,"+",w["+"]],[4,"+",w["+"]],[5,"+",w["+"]],[6,"+",w["+"]],[7,"*",w["*"]],[8,"+",w["+"]]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]}; }
function graphO(L,a){ var w=W(L,a); return {tasks:[[1,"/",w["/"]],[2,"/",w["/"]],[3,"+",w["+"]],[4,"+",w["+"]],[5,"+",w["+"]],[6,"+",w["+"]],[7,"*",w["*"]],[8,"+",w["+"]]], edges:[[2,4],[1,5],[3,5],[4,6],[6,7],[5,8],[7,8]]}; }
print("--- stat L4 B1 with B4 plan:");
var s=new PSim("stat",4,1,graphT(4)); var pl=[[3,1],[4,3],[2,7],[1,12],[6,32],[5,34],[7,38],[8,48]]; for each (var p in pl) s.im(p[1],p[0]);
print("--- ORIGINAL graph");
for each (var kind in ["dyn","stat"]) for each (var L in [2,4]) for each (var b in [1,L]) {
  var r=psearch(kind,L,b,graphO(L),1,999,60000); print(kind+" L="+L+" B="+b+" T="+r.T+" plan="+JSON.stringify(r.plan)); }
print("--- transformed, L=2 with + weight NOT doubled (=1)");
for each (var kind in ["dyn","stat"]) for each (var b in [1,2]) {
  var r=psearch(kind,2,b,graphT(2,true),1,999,60000); var s2=preplay(kind,2,b,graphT(2,true),r.plan); print(kind+" L=2 B="+b+" T="+r.T+" S="+s2.cs.getAccelerationCoefficient()+" plan="+JSON.stringify(r.plan)); }
