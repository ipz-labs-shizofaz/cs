var P = "ua.kiev.kpi.comsys.eucalyptus.";
var DynPL = Java.type(P+"core.architecture.DynamicPL");
var StatPL = Java.type(P+"core.architecture.StaticPL");
var Tree = Java.type(P+"task.DefaultTaskTree");
var Op = Java.type(P+"task.DefaultTaskOperation");
var Task = Java.type(P+"task.DefaultTask");
function consts(cn){ var m={}; var c=java.lang.Class.forName(P+cn); for each (var f in c.getDeclaredFields()) { if (java.lang.reflect.Modifier.isStatic(f.getModifiers()) && f.getType()==java.lang.Integer.TYPE) { f.setAccessible(true); m[f.getInt(null)]=f.getName(); } } return m; }
var ERR = consts("core.exception.ImmerseException");
var CST = consts("core.time.CellTime");
var SHORT={CALCULATE:"C",FREE:".",READ:"r",RECEIVE:"Rv",SEND:"Sd",WRITE:"w",UNUSED:"u",CALCULATE_AND_READ:"C+r",CALCULATE_AND_WRITE:"C+w",UNUSED_AND_READ:"u+r",UNUSED_AND_WRITE:"u+w",FREE_AND_WRITE:".+w"};
function mkTree(tasks, conns){ var tr=new Tree(); for each (var t in tasks) tr.addTask(new Task(t[0], new Op(t[1], t[2]))); for each (var c in conns) tr.addConnection(c[0],c[1],1); return tr; }
function PSim(kind, layers, banks, G){ this.tr=mkTree(G.tasks,G.edges); this.cs = kind=="dyn" ? new DynPL(layers,banks) : new StatPL(layers,banks); this.cs.setTaskTree(this.tr); this.cs.provideInitialState(); this.pes=this.cs.getProcessorElements(); }
PSim.prototype.im=function(t,task,quiet,pe){ try { this.cs.immerse(this.pes[(pe||1)-1], t, this.tr.getTask(task)); if(!quiet) print("ok task "+task+" t "+t); return null; } catch(e){ var code = e.getErrorCode ? ERR[e.getErrorCode()] : (""+e); if(!quiet) print("ERR task "+task+" t "+t+": "+code); return code; } };
PSim.prototype.cell=function(pe,t){ var cells=this.pes[pe].getCells(); if (t>=cells.size()) return null; return cells.get(t); };
PSim.prototype.dump=function(maxT){ var cs=this.cs; print("exec="+cs.getExecutionTime()+" full="+cs.getFullTime()+" S="+cs.getAccelerationCoefficient()+" E="+cs.getEfficiency());
  var lim=maxT||cs.getFullTime()+1; var h="  t |"; for (var i=0;i<this.pes.length;i++) h+=(" L"+(i+1)+"        ").substring(0,11)+"|"; print(h);
  for (var t=0;t<=lim;t++){ var l=("   "+t).slice(-3)+" |"; for (var i=0;i<this.pes.length;i++){ var c=this.cell(i,t); var s=""; if(c){ var st=CST[c.getStatus()]; s=(SHORT[st]||st)+(c.getTaskId()>0?"["+c.getTaskId()+"]":""); try{ if (c.getBankId && c.getBankId()>0) s+="b"+c.getBankId(); }catch(e){} } l+=(" "+s+"          ").substring(0,11)+"|"; } print(l); } };
