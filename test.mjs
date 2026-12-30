import assert from 'node:assert/strict';import {match,step,action,bot} from './dist/engine.mjs';
const s=match(10);s.a.x=-.8;s.b.x=.8;s.b.move=1;assert(!action(s,'a','spin'));assert(action(s,'a','basic',()=>0));step(s,.45,()=>.99);assert.equal(s.a.score,2);assert.equal(s.a.energy,11);assert.equal(s.b.energy,12);
step(s,.5);s.b.x=.8;s.b.move=0;s.a.energy=100;s.b.stun=0;assert(action(s,'a','spin',()=>.9));assert.equal(s.a.energy,30);step(s,.7,()=>.99);assert(s.a.score>=6);
const d=match(5);d.a.x=-.7;d.b.x=.7;assert(action(d,'b','basic',()=>0));step(d,.26);assert(action(d,'a','dodge'));step(d,.18);assert.equal(d.b.score,0);assert.equal(d.a.dodges,1);
const b=match(5);b.a.x=-.7;b.b.x=.7;action(b,'a','basic',()=>0);step(b,.45,()=>0);assert.equal(b.a.score,0);assert.equal(b.b.blocks,1);
const k=match(5);k.a.x=-.8;k.b.x=.8;k.a.energy=30;action(k,'a','power',()=>.99);step(k,.61,()=>.99);assert(k.b.fall>0);assert.equal(k.a.score,3);step(k,5);assert(k.done);console.log('All combat tests passed: costs, hit, dodge, auto block, knockdown, timer')
const v4=match(10);v4.a.x=-.5;v4.b.x=.5;assert(action(v4,'a','switch'));assert(v4.a.x>v4.b.x);assert(!action(v4,'a','switch'));v4.a.move=-1;step(v4,.2);assert(v4.a.x>v4.b.x);v4.a.move=0;v4.a.energy=25;assert(action(v4,'a','basicHold',()=>0));assert.equal(v4.a.energy,0);for(let i=0;i<90;i++)step(v4,1/60,()=>.99);assert.equal(v4.a.hits,2);assert.equal(v4.a.score,4);assert(v4.events.filter(e=>e.type==='wind').length===2);
for(let [kind,cost] of [['basicHold',25],['powerHold',50],['spinHold',90],['punchHold',20],['dodgeHold',15]]){let q=match();q.a.energy=cost-1;assert(!action(q,'a',kind));q.a.energy=cost;assert(action(q,'a',kind));assert.equal(q.a.energy,0)}
const q=match();q.a.energy=15;assert(action(q,'a','dodge'));step(q,.2);assert(action(q,'a','dodgeHold'));assert(q.a.dodge>.3);assert.equal(q.a.energy,0);
console.log('V4: combo strikes, per-strike events, energy gates, switch/collision, backstep passed');
import {arenaLayout,cameraFrame} from './dist/layout.mjs';
for(const [width,height] of [[320,568],[390,844],[430,932],[568,320],[844,390],[932,430],[768,1024],[1024,768],[1366,1024],[1920,1080]]){
 const portrait=height>=width;
 const l=arenaLayout({width,height,headerBottom:50,hudBottom:125,controlsTop:height-(portrait?155:110),inMatch:true});
 assert(l.top>=0 && l.bottom>=0 && height-l.top-l.bottom>=90);
 if(portrait)assert(height-l.bottom<=height-155);
 const cam=cameraFrame(width,height-l.top-l.bottom,-4.6,4.6,portrait);
 assert(Number.isFinite(cam.distance)&&cam.distance>0&&cam.center===0);
}
console.log('V5 responsive layout and framing: 10 viewport sizes passed');
import {VisualMatch} from './dist/prediction.mjs';
const online=match(60),vm=new VisualMatch();
vm.sync({role:'a',state:online,ack:0},120);
assert(vm.predict('a','basic',1));assert(vm.visual.a.act);
const visible=vm.frame(.1,0);assert(visible.a.act.t>0);assert.equal(online.a.score,0);
vm.sync({role:'a',state:online,ack:0},100);assert(vm.visual.a.act);
vm.sync({role:'a',state:online,ack:1},100);assert.equal(vm.visual.a.act,null);
assert(!vm.predict('b','toString'));
console.log('V6 local visual prediction, acknowledgement reconciliation and no speculative scoring passed');
import {ELEMENTS} from './dist/engine.mjs';
for(const key of Object.keys(ELEMENTS)){
 const a=match();a.a.element=key;a.a.x=-.75;a.b.x=.75;a.a.energy=99;assert(!action(a,'a','ultimate'));a.a.energy=100;assert(action(a,'a','ultimate',()=>.8));assert.equal(a.a.energy,0);assert.equal(a.a.act.strikes.length,5);assert.equal(a.a.act.ultimate,key);assert(a.events.some(e=>e.type==='ultimate'&&e.element===key));for(let i=0;i<225;i++)step(a,1/60,()=>.99);assert.equal(a.a.hits,5);assert.equal(a.a.energy,0);assert.equal(a.events.filter(e=>e.type==='hit'&&e.ultimate===key).length,5);
}
const guarded=match();guarded.a.x=-.7;guarded.b.x=.7;guarded.a.energy=100;guarded.a.element='fire';action(guarded,'a','ultimate',()=>.8);for(let i=0;i<42;i++)step(guarded,1/60,()=>.99);assert.equal(guarded.a.hits,1);assert(guarded.b.stun>0);assert(action(guarded,'b','guard'));for(let i=0;i<45;i++)step(guarded,1/60,()=>.99);assert.equal(guarded.b.blocks,1);assert.equal(guarded.a.hits,1);for(let i=0;i<125;i++)step(guarded,1/60,()=>.99);assert(guarded.a.hits>1);
const auto=match();auto.a.x=-.7;auto.b.x=.7;auto.a.energy=100;action(auto,'a','ultimate',()=>.8);for(let i=0;i<210;i++)step(auto,1/60,()=>0);assert.equal(auto.b.blocks,5);assert.equal(auto.a.score,0);
console.log('V10 elemental ultimate: 5 themes, 100 energy, 5 independently resolved hits, manual block after a hit, automatic block passed');
