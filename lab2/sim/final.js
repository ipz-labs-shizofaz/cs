load(arguments[0]+"/lib.js"); load(arguments[0]+"/search.js"); load(arguments[0]+"/render.js");
var ps = new java.io.PrintStream(new java.io.FileOutputStream(arguments[0]+"/final.md"), true, "UTF-8");
var TOPS={ "P2":[2,[[1,2]]], "P3-line":[3,[[1,2],[2,3]]], "P4-line":[4,[[1,2],[2,3],[3,4]]], "P4-ring":[4,[[1,2],[2,3],[3,4],[4,1]]], "P4-star":[4,[[1,2],[1,3],[1,4]]] };
var GA={tasks:[[1,"/",5],[2,"/",5],[3,"+",1],[4,"+",1],[5,"+",1],[6,"+",1],[7,"*",2],[8,"+",1]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]};
var NA={1:"C/D",2:"K/L",3:"A+B",4:"M+N",5:"t3+t1",6:"t2+t4",7:"G*t6",8:"t5+t7"};
var planA=[[1,1,1],[2,2,1],[3,1,6],[4,2,6],[5,1,7],[6,2,7],[7,1,8],[8,1,11]];
function out(s){ ps.println(s); }
for each (var k in ["P2","P3-line","P4-line","P4-ring","P4-star"]){ var sim=replay(GA, mkTop(TOPS[k][0],TOPS[k][1]), planA); var st=stats(sim); out("\n### "+k+" T="+st.T+" S="+st.S+" E="+st.E+" plan="+JSON.stringify(planA)+"\n"); out(mdTimeline(sim,NA)); }
ps.close();
