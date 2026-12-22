var P = "ua.kiev.kpi.comsys.eucalyptus.";
var DefaultTopology = Java.type(P+"core.topology.DefaultTopology");
var TPE = Java.type(P+"core.processor.TopologicalPE");
var MatrixCS = Java.type(P+"core.architecture.MatrixCS");
var Tree = Java.type(P+"task.DefaultTaskTree");
var Op = Java.type(P+"task.DefaultTaskOperation");
var Task = Java.type(P+"task.DefaultTask");
var IntArr = Java.type("int[]");
function consts(cn){ var m={}; var c=java.lang.Class.forName(P+cn); for each (var f in c.getDeclaredFields()) { if (java.lang.reflect.Modifier.isStatic(f.getModifiers()) && f.getType()==java.lang.Integer.TYPE) { f.setAccessible(true); m[f.getInt(null)]=f.getName(); } } return m; }
var ERR = consts("core.exception.ImmerseException");
var CST = consts("core.time.CellTime");
function ia(a,b){var x=new IntArr(2);x[0]=a;x[1]=b;return x;}
// topo: {n:4, edges:[[1,2],...]}
function mkTop(n, edges){ var top=new DefaultTopology(); for (var i=1;i<=n;i++) top.addProcessor(new TPE(i)); for each (var e in edges) top.addConnection(ia(e[0],e[1])); return top; }
// tasks: [[id,label,weight],...], conns [[from,to,w]]
function mkTree(tasks, conns){ var tr=new Tree(); for each (var t in tasks) tr.addTask(new Task(t[0], new Op(t[1], t[2]))); for each (var c in conns) tr.addConnection(c[0],c[1],c.length>2?c[2]:1); return tr; }
function Sim(top, tr){ this.top=top; this.tr=tr; this.cs=new MatrixCS(top); this.cs.setTaskTree(tr); this.cs.provideInitialState(); }
Sim.prototype.im=function(pe,t,task,quiet){ try { this.cs.immerse(this.top.getProcessorById(pe), t, this.tr.getTask(task)); if(!quiet) print("ok task "+task+" pe "+pe+" t "+t); return null; } catch(e){ var code = e.getErrorCode ? ERR[e.getErrorCode()] : (""+e); if(!quiet) print("ERR task "+task+" pe "+pe+" t "+t+": "+code); return code; } };
Sim.prototype.dump=function(maxT){ var pes=this.top.getAllProcessors(); var cs=this.cs; print("fullTime="+cs.getFullTime()+" exec="+cs.getExecutionTime()+" S="+cs.getAccelerationCoefficient()+" E="+cs.getEfficiency());
 var line="  t |"; for each (var pe in pes) line+=("   PE"+pe.getId()+"          ").substring(0,18)+"|"; print(line);
 var lim = maxT || cs.getFullTime();
 for (var t=0;t<=lim;t++){ var l=("   "+t).slice(-3)+" |"; for each (var pe in pes){ var cells=pe.getCells(); var s=""; if (t<cells.size()){ var c=cells.get(t); var st=CST[c.getStatus()]||c.getStatus(); s=(st=="FREE"?".":st.substring(0,4))+(c.getTaskId()>0?"["+c.getTaskId()+"]":""); if (c.getTransferStatus && c.getTransferStatus()!=0) { s+=" "+(CST[c.getTransferStatus()]||c.getTransferStatus()).substring(0,1)+c.getTransferTaskId()+"("+c.getFromProcId()+">"+c.getToProcId()+")"; } } l+=(s+"                  ").substring(0,18)+"|"; } print(l);} };
