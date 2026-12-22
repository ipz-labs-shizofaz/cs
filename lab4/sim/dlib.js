var P = "ua.kiev.kpi.comsys.eucalyptus.";
var DF = Java.type(P+"core.architecture.DF");
var VLIW = Java.type(P+"core.architecture.VLIW");
var Tree = Java.type(P+"task.DefaultTaskTree");
var Op = Java.type(P+"task.DefaultTaskOperation");
var Task = Java.type(P+"task.DefaultTask");
function consts(cn){ var m={}; var c=java.lang.Class.forName(P+cn); for each (var f in c.getDeclaredFields()) { if (java.lang.reflect.Modifier.isStatic(f.getModifiers()) && f.getType()==java.lang.Integer.TYPE) { f.setAccessible(true); m[f.getInt(null)]=f.getName(); } } return m; }
var ERR = consts("core.exception.ImmerseException");
var CST = consts("core.time.CellTime");
var SHORT={CALCULATE:"C",FREE:".",READ:"r",WRITE:"w",UNUSED:"u",SEND:"S",RECEIVE:"R"};
function mkTree(tasks, conns){ var tr=new Tree(); for each (var t in tasks) tr.addTask(new Task(t[0], new Op(t[1], t[2]))); for each (var c in conns) tr.addConnection(c[0],c[1],1); return tr; }
function DSim(kind, nPE, banks, G){ this.tr=mkTree(G.tasks,G.edges); this.cs = kind=="df" ? new DF(nPE,banks) : new VLIW(nPE,banks); this.cs.setTaskTree(this.tr); this.cs.provideInitialState(); this.pes=this.cs.getProcessorElements(); this.n=nPE; }
DSim.prototype.im=function(pe,t,task,quiet){ try { this.cs.immerse(this.pes[pe-1], t, this.tr.getTask(task)); if(!quiet) print("ok task "+task+" pe "+pe+" t "+t); return null; } catch(e){ var code = e.getErrorCode ? ERR[e.getErrorCode()] : (""+e); if(!quiet) print("ERR task "+task+" pe "+pe+" t "+t+": "+code); return code; } };
DSim.prototype.cell=function(pe,t){ var cells=this.pes[pe].getCells(); if (t>=cells.size()) return null; return cells.get(t); };
DSim.prototype.dump=function(maxT){ var cs=this.cs; print("exec="+cs.getExecutionTime()+" full="+cs.getFullTime()+" S="+cs.getAccelerationCoefficient()+" E="+cs.getEfficiency());
  var lim=maxT||cs.getExecutionTime(); var h="  t |"; for (var i=0;i<this.n;i++) h+=(" P"+(i+1)+"        ").substring(0,11)+"|";
  var banks=cs.getSharedMemory().getBanks(); for (var b=0;b<banks.length;b++) h+=(" B"+(b+1)+"        ").substring(0,11)+"|"; print(h);
  for (var t=0;t<lim;t++){ var l=("   "+(t+1)).slice(-3)+" |"; for (var i=0;i<this.n;i++){ var c=this.cell(i,t); var s=""; if(c){ var st=CST[c.getStatus()]; s=(SHORT[st]||st)+(c.getTaskId()!=0?"["+c.getTaskId()+"]":""); } l+=(" "+s+"          ").substring(0,11)+"|"; }
    for (var b=0;b<banks.length;b++){ var cells=banks[b].getCells(); var s=""; if (t<cells.size()){ var c=cells.get(t); var st=CST[c.getStatus()]; s=(SHORT[st]||st); try{ s+=" "+c.getProcessorId()+":"+c.getTaskId(); }catch(e){} } l+=(" "+s+"          ").substring(0,11)+"|"; }
    print(l); } };
