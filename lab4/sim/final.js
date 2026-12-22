// Replays the found plans on the Eucalyptus engine and writes final.md (plans, timelines, T, S, E).
load(arguments[0]+"/dlib.js"); load(arguments[0]+"/dsearch.js");
var G={tasks:[[1,"/",5],[2,"/",5],[3,"+",1],[4,"+",1],[5,"+",1],[6,"+",1],[7,"*",2],[8,"+",1]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]};
var NA={1:"C/D",2:"K/L",3:"A+B",4:"M+N",5:"t3+t1",6:"t2+t4",7:"G*t6",8:"t5+t7"};
var SEQ=[[1,1,1],[2,1,8],[3,1,15],[4,1,18],[5,1,21],[6,1,23],[7,1,25],[8,1,28]];
var C=[
 ["df",1,1,SEQ],
 ["df",2,1,[[2,1,1],[3,2,1],[1,2,5],[4,1,8],[5,2,12],[6,1,11],[7,1,13],[8,1,16]]],
 ["df",2,2,[[1,1,1],[2,2,1],[3,1,8],[4,2,8],[5,1,11],[6,2,11],[7,1,13],[8,1,17]]],
 ["df",3,1,[[2,1,1],[3,2,1],[1,2,5],[4,3,1],[5,2,12],[6,1,8],[7,1,11],[8,1,15]]],
 ["df",3,3,[[1,1,1],[2,2,1],[3,1,8],[4,3,1],[5,1,11],[6,2,8],[7,2,11],[8,1,14]]],
 ["df",4,1,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[6,2,9],[5,1,8],[7,2,12],[8,1,15]]],
 ["df",4,4,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[5,1,8],[6,2,8],[7,1,11],[8,1,15]]],
 ["vliw",1,1,SEQ],
 ["vliw",2,1,[[1,1,1],[2,2,1],[3,1,9],[4,2,9],[6,2,13],[7,2,15],[5,1,15],[8,1,18]]],
 ["vliw",2,2,[[1,1,1],[2,2,1],[3,1,8],[4,2,8],[5,1,11],[6,2,11],[7,1,13],[8,1,17]]],
 ["vliw",3,1,[[1,1,1],[2,2,1],[4,3,1],[3,1,9],[6,2,9],[5,1,13],[7,2,13],[8,1,16]]],
 ["vliw",3,3,[[1,1,1],[2,2,1],[4,3,1],[3,1,8],[6,2,8],[5,1,11],[7,2,11],[8,1,14]]],
 ["vliw",4,1,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[5,1,9],[6,2,9],[7,1,13],[8,1,17]]],
 ["vliw",4,4,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[5,1,8],[6,2,8],[7,1,11],[8,1,15]]]];
var ps=new java.io.PrintStream(new java.io.FileOutputStream(arguments[0]+"/final.md"), true, "UTF-8");
function out(x){ ps.println(x); }
function startOf(s,id){ for (var p=0;p<s.n;p++){ var cells=s.pes[p].getCells(); for (var i=0;i<cells.size();i++){ var c=cells.get(i); var st=c.getStatus(); if (c.getTaskId()==id && st==0){ // first compute cell; step back over reads of this task
        var j=i; while (j>0){ var b=cells.get(j-1); if (b.getStatus()==2 || b.getStatus()==9) j--; else break; } return j+1; } } } return 0; }
function cellText(c){ var st=c.getStatus(), id=c.getTaskId();
  if (st==0) return "**"+id+"** `"+NA[id]+"`";
  if (st==2) return id<0 ? "читання вх. "+(-id) : "читання t"+id;
  if (st==5) return "запис t"+id;
  if (st==6) return "простій";
  return "–"; }
out("# ЛР4: результати моделювання на рушії Eucalyptus (класи DF і VLIW)\n");
out("T1 = 29 тактів (Eucalyptus: 4 читання вхідних даних + 17 тактів обчислень + 8 записів).\n");
out("| Система | P | Банків | T | S (Eucalyptus) | E (Eucalyptus) | S точне | E точне | Обчислень по ПЕ |\n|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:--|");
var rows=[], bodies=[];
for each (var c in C){
  var s=dreplay(c[0],c[1],c[2],G,c[3]); var T=s.cs.getExecutionTime();
  var norm=[]; for each (var p in c[3]) norm.push([p[0],p[1],startOf(s,p[0])]);
  var s2=dreplay(c[0],c[1],c[2],G,norm); var T2=s2?s2.cs.getExecutionTime():-1;
  if (T2!=T) print("WARN normalized plan differs "+c+" "+T+" "+T2);
  var busy=[]; for (var p=0;p<s.n;p++){ var k=0; var cells=s.pes[p].getCells(); for (var i=0;i<T;i++) if (cells.get(i).getStatus()==0) k++; busy.push(k); }
  var name=c[0]=="df"?"Dataflow":"VLIW";
  out("| "+name+" | "+c[1]+" | "+c[2]+" | "+T+" | "+s.cs.getAccelerationCoefficient()+" | "+s.cs.getEfficiency()+" | "+(29/T).toFixed(4)+" | "+(29/T/c[1]).toFixed(4)+" | "+busy.join(" / ")+" |");
  var b=[]; b.push("\n## "+name+", P = "+c[1]+", банків = "+c[2]+": T = "+T+", S = "+s.cs.getAccelerationCoefficient()+", E = "+s.cs.getEfficiency()+"\n");
  b.push("Порядок погруження (задачі ставити саме в цьому порядку):\n");
  var h="| Задача |", sep="|:--|", r1="| ПЕ |", r2="| Такт |"; for each (var p in norm){ h+=" "+p[0]+" |"; sep+=":-:|"; r1+=" "+p[1]+" |"; r2+=" "+p[2]+" |"; }
  b.push(h); b.push(sep); b.push(r1); b.push(r2);
  b.push("\nЧасова діаграма:\n");
  var hh="| Такт |", ss="|:-:|"; for (var p=1;p<=s.n;p++){ hh+=" ПЕ"+p+" |"; ss+=":-:|"; } b.push(hh); b.push(ss);
  for (var i=0;i<T;i++){ var l="| "+(i+1)+" |"; for (var p=0;p<s.n;p++) l+=" "+cellText(s.pes[p].getCells().get(i))+" |"; b.push(l); }
  b.push("\nОбчислень по ПЕ: "+busy.join(" / ")+" тактів із "+T+".");
  bodies.push(b.join("\n")); print(name+" P="+c[1]+" B="+c[2]+" T="+T+" norm="+JSON.stringify(norm));
}
for each (var x in bodies) out(x);
ps.close();
