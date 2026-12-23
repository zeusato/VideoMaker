'use strict';
// Lõi mô phỏng vải trên lưới hạt, chạy được trong Node (ghi sẵn vào hành động) và trong trình duyệt (vải sống khi kéo khớp).
// Mỗi khung chia nhiều bước nhỏ: trọng lực, sức cản không khí theo mặt vải, gió, chiếu khoảng cách giữa các hạt, va chạm có ma sát với khối thân.
// Khối thân là bán kính theo cao độ và góc quanh trục Y của xương (vai_bay.Tru). Độ dài tính bằng mét. Mô tả d do VaiRig.goi() của vai_bay.py viết ra;
// hat, nghi ở hệ nào cũng được miễn cùng hệ, chỉ hướng lên (cfg.tren), gió và ma trận xương từng khung là theo hệ đang chạy.
(function(goc,f){if(typeof module==='object'&&module.exports)module.exports=f();else goc.Vai=f()})(typeof self!=='undefined'?self:this,function(){
const quat=(m,i,q,j)=>{ // ma trận 3x4 theo hàng tại m[i..] -> xyzw tại q[j..]
 const a=m[i],b=m[i+5],c=m[i+10],t=a+b+c;let x,y,z,w,s;
 if(t>0){s=.5/Math.sqrt(t+1);w=.25/s;x=(m[i+9]-m[i+6])*s;y=(m[i+2]-m[i+8])*s;z=(m[i+4]-m[i+1])*s}
 else if(a>b&&a>c){s=2*Math.sqrt(1+a-b-c);w=(m[i+9]-m[i+6])/s;x=.25*s;y=(m[i+1]+m[i+4])/s;z=(m[i+2]+m[i+8])/s}
 else if(b>c){s=2*Math.sqrt(1+b-a-c);w=(m[i+2]-m[i+8])/s;x=(m[i+1]+m[i+4])/s;y=.25*s;z=(m[i+6]+m[i+9])/s}
 else{s=2*Math.sqrt(1+c-a-b);w=(m[i+4]-m[i+1])/s;x=(m[i+2]+m[i+8])/s;y=(m[i+6]+m[i+9])/s;z=.25*s}
 q[j]=x;q[j+1]=y;q[j+2]=z;q[j+3]=w};
const hop=(a,b,i,u,r,k)=>{ // trộn quaternion a[i..], b[i..] rồi ghi ma trận 3x3 theo hàng tại r[k..]
 const d=a[i]*b[i]+a[i+1]*b[i+1]+a[i+2]*b[i+2]+a[i+3]*b[i+3],s=d<0?-u:u,v=1-u;let x=a[i]*v+b[i]*s,y=a[i+1]*v+b[i+1]*s,z=a[i+2]*v+b[i+2]*s,w=a[i+3]*v+b[i+3]*s;const l=1/Math.sqrt(x*x+y*y+z*z+w*w);x*=l;y*=l;z*=l;w*=l;
 r[k]=1-2*(y*y+z*z);r[k+1]=2*(x*y-z*w);r[k+2]=2*(x*z+y*w);r[k+3]=2*(x*y+z*w);r[k+4]=1-2*(x*x+z*z);r[k+5]=2*(y*z-x*w);r[k+6]=2*(x*z-y*w);r[k+7]=2*(y*z+x*w);r[k+8]=1-2*(x*x+y*y)};
const truc=(y,x)=>{ // hệ trục có cột Y dọc theo y, cột X gần x nhất: 3x3 theo hàng
 let l=1/(Math.hypot(...y)+1e-12);const a=y[0]*l,b=y[1]*l,c=y[2]*l,d=x[0]*a+x[1]*b+x[2]*c;let e=x[0]-a*d,f=x[1]-b*d,g=x[2]-c*d;l=1/(Math.hypot(e,f,g)+1e-12);e*=l;f*=l;g*=l;
 return[e,a,f*c-g*b,f,b,g*a-e*c,g,c,e*b-f*a]};
const cucBo=(N,p)=>{const x=p[0]-N[3],y=p[1]-N[7],z=p[2]-N[11];return[N[0]*x+N[4]*y+N[8]*z,N[1]*x+N[5]*y+N[9]*z,N[2]*x+N[6]*y+N[10]*z]};
class Vai{
 // d: {xuong:[tên xương cha và khối], tam:[{ten, cha, hat, co, ghim, cung, nang, hang, xuong, goc}], tru:{tên:{y0,y1,n,k,t,r}}, nghi:{tên: 12 số}, truoc_sau:[[i, j]], truoc:[x,y,z], cfg}
 constructor(d,cfg={}){
  const c=this.cfg=Object.assign({con:16,g:26,day:.5,ma_sat:.25,can:[.30,.22],tren:[0,0,1],san:.12,toc:90,lap:1,dt0:1/480,co:1},d.cfg,cfg);this.d=d;
  const B=this.B=d.xuong.length,id={};d.xuong.forEach((n,i)=>id[n]=i);
  let n=0;for(const t of d.tam){t.R=t.hat.length;t.C=t.hat[0].length;t.i0=n;n+=t.R*t.C}
  this.n=n;const F=k=>new Float64Array(k);this.p=F(3*n);this.o=F(3*n);this.v=F(3*n);this.nn=F(3*n);this.w=F(n);this.l0=F(3*n);this.nang=F(3*n);this.cha=new Int32Array(n);this.song=new Uint8Array(n);this.hx=new Int32Array(4*n);
  const rb=[],neo=[],kc=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
  for(const t of d.tam){
   const {R,C,i0}=t,co=(r,c)=>r>=0&&c>=0&&r<R&&c<C&&(!t.co||t.co[r][c]),ix=(r,c)=>i0+r*C+c,ch=id[t.cha],m=d.nghi[t.cha],k=Object.assign({doc:1,ngang:.8,cheo:.22,uon:.045,uon_ngang:.12},t.cung||{});
   for(let r=0;r<R;r++)for(let q=0;q<C;q++){const i=ix(r,q);
    this.cha[i]=ch;this.song[i]=co(r,q)?1:0;this.w[i]=co(r,q)&&r>=t.ghim?1:0;this.l0.set(cucBo(m,t.hat[r][q]),3*i);
    [[r-1,q],[r+1,q],[r,q-1],[r,q+1]].forEach(([a,b],j)=>this.hx[4*i+j]=co(a,b)?ix(a,b):i);
    if(t.nang)this.nang.set(t.nang,3*i)}
   const them=(dr,dc,s)=>{for(let r=0;r<R;r++)for(let q=0;q<C;q++)if(co(r,q)&&co(r+dr,q+dc)){const a=ix(r,q),b=ix(r+dr,q+dc),w=this.w[a]+this.w[b];if(w>0)rb.push([a,b,kc(t.hat[r][q],t.hat[r+dr][q+dc]),s*this.w[a]/w,s*this.w[b]/w])}};
   them(2,0,k.uon);them(0,2,k.uon_ngang);them(1,1,k.cheo);them(1,-1,k.cheo);them(0,1,k.ngang);them(1,0,k.doc);
   for(let q=0;q<C;q++){let l=0;for(let r=t.ghim;r<R;r++){l+=kc(t.hat[r][q],t.hat[r-1][q]);if(co(r,q))neo.push([ix(r,q),ix(t.ghim-1,q),l*1.004])}}
  }
  const m=rb.length;this.m=m;this.ra=new Int32Array(m);this.rb=new Int32Array(m);this.rl=F(m);this.ka=F(m);this.kb=F(m);rb.forEach((q,i)=>{[this.ra[i],this.rb[i],this.rl[i],this.ka[i],this.kb[i]]=q});
  this.neo=neo;this.tru=Object.entries(d.tru).filter(([n])=>n in id).map(([ten,q],so)=>({ten,id:so,b:id[ten],y0:q.y0,y1:q.y1,n:q.n,k:q.k,t:Float64Array.from(q.t),r:Float64Array.from(q.r),bk:Math.max(...q.r)}));
  this.q0=F(4*B);this.q1=F(4*B);this.t0=F(3*B);this.t1=F(3*B);this.R=F(9*B);this.T=F(3*B);this.R_=F(9*B);this.T_=F(3*B);
 }
 _nap(M,q,t){for(let i=0;i<this.B;i++){quat(M,12*i,q,4*i);t[3*i]=M[12*i+3];t[3*i+1]=M[12*i+7];t[3*i+2]=M[12*i+11]}}
 _ghim(tat){const {p,l0,cha,w,song,R,T,n}=this;for(let i=0;i<n;i++)if(song[i]&&(tat||!w[i])){const c=cha[i],k=9*c,x=l0[3*i],y=l0[3*i+1],z=l0[3*i+2];p[3*i]=R[k]*x+R[k+1]*y+R[k+2]*z+T[3*c];p[3*i+1]=R[k+3]*x+R[k+4]*y+R[k+5]*z+T[3*c+1];p[3*i+2]=R[k+6]*x+R[k+7]*y+R[k+8]*z+T[3*c+2]}}
 _noi(u){const {q0,q1,t0,t1,R,T}=this;for(let i=0;i<this.B;i++){hop(q0,q1,4*i,u,R,9*i);for(let j=3*i;j<3*i+3;j++)T[j]=t0[j]*(1-u)+t1[j]*u}}
 // thân nhảy ngay sang tư thế M, vải giữ nguyên (đổi dáng đột ngột, không quét khối va chạm qua vải)
 nhay(M){this._nap(M,this.q0,this.t0);this._nap(M,this.q1,this.t1);this._noi(0);this.R_.set(this.R);this.T_.set(this.T);this._ghim(false)}
 // vải về đúng hình dáng nghỉ, gắn cứng theo xương cha ở tư thế M
 dat(M){this.nhay(M);this._ghim(true);this.o.set(this.p);this.v.fill(0)}
 // khoảng cách từ hạt i tới khối t (mét, âm là lấn vào); ap: đẩy hạt ra và áp ma sát
 _cham(t,i,ap){
  const {p,o,R,T,R_,T_,cfg}=this,k=9*t.b,x=p[3*i]-T[3*t.b],y=p[3*i+1]-T[3*t.b+1],z=p[3*i+2]-T[3*t.b+2],Ly=R[k+1]*x+R[k+4]*y+R[k+7]*z,f=(Ly-t.y0)/(t.y1-t.y0)*(t.n-1);
  if(f<-.2||f>t.n-.8)return 9;
  const Lx=R[k]*x+R[k+3]*y+R[k+6]*z,Lz=R[k+2]*x+R[k+5]*y+R[k+8]*z,a=Math.min(t.n-2,Math.max(0,Math.floor(f))),u=Math.min(1,Math.max(0,f-a)),dx=Lx-(t.t[2*a]*(1-u)+t.t[2*a+2]*u),dz=Lz-(t.t[2*a+1]*(1-u)+t.t[2*a+3]*u),ro=Math.sqrt(dx*dx+dz*dz)+1e-9;
  if(ro>t.bk+cfg.day&&ap)return ro-t.bk;
  const g=Math.atan2(dx,dz)*t.k/(2*Math.PI)-.5,b=Math.floor(g),s=g-b,b0=((b%t.k)+t.k)%t.k,b1=(b0+1)%t.k,A=a*t.k,C=A+t.k,e=Math.min(f,t.n-1-f)*(t.y1-t.y0)/(t.n-1),
   r=((t.r[A+b0]*(1-s)+t.r[A+b1]*s)*(1-u)+(t.r[C+b0]*(1-s)+t.r[C+b1]*s)*u)*Math.sqrt(Math.min(1,Math.max(0,e/(.9*cfg.co)+.15))),c=ro-r;
  if(!ap)return c;
  const pen=cfg.day-c;if(pen<=0)return c;
  const hx=dx/ro,hz=dz/ro,wx=R[k]*hx+R[k+2]*hz,wy=R[k+3]*hx+R[k+5]*hz,wz=R[k+6]*hx+R[k+8]*hz;
  p[3*i]+=wx*pen;p[3*i+1]+=wy*pen;p[3*i+2]+=wz*pen;
  // ma sát: kéo hạt về chỗ nó sẽ tới nếu dính vào khối
  const X=o[3*i]-T_[3*t.b],Y=o[3*i+1]-T_[3*t.b+1],Z=o[3*i+2]-T_[3*t.b+2],a0=R_[k]*X+R_[k+3]*Y+R_[k+6]*Z,a1=R_[k+1]*X+R_[k+4]*Y+R_[k+7]*Z,a2=R_[k+2]*X+R_[k+5]*Y+R_[k+8]*Z;
  let rx=p[3*i]-(R[k]*a0+R[k+1]*a1+R[k+2]*a2+T[3*t.b]),ry=p[3*i+1]-(R[k+3]*a0+R[k+4]*a1+R[k+5]*a2+T[3*t.b+1]),rz=p[3*i+2]-(R[k+6]*a0+R[k+7]*a1+R[k+8]*a2+T[3*t.b+2]);
  const h=rx*wx+ry*wy+rz*wz;rx-=h*wx;ry-=h*wy;rz-=h*wz;const l=Math.sqrt(rx*rx+ry*ry+rz*rz)+1e-9,m=Math.min(1,cfg.ma_sat*pen/l);p[3*i]-=rx*m;p[3*i+1]-=ry*m;p[3*i+2]-=rz*m;return c}
 // tiến một khung dài dtk giây, thân đi từ tư thế trước tới M; gio = [x, y, z, toả ngang từ trục thân ra] (m/s)
 khung(M,dtk,gio){
  const {cfg,p,o,v,w,nn,hx,song,cha,nang,n,m,ra,rb,rl,ka,kb,tru,d,R,T}=this,con=Math.max(1,Math.round(dtk/cfg.dt0)),dt=dtk/con,[ux,uy,uz]=cfg.tren,G=gio||[0,0,0,0];
  this.q0.set(this.q1);this.t0.set(this.t1);this._nap(M,this.q1,this.t1);
  // cặp hạt–khối có thể chạm trong khung này
  const cap=[];for(const u of [0,1]){this._noi(u);for(const t of tru){const k=9*t.b,a=T[3*t.b],b=T[3*t.b+1],c=T[3*t.b+2],R2=(t.bk+2.2*cfg.co)**2;for(let i=0;i<n;i++)if(w[i]){const x=p[3*i]-a,y=p[3*i+1]-b,z=p[3*i+2]-c,Ly=R[k+1]*x+R[k+4]*y+R[k+7]*z;if(Ly>t.y0-2&&Ly<t.y1+2&&x*x+y*y+z*z-Ly*Ly<R2)cap.push(t.id*65536+i)}}}
  const cs=[...new Set(cap)];
  for(let i=0;i<n;i++)if(song[i]){const a=3*hx[4*i],b=3*hx[4*i+1],c=3*hx[4*i+2],e=3*hx[4*i+3],x1=p[b]-p[a],y1=p[b+1]-p[a+1],z1=p[b+2]-p[a+2],x2=p[e]-p[c],y2=p[e+1]-p[c+1],z2=p[e+2]-p[c+2],X=y1*z2-z1*y2,Y=z1*x2-x1*z2,Z=x1*y2-y1*x2,l=1/(Math.sqrt(X*X+Y*Y+Z*Z)+1e-9);nn[3*i]=X*l;nn[3*i+1]=Y*l;nn[3*i+2]=Z*l}
  const ho=9*cha[0],H=3*cha[0];
  for(let k=1;k<=con;k++){
   if(k===1)this._noi(0);this.R_.set(R);this.T_.set(T);this._noi(k/con);
   for(let i=0;i<n;i++){const j=3*i;if(!w[i])continue;
    let wx=G[0],wy=G[1],wz=G[2];if(G[3]){let x=p[j]-T[H],y=p[j+1]-T[H+1],z=p[j+2]-T[H+2];const h=x*ux+y*uy+z*uz;x-=h*ux;y-=h*uy;z-=h*uz;const l=G[3]/(Math.sqrt(x*x+y*y+z*z)+.5*cfg.co);wx+=x*l;wy+=y*l;wz+=z*l}
    const ax=v[j]-wx,ay=v[j+1]-wy,az=v[j+2]-wz,vn=ax*nn[j]+ay*nn[j+1]+az*nn[j+2],f=-cfg.can[0]*Math.abs(vn)*vn,c=9*cha[i],N0=nang[j],N1=nang[j+1],N2=nang[j+2];
    v[j]+=(-cfg.g*ux+f*nn[j]-cfg.can[1]*ax+R[c]*N0+R[c+1]*N1+R[c+2]*N2)*dt;v[j+1]+=(-cfg.g*uy+f*nn[j+1]-cfg.can[1]*ay+R[c+3]*N0+R[c+4]*N1+R[c+5]*N2)*dt;v[j+2]+=(-cfg.g*uz+f*nn[j+2]-cfg.can[1]*az+R[c+6]*N0+R[c+7]*N1+R[c+8]*N2)*dt;
    o[j]=p[j];o[j+1]=p[j+1];o[j+2]=p[j+2];p[j]+=v[j]*dt;p[j+1]+=v[j+1]*dt;p[j+2]+=v[j+2]*dt}
   this._ghim(false);
   for(let it=0;it<cfg.lap;it++)for(let c=0;c<m;c++){const a=3*ra[c],b=3*rb[c],x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],l=Math.sqrt(x*x+y*y+z*z)+1e-12,s=(l-rl[c])/l,A=s*ka[c],D=s*kb[c];p[a]+=x*A;p[a+1]+=y*A;p[a+2]+=z*A;p[b]-=x*D;p[b+1]-=y*D;p[b+2]-=z*D}
   for(const [a,b,L] of this.neo){const i=3*a,j=3*b,x=p[i]-p[j],y=p[i+1]-p[j+1],z=p[i+2]-p[j+2],l2=x*x+y*y+z*z;if(l2>L*L){const s=1-L/Math.sqrt(l2);p[i]-=x*s;p[i+1]-=y*s;p[i+2]-=z*s}}
   if(d.truoc_sau)for(const [a,b] of d.truoc_sau){const A=d.tam[a],D=d.tam[b],f=d.truoc,fx=R[ho]*f[0]+R[ho+1]*f[1]+R[ho+2]*f[2],fy=R[ho+3]*f[0]+R[ho+4]*f[1]+R[ho+5]*f[2],fz=R[ho+6]*f[0]+R[ho+7]*f[1]+R[ho+8]*f[2];
    for(let r=0;r<A.R;r++)for(let c=0;c<A.C;c++){const i=A.i0+r*A.C+c,j=D.i0+r*D.C+c;if(!song[i]||!song[j])continue;const h=(p[3*i]-p[3*j])*fx+(p[3*i+1]-p[3*j+1])*fy+(p[3*i+2]-p[3*j+2])*fz-.7*cfg.co;if(h<0){const s=-h*.5;if(w[i]){p[3*i]+=fx*s;p[3*i+1]+=fy*s;p[3*i+2]+=fz*s}if(w[j]){p[3*j]-=fx*s;p[3*j+1]-=fy*s;p[3*j+2]-=fz*s}}}}
   for(const q of cs)this._cham(tru[Math.floor(q/65536)],q%65536,true);
   for(let i=0;i<n;i++)if(w[i]){const j=3*i,h=p[j]*ux+p[j+1]*uy+p[j+2]*uz-cfg.san;if(h<0){p[j]-=h*ux;p[j+1]-=h*uy;p[j+2]-=h*uz}
    let a=(p[j]-o[j])/dt,b=(p[j+1]-o[j+1])/dt,c=(p[j+2]-o[j+2])/dt;const l=Math.sqrt(a*a+b*b+c*c);if(l>cfg.toc){const s=cfg.toc/l;a*=s;b*=s;c*=s}v[j]=a;v[j+1]=b;v[j+2]=c}
  }}
 // tốc độ lớn nhất của hạt (m/s)
 nhanh(){let s=0;const v=this.v;for(let i=0;i<v.length;i+=3)s=Math.max(s,v[i]*v[i]+v[i+1]*v[i+1]+v[i+2]*v[i+2]);return Math.sqrt(s)}
 // tốc độ mà 98% số hạt không vượt (m/s), để biết vải đã yên chưa: hạt kẹt giữa hai tấm giáp có thể rung mãi vài milimét nên không tính
 dong(){const s=[],{v,w,n}=this;for(let i=0;i<n;i++)if(w[i])s.push(v[3*i]**2+v[3*i+1]**2+v[3*i+2]**2);s.sort((a,b)=>a-b);return Math.sqrt(s[Math.floor(s.length*.98)])}
 // độ lún sâu nhất của mặt giữa vải vào khối ở tư thế hiện tại: [mét, tên khối]
 lun(){let s=-9,t0='';for(const t of this.tru)for(const q of this.d.tam)for(let i=q.i0+(q.ghim+1)*q.C;i<q.i0+q.R*q.C;i++)if(this.song[i]){const c=-this._cham(t,i,false);if(c>s){s=c;t0=t.ten}}return[s,t0]}
 // ---- hạt <-> xương khi chạy sống. MA(tên) trả ma trận 3x4 theo hàng của xương đang hiển thị
 _chuoi(){
  if(this.ch)return this.ch;
  const {nghi,tam}=this.d,tr=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],kq=[];
  for(const t of tam)for(const k in t.xuong){const q=+k,co=(r,c)=>!t.co||t.co[r][c];
   t.xuong[k].forEach((ten,j)=>{let a=t.hang[j],b=t.hang[j+1];while(!co(b,q))b--;
    const m=(a+b)>>1,e=q>0&&co(m,q-1)?q-1:q,h=q<t.C-1&&co(m,q+1)?q+1:q,cha=j?t.xuong[k][j-1]:t.goc,N=nghi[ten],F=truc(tr(t.hat[b][q],t.hat[a][q]),tr(t.hat[m][h],t.hat[m][e])),K=[];
    for(let x=0;x<3;x++)for(let y=0;y<3;y++)K.push(F[x]*N[y]+F[3+x]*N[4+y]+F[6+x]*N[8+y]);
    kq.push({ten,cha,K,l:cucBo(nghi[cha],[N[3],N[7],N[11]]),b:3*(t.i0+b*t.C+q),e:3*(t.i0+m*t.C+e),h:3*(t.i0+m*t.C+h)})})}
  return this.ch=kq}
 // góc cục bộ (gồm cả góc nghỉ) của mọi xương vải theo hạt: dat(tên, x, y, z, w). Mỗi xương nhắm từ đầu thật của nó tới hạt đích nên sai số không dồn xuống gấu
 xuong(MA,dat){
  const W={},p=this.p,q=[0,0,0,1];
  for(const c of this._chuoi()){
   const M=W[c.cha]||MA(c.cha),[a,b,e]=c.l,X=M[0]*a+M[1]*b+M[2]*e+M[3],Y=M[4]*a+M[5]*b+M[6]*e+M[7],Z=M[8]*a+M[9]*b+M[10]*e+M[11],K=c.K,
    F=truc([p[c.b]-X,p[c.b+1]-Y,p[c.b+2]-Z],[p[c.h]-p[c.e],p[c.h+1]-p[c.e+1],p[c.h+2]-p[c.e+2]]),R=new Array(12),L=new Array(12);
   for(let i=0;i<3;i++)for(let j=0;j<3;j++)R[4*i+j]=F[3*i]*K[j]+F[3*i+1]*K[3+j]+F[3*i+2]*K[6+j];R[3]=X;R[7]=Y;R[11]=Z;W[c.ten]=R;
   for(let i=0;i<3;i++)for(let j=0;j<3;j++)L[4*i+j]=M[i]*R[j]+M[4+i]*R[4+j]+M[8+i]*R[8+j];
   quat(L,0,q,0);dat(c.ten,q[0],q[1],q[2],q[3])}}
 // đặt hạt theo dáng xương vải đang hiển thị, để chuyển từ hành động sang mô phỏng sống mà vải không giật
 tuXuong(MA,M){
  this.nhay(M);const {p,song,d}=this,nho={},B=n=>nho[n]=nho[n]||MA(n);
  for(const t of d.tam){const cs=Object.keys(t.xuong).map(Number),bc=t.hang[1]-t.hang[0];
   for(let r=t.ghim;r<t.R;r++)for(let q=0;q<t.C;q++){const i=3*(t.i0+r*t.C+q);if(!song[i/3])continue;
    let gan=1e9,ds=[];for(const c of cs){const g=Math.abs(c-q)+(r>t.hang[t.xuong[c].length]?4:0);if(g<gan){gan=g;ds=[c]}else if(g===gan)ds.push(c)}
    let x=0,y=0,z=0;for(const c of ds){const X=t.xuong[c],n=r<=t.hang[0]?t.goc:X[Math.min(X.length-1,Math.floor((r-t.hang[0]-.5)/bc))],[a,b,e]=cucBo(d.nghi[n],t.hat[r][q]),m=B(n);x+=m[0]*a+m[1]*b+m[2]*e+m[3];y+=m[4]*a+m[5]*b+m[6]*e+m[7];z+=m[8]*a+m[9]*b+m[10]*e+m[11]}
    p[i]=x/ds.length;p[i+1]=y/ds.length;p[i+2]=z/ds.length}}
  this.o.set(p);this.v.fill(0)}
}
return Vai});
// ---------------------------------------------------------------- chạy bằng Node: node vai.js vào.json ma-tran.bin ra.bin
// mot_lan: đứng yên ở khung đầu cho vải rủ xong rồi chạy đúng một lượt; không có thì chạy chu_ky vòng, vòng cuối hoà vào vòng trước cho khép kín
if(typeof require==='function'&&typeof module==='object'&&require.main===module){
 const fs=require('fs'),Vai=module.exports,d=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),b=fs.readFileSync(process.argv[3]),KM=new Float64Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),t0=Date.now();
 const {N,fps,tien,gio,hoa}=d,V=new Vai(d),B=d.xuong.length,n3=V.n*3,M=new Float64Array(12*B),ck=Math.max(2,d.chu_ky),lay=f=>{const c=d.mot_lan?0:Math.floor(f/N),k=f-c*N;M.set(KM.subarray(k*12*B,(k+1)*12*B));if(c)for(let i=0;i<B;i++)for(let j=0;j<3;j++)M[12*i+4*j+3]+=c*tien[j];return M};
 V.dat(lay(0));let lun=[-9,'',0],nhanh=0;const O=new Float32Array((N+1)*n3),soat=k=>{const q=V.lun();if(q[0]>lun[0])lun=[q[0],q[1],k];nhanh=Math.max(nhanh,V.nhanh());if(!(V.p[3*V.n-3]===V.p[3*V.n-3]))throw Error('mô phỏng hỏng ở khung '+k)};
 let lech=0,tong;
 if(d.mot_lan){const dau=Math.round((d.cho||5)*fps);tong=dau+N;for(let f=0;f<dau;f++)V.khung(lay(0),1/fps,gio&&gio[0]);O.set(V.p,0);for(let f=1;f<=N;f++){V.khung(lay(f),1/fps,gio&&gio[f-1]);O.set(V.p,f*n3);soat(f+1)}}
 else{
  const L=new Float32Array((2*N+1)*n3),dau=(ck-2)*N;tong=ck*N;if(!dau)L.set(V.p,0);
  for(let f=1;f<=tong;f++){V.khung(lay(f),1/fps,gio&&gio[(f-1)%N]);if(f>=dau)L.set(V.p,(f-dau)*n3);if(f>tong-N)soat(f-(tong-N)+1)}
  const h=Math.min(N,hoa||Math.max(12,Math.round(.8*fps)));
  for(let f=0;f<=N;f++){let u=Math.min(1,Math.max(0,(f-(N-h))/h));u=u*u*u*(u*(6*u-15)+10);const a=(N+f)*n3,c=f*n3;for(let i=0;i<n3;i++){const s=(ck-1)*tien[i%3],A=L[a+i]-s,D=L[c+i]-s+tien[i%3];if(f===N&&V.song[i/3|0])lech=Math.max(lech,Math.abs(A-D));O[c+i]=A*(1-u)+D*u}}}
 fs.writeFileSync(process.argv[4],Buffer.from(O.buffer));console.log(JSON.stringify({ms_khung:+((Date.now()-t0)/tong).toFixed(2),lun:[+lun[0].toFixed(2),lun[1],lun[2]],nhanh:+nhanh.toFixed(1),khep_vong:+lech.toFixed(2)}))}
