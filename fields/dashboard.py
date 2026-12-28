"""Regenerate or check the self-contained radar comparison."""
import json,sys
from pathlib import Path
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(DIR))
from tables import read

def data():
    records={}
    for pair in ('main','hold'):
        folder=DIR/'results'/pair
        values=read(folder/'panel_values.csv')
        bounds=read(folder/'uniform_summary.csv')
        centers=read(folder/'summary.csv')
        for k in ('1','2'):
            cases={}
            for w in ('parcel','pixel'):
                v=[r for r in values if r['k']==k and r['weight']==w]
                assert [int(r['panel']) for r in v]==list(range(65))
                b,=[r for r in bounds if r['mode']=='radar' and r['k']==k and r['targets']=='all' and r['weight']==w]
                c,=[r for r in centers if r['mode']=='radar' and r['k']==k and r['targets']=='all' and r['weight']==w and
                    r['design']=='pool' and r['policy']=='center']
                cases[w]=dict(original=[float(v[0][s]) for s in ('broad','narrow','change')],
                     lists=[float(r['change']) for r in v[1:]],center=[float(c['change'])],
                     bounds=[float(b[s]) for s in ('change_lo','change_hi')])
            records[pair+k]=cases
    return json.dumps(records,sort_keys=True,separators=(',',':'))

PAGE='''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>Fields or pixels? · PASTIS-R radar</title>
<style>
:root{--paper:#f5f3ed;--ink:#112f35;--sub:#425c60;--warm:#a2381e;--blue:#215089;--green:#046954}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.52 system-ui,sans-serif}
main{max-width:1000px;margin:0 auto;padding:34px 4vw}h1,h2,p{margin:0 0 .75rem}
h1{font:normal clamp(2rem,5vw,3.6rem)/1.06 Georgia,serif;letter-spacing:-.035em;max-width:760px}
h2{font-size:1.06rem}p{max-width:820px}.kicker{letter-spacing:.13em;text-transform:uppercase;font-weight:750;font-size:.78rem;color:var(--green)}
.controls, .cards{display:grid;gap:1rem;grid-template-columns:repeat(3,minmax(0,1fr));margin:24px 0}
label{display:block;font-weight:650;font-size:.86rem}select,input{width:100%;min-height:38px;display:block;margin-top:.4rem;accent-color:var(--green)}
select{color:var(--ink);background:white;border:1px solid #93a5a4;border-radius:5px;font-size:1rem;padding:.35rem}
.range{grid-column:3}.range span{float:right;font-weight:550}.cards{background:#fff;padding:15px 18px;border-radius:7px}
.metric{font-variant-numeric:tabular-nums}.metric strong{font-size:clamp(1.5rem,3vw,2rem);display:block;line-height:1.25}
small,.note{font-size:.86rem;color:var(--sub)}.chart{background:white;border-radius:7px;padding:15px 16px 8px}
svg{display:block;width:100%;height:auto;overflow:visible}.key{display:flex;flex-wrap:wrap;gap:.9rem;font-size:.84rem;font-weight:600}
.orig{color:var(--blue)}.full{color:var(--green)}.neg{color:var(--warm)}
.foot{margin-top:1.3rem;border-top:1px solid #adbcba;padding-top:1.1rem}
a{color:var(--blue)}output{font-weight:700}
@media(max-width:720px){.controls{grid-template-columns:1fr 1fr}.range{grid-column:1/-1}.cards{grid-template-columns:1fr 1fr}.metric:last-child{grid-column:1/-1}.chart{padding:12px 7px}main{padding:24px 3.5vw}}
</style>
<main>
<p class="kicker">Two geographic pairs · Sentinel-1 radar</p>
<h1>Does a smaller local region widen the error gap?</h1>
<p>Each test field stays outside the training library. Move from a whole tile to one patch as the local region. At each boundary the gap is outside error minus local error. A positive change means that the local advantage grows.</p>
<div class="controls">
<label>Geographic pair<select id="pair"><option value="hold" selected>Check pair</option><option value="main">Date-matched pair</option></select></label>
<label>Donor fields per class<select id="k"><option value="2" selected>Two · four pixels total</option><option value="1">One · two pixels total</option></select></label>
<label class="range"><span><output id="part">100%</output></span>Pixel share of scoring
<input type="range" min="0" max="100" value="100" step="1" id="mix"><small>0% gives equal weight to fields</small></label>
</div>
<section class="cards" aria-live="polite">
<div class="metric orig">Original eight candidates<strong id="mainValue"></strong><small id="gaps"></small></div>
<div class="metric">Negative changes<strong id="negative"></strong><small>Additional candidate lists</small></div>
<div class="metric full">All pixels eligible<strong id="uniform"></strong><small>Uniform draw, numeric bounds</small></div>
</section>
<section class="chart">
<h2>Change in the gap, in percentage points</h2>
<div class="key"><span class="orig">━━ Original eight</span><span class="full">┄┄ All eligible</span><span>● Alternative eights</span><span class="neg">● Negative</span></div>
<svg role="img" id="plot" viewBox="0 0 810 319" aria-label="Gap changes for 64 additional candidate lists"></svg>
<p class="note" id="caption"></p></section>
<p class="foot"><strong>Move the slider</strong> to mix the expected score of a uniformly selected field with the expected score of a uniformly selected pixel. In both cases every eligible test pixel is scored. The only change is the weight it receives.</p>
<p class="note" id="center"></p>
<p class="note">Each dot is a fixed set of eight eligible donor pixels per field. Within each set, exact counts average over the allowed libraries. The 64 additional sets were chosen after the original analysis. They share the same targets. Their spread does not quantify variation across regions. The dashed line is the midpoint of a numerical interval.</p>
<p class="note"><a href="FINDINGS.md">Findings</a> · <a href="METHODS.md">Methods</a> · <a href="SOURCES.md">Data credit</a> · Ran Baixin with OpenAI Codex · CC BY 4.0</p>
<noscript>The controls require local JavaScript. See the linked findings for the values.</noscript></main>
<script>
"use strict";
const records = DATA_HERE;
const el = id => document.getElementById(id);
const signed = (v,n=2) => (v>=0?"+":"−")+Math.abs(v).toFixed(n);
function show(){
  const pair=el("pair").value;
  const data=records[pair+el("k").value];
  const u=Number(el("mix").value)/100;
  const blend=key=>data.parcel[key].map((a,i)=>a*(1-u)+u*data.pixel[key][i]);
  const [b,n,d]=blend("original"), values=blend("lists"), [lo,hi]=blend("bounds");
  const neg=values.filter(x=>x<0).length;
  el("part").textContent=(u*100).toFixed(0)+"%";
  el("mainValue").textContent=signed(d)+" pp";
  el("gaps").textContent=signed(b)+" → "+signed(n)+" pp";
  el("negative").textContent=neg+" of 64";
  el("uniform").textContent=signed(Math.floor(lo*1000)/1000,3)+" to "+signed(Math.ceil(hi*1000)/1000,3);
  const left=45,right=785,top=12,bottom=267,low=-1,high=pair==="hold"?3:5;
  const x=i=>left+i*(right-left)/63, y=z=>bottom-(z-low)*(bottom-top)/(high-low);
  let svg="";
  function line(z,color,width,dash=""){
    svg+='<line x1="'+left+'" x2="'+right+'" y1="'+y(z)+'" y2="'+y(z)+'" stroke="'+color+'" stroke-width="'+width+'" stroke-dasharray="'+dash+'"/>';
  }
  function label(a,b,str){svg+='<text x="'+a+'" y="'+b+'" fill="#425c60" font-family="system-ui" font-size="16" text-anchor="middle">'+str+'</text>';}
  for(let z=low;z<=high;z++){line(z,z===0?"#5b7476":"#d9e2e0",z===0?1.5:1);label(20,y(z)+5,z>0?"+"+z:z);}
  line(d,"#215089",2.7);
  line((lo+hi)/2,"#046954",2.7,"7 5");
  values.forEach((z,i)=>{
    svg+='<circle cx="'+x(i)+'" cy="'+y(z)+'" r="4.7" fill="'+(z<0?"#a2381e":"#112f35")+'" stroke="white" stroke-width="1.2"><title>List '+(i+1)+' · '+signed(z,4)+' pp</title></circle>';
  });
  [1,8,16,24,32,40,48,56,64].forEach(i=>label(x(i-1),bottom+24,i));
  label((left+right)/2,314,"Candidate list number");
  el("plot").innerHTML=svg;
  el("caption").textContent="The 64 additional changes range from "+signed(Math.min(...values),3)+" to "+signed(Math.max(...values),3)+" pp. The vertical scale is fixed within each geographic pair.";
  el("center").textContent="For comparison, always choosing the pixel closest to the center of each donor field gives a change of "+signed(blend("center")[0],3)+" pp.";
}
for(const id of ["mix","pair","k"])el(id).addEventListener("input",show);
show();
</script></html>
'''
if __name__=='__main__':
    assert __debug__
    out=DIR/'comparison.html'
    b=PAGE.replace('DATA_HERE',data()).encode('utf-8')
    if out.exists():
        assert out.read_bytes()==b
    else:
        with out.open('xb') as f:f.write(b)
    print(out.name,len(b))
