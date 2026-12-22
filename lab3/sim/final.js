// Replays the best plans found by psearch on the Eucalyptus engine and writes final.md
load(arguments[0]+"/plib.js"); load(arguments[0]+"/psearch.js");
var ps = new java.io.PrintStream(new java.io.FileOutputStream(arguments[0]+"/final.md"), true, "UTF-8");
function out(s){ ps.println(s); }
function W(L){ var k = 4/L; return {"+":1*k, "*":2*k, "/":5*k}; }
function graph(L){ var w=W(L); return {tasks:[[1,"/",w["/"]],[2,"/",w["/"]],[3,"+",w["+"]],[4,"+",w["+"]],[5,"+",w["+"]],[6,"+",w["+"]],[7,"*",w["*"]],[8,"+",w["+"]]], edges:[[1,5],[3,5],[2,6],[4,6],[6,7],[5,8],[7,8]]}; }
var NA={1:"C/D",2:"K/L",3:"A+B",4:"M+N",5:"t3+t1",6:"t2+t4",7:"G*t6",8:"t5+t7"};
var KIND={dyn:"динамічний", stat:"статичний"};
var PLANS = {
 "dyn-2-1":[[4,1],[2,4],[1,14],[3,24],[6,34],[5,38],[7,40],[8,50]],
 "dyn-2-2":[[4,1],[2,4],[1,14],[3,24],[6,34],[5,38],[7,40],[8,50]],
 "dyn-4-1":[[4,1],[2,3],[1,8],[3,13],[6,28],[5,31],[7,34],[8,44]],
 "dyn-4-4":[[4,1],[2,3],[1,8],[3,13],[6,28],[5,31],[7,34],[8,44]],
 "stat-2-1":[[1,1],[2,12],[4,32],[3,34],[6,38],[5,40],[7,44],[8,54]],
 "stat-2-2":[[1,1],[2,12],[4,32],[3,34],[6,38],[5,40],[7,44],[8,54]],
 "stat-4-1":[[1,1],[2,7],[4,27],[3,29],[6,33],[5,35],[7,39],[8,49]],
 "stat-4-4":[[3,1],[4,3],[2,7],[1,12],[6,32],[5,34],[7,38],[8,48]]
};
function timeline(s){
  var L=s.pes.length, T=s.cs.getExecutionTime();
  // last-layer intervals to attribute writes; first L1 cell of each task to attribute reads
  var lastEnd={}, l1start={};
  for (var i=0;i<=T;i++){ var c=s.cell(L-1,i); if (c && (c.getStatus()==0||c.getStatus()==7||c.getStatus()==8) && c.getTaskId()>0) lastEnd[c.getTaskId()]=i;
    var c1=s.cell(0,i); if (c1 && (c1.getStatus()==0||c1.getStatus()==7||c1.getStatus()==8) && c1.getTaskId()>0 && l1start[c1.getTaskId()]===undefined) l1start[c1.getTaskId()]=i; }
  var readAt={}, writeAt={}; for (var id in l1start) readAt[l1start[id]-1]=id; for (var id in lastEnd) writeAt[lastEnd[id]+1]=id;
  var h="| Такт |", sep="|:-:|"; for (var k=1;k<=L;k++){ h+=" Шар "+k+" |"; sep+=":-:|"; } h+=" Пам'ять |"; sep+=":--|";
  var rows=[h,sep], busy=[]; for (var k=0;k<L;k++) busy.push(0);
  for (var i=0;i<T;i++){ var l="| "+(i+1)+" |";
    for (var k=0;k<L;k++){ var c=s.cell(k,i), st=c.getStatus(), x="";
      if ((st==0||st==7||st==8) && c.getTaskId()>0){ x="**"+c.getTaskId()+"** `"+NA[c.getTaskId()]+"`"; busy[k]++; }
      else if (st==6||st==9||st==10) x="простій"; else x="–";
      l+=" "+x+" |"; }
    var m=[]; if (readAt[i]!==undefined) m.push("читання оп. "+readAt[i]); if (writeAt[i]!==undefined) m.push("запис "+writeAt[i]);
    l+=" "+(m.join(", ")||"")+" |"; rows.push(l); }
  // compressed: merge consecutive ticks with identical layer contents and no memory traffic
  var crow=[rows[0],rows[1]], prevKey=null, start=0, lastMem="";
  var data=rows.slice(2);
  for (var i=0;i<data.length;i++){
    var b=data[i].substring(data[i].indexOf("|",1)), parts=b.split("|");
    var mem=parts[parts.length-2].trim(), key=parts.slice(0,-2).join("|");
    if (prevKey!==null && key===prevKey && mem==="" && lastMem===""){ crow[crow.length-1]="| "+(start+1)+"–"+(i+1)+" "+b; continue; }
    crow.push(data[i]); prevKey=key; start=i; lastMem=mem;
  }
  return {md:rows.join("\n"), cmd:crow.join("\n"), busy:busy, T:T};
}
var summary=[];
for each (var key in ["dyn-2-1","dyn-2-2","dyn-4-1","dyn-4-4","stat-2-1","stat-2-2","stat-4-1","stat-4-4"]){
  var a=key.split("-"), kind=a[0], L=+a[1], B=+a[2], plan=PLANS[key].slice();
  if (plan[0][1]==1) plan[0]=[plan[0][0],2]; // first op: GUI click t=1 is auto-shifted to t=2 (read at tick 1)
  var s=preplay(kind,L,B,graph(L),plan); var tl=timeline(s);
  var T=tl.T, S=s.cs.getAccelerationCoefficient(), E=s.cs.getEfficiency();
  summary.push([KIND[kind],L,B,T,S,E,tl.busy.map(function(b){return (b/T).toFixed(2);}).join(" / ")]);
  out("\n## "+KIND[kind]+" конвеєр, шарів = "+L+", банків = "+B+": T = "+T+", S = "+S+", E = "+E+"\n");
  var h1="| Операція |", h2="|:--|", r1="| Такт входу в шар 1 |"; for each (var p in plan){ h1+=" "+p[0]+" |"; h2+=":-:|"; r1+=" "+p[1]+" |"; }
  out(h1); out(h2); out(r1); out("");
  out("Стиснута діаграма (однакові такти без звернень до пам'яті об'єднано):\n"); out(tl.cmd); out("\nПовна діаграма:\n"); out(tl.md);
  out("\nЗавантаження шарів (такти обчислень / T): "+tl.busy.map(function(b,k){return "шар "+(k+1)+": "+b+"/"+T;}).join(", "));
}
out("\n## Зведення\n\n| Конвеєр | Шарів | Банків | T | S | E | Завантаження шарів |\n|:--|:-:|:-:|:-:|:-:|:-:|:--|");
for each (var r in summary) out("| "+r.join(" | ")+" |");
ps.close(); print("done");
