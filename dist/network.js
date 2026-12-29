export class ArenaNetwork{
 constructor(onUpdate,onError){this.onUpdate=onUpdate;this.onError=onError;this.room=null;this.role=null;this.token=null;this.active=false;this.pending=[];this.move=0;this.busy=false}
 async req(path,data){const base=location.hostname.endsWith('vercel.app')?'https://taekwondo-spirit-arena.enjoyablefoxglove4096.chatgpt.site':'';let r=await fetch(base+'/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});if(!r.ok)throw Error('HTTP '+r.status);return r.json()}
 async join(profile){const v=await this.req('join',profile);this.room=v.room;this.role=v.role;this.token=v.token;this.active=true;this.onUpdate(v);this.poll()}
 async watch(){const v=await this.req('watch',{});if(!v.room)throw Error('ยังไม่มีการแข่งขันสด');this.room=v.room;this.role='watch';this.active=true;this.onUpdate(v);this.poll()}
 async poll(){if(!this.active||this.busy)return;this.busy=true;let batch=this.pending.splice(0);try{let v=await this.req('tick',{room:this.room,token:this.token,role:this.role,move:this.move,actions:batch});if(this.active)this.onUpdate(v)}catch(e){this.onError(e)}finally{this.busy=false;if(this.active)setTimeout(()=>this.poll(),140)}}
 submit(kind){if(this.role!=='watch')this.pending.push(kind)}
 close(){this.active=false;this.pending=[];this.room=null;this.role=null;this.token=null}
}
