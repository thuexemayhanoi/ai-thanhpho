/* Bone inspector. This is a diagnostic view, separate from the artwork. */
(function(root){
function draw(c,id,p,scale=1){
 const W=c.canvas.width,H=c.canvas.height,clip=Pose.clips[id],v=Pose.sample(id,p*clip.sec),mint='#64ecd4',gold='#ffb14b',ink='#081d31',glint='#fff7e8'
 c.save();c.translate(W/2,H*.565);const u=Math.min(W/365,H/264);c.scale(u,u)
 function line(points,col,w=2){c.strokeStyle=col;c.lineWidth=w;c.lineCap=c.lineJoin='round';c.beginPath();for(let [x,y] of points)c.lineTo(x,y);c.stroke()}
 function dot(x,y,r,color,ry=r){c.fillStyle=color;c.beginPath();c.ellipse(x,y,r,Math.max(.15,ry),0,0,Math.PI*2);c.fill()}
 for(let x=-165;x<166;x+=15)line([[x,-95],[x,90]],'#92bfe116',.38)
 for(let y=-90;y<91;y+=15)line([[-165,y],[165,y]],'#92bfe116',.38)
 if(clip.rig==='bridge'){
  line([[-161,65],[161,65]],'#3077af')
  c.translate(v.x,v.y);c.rotate(v.deck*Math.PI/180)
  for(let i of [-1,1]){
   const f=i===1?v.legR:v.legL;
   line([[54*i,0],[67*i,26+f*.44],[51*i,55+f],[69*i,55+f]],i===1?mint:gold,7)
   dot(67*i,26+f*.44,4,glint)
   line([[54*i,0],[54*i,-48]],mint,4)
   line([[84*i,0],[54*i,-44],[24*i,0]],glint,1)
   dot(i*14,-19,10,glint,12*(1-v.blink));dot(i*14+v.eye*5,-20,5,ink,6*(1-v.blink))
  }
  line([[-88,0],[88,0]],mint,6)
  if(id==='CD35'){dot(0,8,15,ink,v.jaw*11+3);line([[-38,18],[38,5],[55,11]],'#ff6849',4)}
  if(id==='CD34'){c.translate(0,-36+v.hat);c.fillStyle=p>.5?gold:mint;c.fillRect(-21,-13,42,14);line([[-31,0],[31,0]],c.fillStyle,4)}
 }else{
  let b=Pose.joints(v,scale);
  let floor=60*scale;
  let shift=['CD08','CD13','CD45','CD46','CD50','CD63','CD29','CD52','CD60'].includes(id)?0:floor-Math.max(b.heelL[1],b.heelR[1]);
  line([[-163,floor+3],[163,floor+3]],'#59829b',.85);
  c.translate(0,shift)
  for(let s of ['L','R']){
    let col=s==='L'?gold:mint
    line([b.pelvis,b['knee'+s],b['heel'+s],b['toe'+s]],col,5)
    line([b['shoulder'+s],b['elbow'+s],b['hand'+s],b['grip'+s]],col,3.6)
    for(let k of ['elbow','knee','heel','hand'])dot(...b[k+s],2.55,glint)
  }
  line([b.pelvis,b.chest,b.skull],glint,6);dot(...b.pelvis,5.2,mint);dot(...b.chest,5,glint)
  dot(...b.gripR,v.grip*3.2+.4,'#ff736e')
  c.translate(...b.skull);c.rotate((v.head+v.spine+v.roll)*Math.PI/180);dot(0,0,11,mint,13);dot(6+v.yaw*.16,-1,5.8,ink,3.6);dot(8+v.yaw*.16,-1,1.6,glint)
 }
 c.restore()
}
root.Preview=draw;
})(typeof window==='undefined'?globalThis:window);
