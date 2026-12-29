// Authoritative server, low-latency HTTP input with acknowledgements, plus optional
// peer-to-peer visual prediction. The peer never decides points or match outcomes.
const BASE='https://taekwondo-spirit-arena.enjoyablefoxglove4096.chatgpt.site';
const now=()=>performance.now();
export class ArenaNetwork{
 constructor(onUpdate,onError,onPeerInput=()=>{}){Object.assign(this,{onUpdate,onError,onPeerInput,room:null,role:null,token:null,active:false,pending:[],_move:0,busy:false,seq:0,rtt:0,waiting:true,failures:0,peerOpen:false,signal:null,remoteSignal:null,peer:null,channel:null,timer:null})}
 get move(){return this._move}
 set move(v){v=Math.max(-1,Math.min(1,Number(v)||0));if(v===this._move)return;this._move=v;this.sendPeer({move:v});if(this.active&&this.role!=='watch')this.schedule(0)}
 async req(path,data){const base=location.hostname.endsWith('chatgpt.site')?'':BASE;const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),6500);let t=now();try{let r=await fetch(base+'/api/'+path,{method:'POST',headers:{'Content-Type':'text/plain;charset=UTF-8'},body:JSON.stringify(data),signal:controller.signal,cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const v=await r.json();let elapsed=now()-t;this.rtt=this.rtt?this.rtt*.75+elapsed*.25:elapsed;return v}finally{clearTimeout(timeout)}}
 async join(profile){const v=await this.req('join',profile);this.room=v.room;this.role=v.role;this.token=v.token;this.active=true;this.waiting=v.waiting;this.onUpdate(v);this.beginPeer().catch(()=>{});this.schedule(0)}
 async watch(){const v=await this.req('watch',{});if(!v.room)throw Error('ยังไม่มีการแข่งขันสด');this.room=v.room;this.role='watch';this.active=true;this.waiting=false;this.onUpdate(v);this.schedule(0)}
 schedule(ms){if(!this.active||this.busy)return;clearTimeout(this.timer);this.timer=setTimeout(()=>this.poll(),ms)}
 async poll(){if(!this.active||this.busy)return;this.busy=true;const batch=this.pending.slice(0,10);const start=now();try{let v=await this.req('tick',{room:this.room,token:this.token,role:this.role,move:this._move,actions:batch,signal:this.signal});if(!this.active)return;
 // Legacy servers ignore sequence objects; all V6 servers acknowledge the highest processed sequence.
 if(Number.isFinite(v.ack))this.pending=this.pending.filter(x=>x.id>v.ack);
 else this.pending=this.pending.filter(x=>!batch.some(b=>b.id===x.id));
 this.waiting=v.waiting;this.failures=0;this.onUpdate(v);this.acceptSignal(v.peerSignal).catch(()=>{});
 }catch(e){if(this.active&&++this.failures>=3)this.onError(e)}finally{this.busy=false;if(this.active)this.schedule(this.failures?Math.min(500,50*this.failures):this.pending.length?0:this.waiting?160:this.role==='watch'?100:Math.max(12,50-(now()-start))) }}
 submit(kind){if(!this.active||this.role==='watch'||this.waiting||this.pending.length>=16)return false;const a={id:++this.seq,kind};this.pending.push(a);this.sendPeer({action:kind,id:a.id});this.schedule(0);return true}
 async beginPeer(){if(this.role==='watch'||!globalThis.RTCPeerConnection)return;const p=new RTCPeerConnection({iceServers:[{urls:'stun:stun.l.google.com:19302'}]});this.peer=p;p.ondatachannel=e=>this.wireChannel(e.channel);p.onconnectionstatechange=()=>{if(['failed','closed','disconnected'].includes(p.connectionState))this.peerOpen=false};if(this.role==='a'){this.wireChannel(p.createDataChannel('arena-input',{ordered:false,maxRetransmits:0}));await p.setLocalDescription(await p.createOffer());await this.gather();}}
 async gather(){const p=this.peer;if(!p)return;if(p.iceGatheringState!=='complete')await new Promise(resolve=>{let done=()=>{clearTimeout(timer);p.removeEventListener('icegatheringstatechange',check);resolve()},check=()=>{if(p.iceGatheringState==='complete')done()},timer=setTimeout(done,1400);p.addEventListener('icegatheringstatechange',check)});if(!this.active||!p.localDescription)return;this.signal={type:p.localDescription.type,sdp:p.localDescription.sdp};this.schedule(0)}
 async acceptSignal(signal){if(!signal||!this.active||!this.peer||this.remoteSignal===signal.sdp)return;this.remoteSignal=signal.sdp;const p=this.peer;await p.setRemoteDescription(signal);if(this.role==='b'&&signal.type==='offer'){await p.setLocalDescription(await p.createAnswer());await this.gather()}}
 wireChannel(dc){this.channel=dc;dc.onopen=()=>{this.peerOpen=true;this.sendPeer({move:this._move})};dc.onclose=()=>{this.peerOpen=false};dc.onerror=()=>{this.peerOpen=false};dc.onmessage=e=>{try{let data=JSON.parse(e.data);if(typeof data.move==='number'||typeof data.action==='string')this.onPeerInput(data)}catch{}}}
 sendPeer(data){try{if(this.channel?.readyState==='open')this.channel.send(JSON.stringify(data))}catch{}}
 close(){this.active=false;clearTimeout(this.timer);this.pending=[];this.peerOpen=false;this.channel?.close();this.peer?.close();this.room=null;this.role=null;this.token=null}
}
