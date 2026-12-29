// Arena bounds and camera framing kept independent from the input/game simulation.
export function arenaLayout({width,height,headerBottom,hudBottom,controlsTop,inMatch}) {
 const portrait=height>=width;
 if(!inMatch)return{top:0,bottom:0,feedY:0,calloutY:height*.32};
 const feedY=Math.ceil(Math.max(headerBottom,hudBottom)+4);
 const top=Math.min(Math.ceil(feedY+20),height-90);
 const bottom=portrait?Math.max(0,Math.min(height-top-90,height-controlsTop+8)):0;
 return {top,bottom,feedY,calloutY:Math.round(top+Math.max(0,height-top-bottom)*.13)};
}
export function cameraFrame(width,height,xA,xB,portrait) {
 const aspect=Math.max(.1,width/Math.max(1,height));
 const center=(xA+xB)/2,span=Math.abs(xA-xB);
 const fov=portrait?42:34;
 // Both fighters fit, with a generous margin for kick extensions.
 const fit=Math.max(4.0,(span+(portrait?2.65:3.4))/aspect);
 const distance=Math.max(5.6,fit/(2*Math.tan(fov*Math.PI/360)));
 return {center,distance,fov};
}
