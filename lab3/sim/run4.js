load(arguments[0]+"/plib.js"); load(arguments[0]+"/psearch.js");
var G={tasks:[[1,"/",5],[2,"/",5],[3,"+",1],[4,"+",1],[5,"+",1],[6,"+",1],[7,"*",2],[8,"+",1]], edges:[]};
var r=psearch("dyn",4,4,G,1,34,1500000); print("dyn L=4 B=4 nodeps T="+r.T+(r.aborted?" ABORTED":" COMPLETE")+" nodes="+r.nodes+" plan="+JSON.stringify(r.plan));
