'use strict';
// Local statistics only. Call once per grid point and surface, then interpolate
// the returned curves across the original photograph using its own guide.
const knots = [6, 14, 22, 30, 40, 50, 60, 70, 85];
const ranks = [.008,.025,.05,.10,.17,.27,.38,.5,.62,.73,.83,.90,.95,.975,.992];
const bell = t => Math.exp(-.5*t*t);
const clamp = (x,lo,hi) => Math.min(hi,Math.max(lo,x));
function histogram() {
  const bins = Array.from({length:101}, () => [0,0,0]);
  let total = 0;
  return {
    add(L,a,b,w) {
      const v = bins[Math.round(L)];
      v[0] += w; v[1] += w*a; v[2] += w*b; total += w;
    },
    percentile(p) {
      let n = p*total;
      for (let i=0;i<=100;i++) {
        if (bins[i][0] && n<=bins[i][0]) return i-.5+n/bins[i][0];
        n -= bins[i][0];
      }
      return 100;
    },
    chroma(L) {
      let w=0,a=0,b=0;
      for(let i=0;i<=100;i++) {
        const t = bell((i-L)/11), v=bins[i];
        w+=t*v[0]; a+=t*v[1]; b+=t*v[2];
      }
      return [w?a/w:0,w?b/w:0,w/(w+.024*total+1e-9)];
    }
  };
}
function fit(pairs) {
  const src=histogram(), ref=histogram();
  let sum=0,squares=0;
  for(const row of pairs) {
    if(row.length!==7 || !row.every(Number.isFinite) || row[0]<0 || row[0]>100 ||
       row[3]<0 || row[3]>100 || row[6]<0 || row[6]>1)
      throw new RangeError('Expected paired CIELAB values and a weight from 0 to 1');
    const [L,a,b,R,c,d,weight]=row;
    const w=weight*(Math.abs(L-R)>26?.25:1);
    if(!w) continue;
    src.add(L,a,b,w); ref.add(R,c,d,w); sum+=w; squares+=w*w;
  }
  const effective=squares?sum*sum/squares:0;
  const support=clamp((effective-12)/40,0,1)*clamp(sum/16,0,1);
  if (!support) return knots.map(L=>[L,0,0,0]);
  const points=ranks.map(p=>{
    const L=src.percentile(p);
    return [L,clamp(ref.percentile(p)-L,-14,10)];
  });
  const curve=[];
  for (const L of knots) {
    let num=0,den=0;
    for(const [s,d] of points) { const w=bell((s-L)/5.3); num+=w*d; den+=w; }
    let dl=support*num/(den+.045);
    const last=curve[curve.length-1];
    if(last) dl=clamp(dl,last[1]-.7*(L-last[0]),last[1]+.85*(L-last[0]));
    const [a,b,w]=src.chroma(L), [c,d,z]=ref.chroma(L+dl);
    const t=.91*support*Math.min(w,z)*clamp(den/.15,0,1);
    curve.push([L,dl,t*clamp(c-a,-4,5),t*clamp(d-b,-5,5)]);
  }
  return curve;
}
module.exports={fit};
