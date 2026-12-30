import {action,COST} from './engine.mjs?v=13.2';
const copy=f=>({...f,act:f.act?{...f.act}:null});
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const time=()=>performance.now();
export class VisualMatch{
 constructor(){this.auth=null;this.visual=null;this.role=null;this.pending={};this.peerMove=null;this.received=0;this.rtt=0}
 sync(v,rtt=0){const first=!this.visual;this.role=v.role;this.auth=v.state;this.rtt=Math.min(300,rtt||0);this.received=time();if(first)this.visual={a:copy(v.state.a),b:copy(v.state.b)};
 for(const who of ['a','b']){const source=v.state[who],old=this.visual[who],p=this.pending[who];let pending=p&&time()-p.at<650&&(who!==this.role||p.id>(v.ack||0));let next=copy(source);
 if(!first){
  next.x=Math.abs(source.x-old.x)>1.5?source.x:old.x;
  if(source.act&&old.act&&source.act.name===old.act.name&&source.act.index===old.act.index)next.act.t=Math.max(source.act.t,Math.min(old.act.t,source.act.t+.20));
  else if(pending&&!source.act&&old.act)next.act={...old.act};
  else if(source.act)next.act.t=Math.min(source.act.total,source.act.t+this.rtt/2000);
  if(pending&&old.guard>0&&!source.guard){next.guard=old.guard;next.guardCD=old.guardCD}if(pending&&old.dodge>0&&!source.dodge)next.dodge=old.dodge;
 }
 if(!pending||source.act)this.pending[who]=null;this.visual[who]=next;
 }}
 predict(who,kind,id=0){if(!this.visual||!this.auth||!['a','b'].includes(who)||!Object.hasOwn(COST,kind))return false;const local={...this.auth,a:copy(this.visual.a),b:copy(this.visual.b),events:[]};if(!action(local,who,kind,()=>.49))return false;
 this.visual[who]=local[who];if(kind==='switch')this.visual[who==='a'?'b':'a']=local[who==='a'?'b':'a'];this.pending[who]={id,at:time()};return true
 }
 peer(data){const who=this.role==='a'?'b':'a';if(typeof data.move==='number')this.peerMove={value:clamp(data.move,-1,1),at:time()};if(typeof data.action==='string')this.predict(who,data.action,data.id)}
 frame(dt,localMove){if(!this.visual||!this.auth)return null;const age=Math.min(.24,Math.max(0,(time()-this.received)/1000+this.rtt/2000));for(const who of ['a','b']){let f=this.visual[who],s=this.auth[who],other=this.visual[who==='a'?'b':'a'];let move=who===this.role?localMove:this.peerMove&&time()-this.peerMove.at<700?this.peerMove.value:s.move;f.move=move;if(f.act){f.act.t+=dt;if(f.act.t>=f.act.total)f.act=null}for(const k of ['stun','dodge','dodgeCD','fall','flash','swapCD','guard','guardCD','guardFlash'])f[k]=Math.max(0,(f[k]||0)-dt);
 const free=!f.act&&!f.fall&&!f.stun&&!f.guard;let nx=f.x+(free?move*dt*(f.dodge?4:2.65):0);let predicted=s.x+(!s.act&&!s.fall&&!s.stun&&!s.guard?move*age*2.65:0);let correction=predicted-nx;nx+=correction*(1-Math.exp(-dt*(who===this.role?4:11)));f.x=clamp(f.x<other.x?Math.min(nx,other.x-.68):Math.max(nx,other.x+.68),-4.6,4.6)
 }return this.visual}
}
