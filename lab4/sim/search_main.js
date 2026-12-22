load(arguments[0]+"/dlib.js"); load(arguments[0]+"/dsearch.js");
var G={tasks:[[1,"/",5],[2,"/",5],[3,"+",1],[4,"+",1],[5,"+",1],[6,"+",1],[7,"*",2],[8,"+",1]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]};
var K=+arguments[1]; var kinds=(arguments[2]||"df,vliw").split(",");
for each (var kind in kinds) for each (var P in [1,2,3,4]) for each (var b in (P==1?[1]:[1,P])) {
  var t0=Date.now(); var r=dsearch(kind,P,b,G,K,999,300000);
  var s=dreplay(kind,P,b,G,r.plan);
  print(kind+" P="+P+" B="+b+" T="+r.T+" S="+s.cs.getAccelerationCoefficient()+" E="+s.cs.getEfficiency()+" nodes="+r.nodes+(r.aborted?" ABORTED":"")+" ms="+(Date.now()-t0)+" plan="+JSON.stringify(r.plan));
}
