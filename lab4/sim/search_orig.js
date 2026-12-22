load(arguments[0]+"/dlib.js"); load(arguments[0]+"/dsearch.js");
// original graph, width 3: 1 C/D, 2 K/L, 3 A+B, 4 t2+M, 5 t3+t1, 6 t4+N, 7 G*t6, 8 t5+t7
var G={tasks:[[1,"/",5],[2,"/",5],[3,"+",1],[4,"+",1],[5,"+",1],[6,"+",1],[7,"*",2],[8,"+",1]], edges:[[1,5],[3,5],[2,4],[4,6],[6,7],[5,8],[7,8]]};
for each (var kind in ["df","vliw"]) for each (var P in [1,2,3]) for each (var b in (P==1?[1]:[1,P])) {
  var r=dsearch(kind,P,b,G,2,999,200000); var s=dreplay(kind,P,b,G,r.plan);
  print(kind+" P="+P+" B="+b+" T="+r.T+" S="+s.cs.getAccelerationCoefficient()+" E="+s.cs.getEfficiency()+(r.aborted?" ABORTED":"")+" plan="+JSON.stringify(r.plan));
}
