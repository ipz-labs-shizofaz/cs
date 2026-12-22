// markdown timeline from a sim
function mdTimeline(sim, names){
  var pes=sim.top.getAllProcessors(); var T=sim.cs.getExecutionTime();
  var h="| Такт |", sep="|:---:|"; for each (var pe in pes){ h+=" ПЕ"+pe.getId()+" |"; sep+=":---:|"; }
  var out=[h,sep];
  for (var i=0;i<T;i++){ var l="| "+(i+1)+" |"; for each (var pe in pes){ var c=pe.getCells().get(i); var st=c.getStatus(); var s="";
      if ((st==0||st==7||st==8) && c.getTaskId()>0) s="**"+c.getTaskId()+"** `"+names[c.getTaskId()]+"`";
      else if (st==6||st==9||st==10) s="простій";
      var ts=c.getTransferStatus();
      if (ts==4) s+=(s?" ":"")+"S "+c.getTransferTaskId()+" (→ПЕ"+c.getToProcId()+")";
      if (ts==3) s+=(s?" ":"")+"R "+c.getTransferTaskId()+" (←ПЕ"+c.getFromProcId()+")";
      if (!s) s="–"; l+=" "+s+" |"; }
    out.push(l); }
  return out.join("\n");
}
function stats(sim){ var cs=sim.cs; return {T:cs.getExecutionTime(), S:cs.getAccelerationCoefficient(), E:cs.getEfficiency()}; }
