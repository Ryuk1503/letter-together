/* The mailbox is AI-drawn; the flying envelope preserves the sender's chosen design. */
window.LetterSendFlight=(()=>{
  let active=null;
  function cancel(){
    const state=active;if(!state)return;active=null;
    state.animations.forEach(animation=>animation.cancel());state.layer.remove();
  }
  async function play(source){
    cancel();
    const app=document.querySelector('.app'),root=app.getBoundingClientRect(),rect=source.getBoundingClientRect();
    const layer=document.createElement('div');layer.className='send-flight-stage';layer.inert=true;layer.setAttribute('aria-hidden','true');
    const state={layer,animations:[]};active=state;
    const animate=(node,frames,duration,easing='ease-in-out')=>{
      if(active!==state)throw new DOMException('Flight cancelled','AbortError');
      const animation=node.animate(frames,{duration,easing,fill:'both'});state.animations.push(animation);animation.finished.catch(()=>{});return animation.finished;
    };
    try{
      const image=new Image();image.src='assets/mailbox-handdrawn.png';image.alt='';
      try{await image.decode();}catch{return;}
      if(active!==state)return;
      const w=root.width,h=root.height,boxWidth=Math.max(130,Math.min(290,w*.78,h*.48)),boxHeight=boxWidth*image.naturalHeight/image.naturalWidth;
      const boxX=Math.max(16,Math.min(w-boxWidth-16,w*.64-boxWidth/2)),boxY=h-boxHeight-Math.max(28,h*.09);
      const slotX=boxX+boxWidth*.409,slotY=boxY+boxHeight*.374;
      const mailbox=document.createElement('div');mailbox.className='send-flight-mailbox';Object.assign(mailbox.style,{left:boxX+'px',top:boxY+'px',width:boxWidth+'px',height:boxHeight+'px'});mailbox.append(image);
      const letterWindow=document.createElement('div');letterWindow.className='send-flight-letter-window';
      const envelope=source.cloneNode(true);envelope.removeAttribute('id');envelope.querySelectorAll('[id]').forEach(node=>node.removeAttribute('id'));
      envelope.classList.remove('send-face','send-front');envelope.classList.add('send-flight-envelope');Object.assign(envelope.style,{width:rect.width+'px',height:rect.height+'px'});
      letterWindow.append(envelope);layer.append(mailbox,letterWindow);app.append(layer);
      const transform=(x,y,scale,angle=0,flutter=1)=>`translate(${x-rect.width/2}px,${y-rect.height/2}px) rotate(${angle}deg) scale(${scale}) scaleY(${flutter})`;
      if(matchMedia('(prefers-reduced-motion: reduce)').matches){
        envelope.style.transform=transform(slotX,slotY-32,Math.min(76,boxWidth*.24)/rect.width);
        await animate(layer,[{opacity:1},{opacity:1}],950);return;
      }
      const scale=Math.min(82,w*.22)/rect.width,entryScale=boxWidth*.24/rect.width,entryHalfHeight=rect.height*entryScale/2;
      const start={x:w*.18,y:Math.min(h*.18,slotY-entryHalfHeight-140)};
      const end={x:slotX,y:slotY-entryHalfHeight-7},span=end.y-start.y;
      const edges=[{x:.78,y:.16},{x:.18,y:.32},{x:.82,y:.49},{x:.23,y:.65},{x:.74,y:.81}];
      const flight=[];let previous=start;
      const driftScale=entryScale*1.12;
      // A leaf-like flutter: the paper sweeps across, dips, and nearly hangs at each
      // reversal. Time follows each sway, not distance, so turns are naturally slower.
      edges.forEach((edge,leg)=>{
        const next={x:edge.x*w,y:start.y+span*edge.y},direction=Math.sign(next.x-previous.x);
        for(let i=leg?1:0;i<=40;i++){
          const t=i/40,sway=(1-Math.cos(Math.PI*t))/2,settle=t*t*(3-2*t),wave=Math.sin(Math.PI*t),offset=(leg+t)/edges.length;
          const x=previous.x+(next.x-previous.x)*sway;
          const y=previous.y+(next.y-previous.y)*settle+(next.y-previous.y)*.55*wave*wave;
          const angle=direction*(18*wave+6*Math.sin(2*Math.PI*t));
          flight.push({offset,transform:transform(x,y,scale+(driftScale-scale)*offset,angle,1-.08*wave*wave)});
        }
        previous=next;
      });
      await Promise.all([
        animate(envelope,[{transform:transform(rect.left-root.left+rect.width/2,rect.top-root.top+rect.height/2,1)},{transform:flight[0].transform}],650,'cubic-bezier(.25,.65,.3,1)'),
        animate(mailbox,[{opacity:0,transform:'translateY(16px)'},{opacity:1,transform:'translateY(0)'}],650)
      ]);
      await animate(envelope,flight,3800,'linear');
      // Finish with one quick dive through the slot, without stopping above it.
      letterWindow.style.clipPath=`polygon(0 0,100% 0,100% ${slotY}px,0 ${slotY}px)`;
      const dive=[];
      const controlA={x:previous.x,y:previous.y+span*.06},controlB={x:end.x,y:end.y-span*.10};
      for(let i=0;i<=32;i++){
        const progress=i/32,t=progress*progress,u=1-t;
        const x=u*u*u*previous.x+3*u*u*t*controlA.x+3*u*t*t*controlB.x+t*t*t*end.x;
        const y=u*u*u*previous.y+3*u*u*t*controlA.y+3*u*t*t*controlB.y+t*t*t*end.y;
        dive.push({offset:progress*.7,transform:transform(x,y,driftScale+(entryScale-driftScale)*progress,-10*Math.sin(Math.PI*progress))});
      }
      dive.push({offset:1,transform:transform(slotX,slotY+entryHalfHeight+8,entryScale)});
      await animate(envelope,dive,650,'linear');
      await Promise.all([
        animate(mailbox,[{transform:'rotate(0deg)'},{transform:'rotate(-1deg)'},{transform:'rotate(1deg)'},{transform:'rotate(0deg)'}],300),
        animate(layer,[{opacity:1},{opacity:1}],750)
      ]);
    }finally{
      if(active===state)cancel();else state.layer.remove();
    }
  }
  return {play,cancel};
})();
