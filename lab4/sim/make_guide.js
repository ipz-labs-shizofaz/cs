// Generates guide_plans.md: click plans + expected timelines for eucalyptus_guide.md (see make_guide.py).
load(arguments[0]+"/dlib.js"); load(arguments[0]+"/dsearch.js");
var G={tasks:[[1,"/",5],[2,"/",5],[3,"+",1],[4,"+",1],[5,"+",1],[6,"+",1],[7,"*",2],[8,"+",1]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]};
var NA={1:"C/D",2:"K/L",3:"A+B",4:"M+N",5:"t3+t1",6:"t2+t4",7:"G*t6",8:"t5+t7"};
var SEQ=[[1,1,1],[2,1,8],[3,1,15],[4,1,18],[5,1,21],[6,1,23],[7,1,25],[8,1,28]];
// [system, P, banks, click plan [task, PE, tick], star]
var C=[
 ["df",2,2,[[1,1,1],[2,2,1],[3,1,8],[4,2,8],[5,1,11],[6,2,11],[7,1,13],[8,1,17]],0],
 ["df",2,1,[[2,1,1],[3,2,1],[1,2,5],[4,1,8],[5,2,12],[6,1,11],[7,1,13],[8,1,16]],0],
 ["df",3,3,[[1,1,1],[2,2,1],[3,1,8],[4,3,1],[5,1,11],[6,2,8],[7,2,11],[8,1,14]],1],
 ["df",3,1,[[2,1,1],[3,2,1],[1,2,5],[4,3,1],[5,2,12],[6,1,8],[7,1,11],[8,1,15]],1],
 ["df",4,4,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[5,1,8],[6,2,8],[7,1,11],[8,1,15]],0],
 ["df",4,1,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[6,2,9],[5,1,8],[7,2,12],[8,1,15]],0],
 ["vliw",2,2,[[1,1,1],[2,2,1],[3,1,8],[4,2,8],[5,1,11],[6,2,11],[7,1,13],[8,1,17]],0],
 ["vliw",2,1,[[1,1,1],[2,2,1],[3,1,9],[4,2,9],[6,2,13],[7,2,15],[5,1,15],[8,1,18]],1],
 ["vliw",3,3,[[1,1,1],[2,2,1],[4,3,1],[3,1,8],[6,2,8],[5,1,11],[7,2,11],[8,1,14]],1],
 ["vliw",3,1,[[1,1,1],[2,2,1],[4,3,1],[3,1,9],[6,2,9],[5,1,13],[7,2,13],[8,1,16]],0],
 ["vliw",4,4,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[5,1,8],[6,2,8],[7,1,11],[8,1,15]],0],
 ["vliw",4,1,[[1,1,1],[2,2,1],[3,3,1],[4,4,1],[5,1,9],[6,2,9],[7,1,13],[8,1,17]],0]];
var ps=new java.io.PrintStream(new java.io.FileOutputStream(arguments[0]+"/guide_plans.md"), true, "UTF-8");
function out(x){ ps.println(x); }
function cellText(c){ var st=c.getStatus(), id=c.getTaskId();
  if (st==0) return "**"+id+"** `"+NA[id]+"`";
  if (st==2) return id<0 ? "чит. вх. "+(-id) : "чит. t"+id;
  if (st==5) return "запис t"+id;
  if (st==6) return "простій";
  return "-"; }
function startOf(s,id){ for (var p=0;p<s.n;p++){ var cells=s.pes[p].getCells(); for (var i=0;i<cells.size();i++){ var c=cells.get(i);
  if (c.getTaskId()==id && c.getStatus()==0){ var j=i; while (j>0 && cells.get(j-1).getStatus()==2) j--; return j+1; } } } return 0; }
var summary=[], sections=[], num=0;
for each (var c in C){
  num++;
  var s=dreplay(c[0],c[1],c[2],G,c[3]); var T=s.cs.getExecutionTime();
  var name=c[0]=="df"?"Dataflow":"VLIW", star=c[4]?" ★":"";
  var S=s.cs.getAccelerationCoefficient(), E=s.cs.getEfficiency();
  summary.push("| "+name+" | "+c[1]+" | "+c[2]+" | "+T+" | "+S+" | "+E+" | 6."+num+(c[4]?" ★":"")+" |");
  var b=[];
  b.push("### 6."+num+". "+name+", P = "+c[1]+", банків = "+c[2]+": T = "+T+", S = "+S+", E = "+E+star+"\n");
  b.push("Налаштування: Тип системы = "+(c[0]=="df"?"Dataflow":"VLIW(ССКС)")+", Кол-во процессоров = "+c[1]+", Кол-во банков памяти = "+c[2]+".\n");
  if (c[0]=="vliw"){
    var words={}, keys=[]; for each (var p in c[3]){ if(!words[p[2]]){ words[p[2]]=[]; keys.push(p[2]); } words[p[2]].push(p); }
    var wl=[]; for (var k=0;k<keys.length;k++){ var ws=words[keys[k]].map(function(p){ return "ПЕ"+p[1]+": "+p[0]+" `"+NA[p[0]]+"`"; }).join(", "); wl.push("| "+(k+1)+" | "+keys[k]+" | "+ws+" |"); }
    b.push("**Командні слова** (усі задачі слова клікати в такт початку слова):\n");
    b.push("| Слово | Такт кліку | Задачі |\n|:-:|:-:|:--|"); b.push(wl.join("\n")); b.push("");
  }
  b.push("**Порядок погруження** (ставити зліва направо):\n");
  var h="| Задача |", sep="|:--|", r1="| ПЕ |", r2="| Такт кліку |", r3="| Фактичний початок |";
  for each (var p in c[3]){ h+=" "+p[0]+" `"+NA[p[0]]+"` |"; sep+=":-:|"; r1+=" "+p[1]+" |"; r2+=" "+p[2]+" |"; r3+=" "+startOf(s,p[0])+" |"; }
  b.push([h,sep,r1,r2,r3].join("\n"));
  b.push("\n**Очікувана діаграма:**\n");
  var banks=s.cs.getSharedMemory().getBanks();
  var hh="| Такт |", ss="|:-:|"; for (var p=1;p<=s.n;p++){ hh+=" ПЕ"+p+" |"; ss+=":-:|"; } hh+=" Банки |"; ss+=":--|";
  b.push(hh); b.push(ss);
  var prev=null, from=0, lines=[];
  function flush(to){ if (prev==null) return; lines.push("| "+(from==to?from:from+"-"+to)+" | "+prev.cells+" | "+prev.mem+" |"); }
  for (var i=0;i<T;i++){
    var cells=[]; for (var p=0;p<s.n;p++) cells.push(cellText(s.pes[p].getCells().get(i)));
    var mem=[]; for (var k=0;k<banks.length;k++){ var bc=banks[k].getCells(); if (i<bc.size()){ var m=bc.get(i), st=m.getStatus(); if (st==2||st==5) mem.push("Б"+(k+1)+": "+(st==2?"чит.":"запис")+" ПЕ"+m.getProcessorElementId()); } }
    var row={cells:cells.join(" | "), mem:mem.join(", ")};
    var mergeable = prev && row.mem=="" && prev.mem=="" && row.cells==prev.cells;
    if (!mergeable){ flush(i); prev=row; from=i+1; }
  }
  flush(T);
  b.push(lines.join("\n"));
  sections.push(b.join("\n"));
}
out("| Система | P | Банків | T | S | E | Розділ |\n|:--|:-:|:-:|:-:|:-:|:-:|:--|");
out(summary.join("\n")); out("");
out(sections.join("\n\n"));
ps.close(); print("ok");
