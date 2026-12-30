// Original authored motion curves: chamber, strike, follow-through, retraction.
// Timeline is tied to the authoritative game impact, not the display frame rate.
export const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const clamp=x=>Math.max(0,Math.min(1,x));
export function motionProfile(m){
 if(!m)return {chamber:0,extension:0,returning:1,turn:0,lift:0,weight:0,drive:0,follow:0,twist:0};
 const u=clamp(m.t/Math.max(.001,m.wind)),r=clamp((m.t-m.wind)/Math.max(.10,m.total-m.wind)),rec=1-smooth(r);
 const heavy=m.motion==='hold'||/Axe|Push|Back Kick|O-soto|O-goshi/.test(m.name),quick=m.motion==='snap'||m.kind==='punch',ch=heavy?.55:quick?.28:.44;
 const chamber=smooth(u/ch)*rec,extension=smooth((u-ch)/(1-ch))*rec;
 const drive=smooth(u/.82)*rec,follow=Math.sin(Math.PI*r)*.12;
 const turn=m.kind==='spin'?smooth((u-.07)/.86):0;
 const jump=m.motion==='jump'||/Jump|540|Flying|Air Raid/.test(m.name);
 const lift=jump?(u<.24?smooth(u/.24)*.10:u<=1?.10+.28*Math.sin(Math.PI*(u-.24)/.98):(.10+.28*Math.sin(Math.PI*.76/.98))*rec):0;
 const twist=extension*(heavy?.82:1);
 return {chamber,extension,returning:rec,turn,lift,weight:chamber*(1-extension*.38),drive,follow,twist};
}
