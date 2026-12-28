#import "style.typ": *
#show: shell
#let read(p)=csv("../"+p+".csv",row-type:dictionary)
#let shot(x,y,shade:mint)=block(inset:(x:9pt,y:10pt),fill:shade,width:100%)[
  #set par(leading:.36em)
  #text(weight:"bold",size:20pt,x) #linebreak()
  #text(size:10.8pt,fill:slate,y)]
#let val(s,p:3)=fmt(float(s),places:p)
#let asInt(s)=comma(int(s))
#let pm(s)=fmt(float(s),places:0,sign:true)
#let rng(x,y)=pm(x)+" to "+pm(y)
#let ref(p,s)=if draft {text(fill:ocean,s)}else{site(repo+"/blob/"+rev+"/"+p,s)}
#let fixed(s)=if draft {text(fill:ocean,s)}else{site(repo+"/tree/"+rev,s)}
#let emph(vv)=text(weight:"bold",fill:ocean,vv)
#let cover(s) = [
#mark("01   /   "+upper(s),sz:9pt,c:ocean)
#v(10pt)
#block(above:0pt,below:15pt)[
  #set par(leading:.32em)
  #text(size:24pt,weight:"bold",title)]
#text(size:15.2pt,weight:"bold")[Ran Baixin] #h(.6em) #text(size:12.2pt,fill:slate)[#day]
#v(10pt)
]
#let ranges(rows,heads,xmin:-60,xmax:270,digits:2) = {
  let seg(a,b) = layout(size=>{
    let pos(v) = size.width * (v - xmin) / (xmax - xmin)
    let tone = if a>0 {ocean} else if b < 0 {rust} else {sky}
    box(width:size.width,height:20pt,{
      place(left+horizon,rect(width:size.width,height:.8pt,fill:border))
      place(left+horizon,dx:pos(0),rect(width:.7pt,height:20pt,fill:slate))
      place(left+horizon,dx:pos(a),rect(height:5pt,width:pos(b) - pos(a),fill:tone))
      for v in (a,b) {place(left+horizon,dx:pos(v) - 3pt,circle(radius:3pt,fill:tone))}
    })
  })
  table(
    columns:(auto,1fr,auto,auto),stroke:none,align:(left+horizon,left+horizon,right+horizon,right+horizon),
    inset:(x:5pt,y:3pt),fill:(x,y)=>if calc.odd(y){paper},
    ..heads.map(label),
    ..rows.map(t=>(
      text(size:12pt,t.at(0)),seg(t.at(1),t.at(2)),
      text(size:11.3pt,weight:"bold",signed(t.at(1),d:digits)),
      text(size:11.3pt,signed(t.at(2),d:digits))
    )).flatten()
  )
}


#let sets=("main","hold")
#let modalities=("optical","radar")
#let where=(main:"First",hold:"Check")
#let what=(optical:"optical",radar:"radar")
#let scenarios=sets.map(s=>modalities.map(m=>(s,m,where.at(s)+" "+what.at(m)))).flatten().chunks(3)
#let fd(s,k)=read("fields/results/"+s+"/"+k)
#let sa(s,k)=read("sampling/results/"+s+"-"+k)
#let fref(s,k,body)=ref("fields/results/"+s+"/"+k+".csv",body)
#let sref(s,k,body)=ref("sampling/results/"+s+"-"+k+".csv",body)
#let evidence(k)= [#fref("main",k,[First pair]) · #fref("hold",k,[Check pair])]
#let counts(k)= [#sref("main",k,[First pair]) · #sref("hold",k,[Check pair])]
#let only(rows,test)={
  let subset=rows.filter(test)
  assert(subset.len()==1)
  subset.first()
}
#let p(v,n:2)=signed(float(v),d:n)
#let probability(v)=percent(float(v),digits:2)
#let quiet(body)=block(above:6pt,below:6pt)[
  #set text(size:11.1pt,fill:slate)
  #set par(leading:.395em)
  #body
]
#let srcurl="10.5281/zenodo.5735646"
#let license=site("https://creativecommons.org/licenses/by/4.0/","CC BY 4.0")
#let pastis=cite(srcurl,[PASTIS-R])
#let estimates(s,m,model:"eight",n:"2",design:"pool",unit:"parcel",scope:"all")=only(fd(s,"summary"),r=>
  r.mode==m and r.policy==model and r.k==n and r.design==design and r.weight==unit and r.targets==scope)
#let uniform(s,m,unit:"parcel",scope:"all")=only(fd(s,"uniform_summary"),r=>
  r.mode==m and r.k=="2" and r.weight==unit and r.targets==scope)
#let audit(s,overlap:"actual")=only(sa(s,"sampling"),r=>r.sensor=="optical" and r.scope=="narrow" and
  r.budget=="4" and r.scheme=="fixed" and r.overlap==overlap)
#let tag(t)=text(font:mono,size:9.8pt,fill:ocean,t)
#let band(r)={
   let lo=calc.floor(float(r.change_lo)*1000)/1000
   let hi=calc.ceil(float(r.change_hi)*1000)/1000
   signed(lo)+" to "+signed(hi)
}
#let dots(rows,heads,xmin:-5,xmax:15,n:2)={
  let seg(a,b)=layout(size=>{
    let pos(x)=size.width*(x - xmin)/(xmax - xmin)
    assert(xmin < a and a < xmax and xmin < b and b < xmax)
    box(width:size.width,height:15pt,{
      place(left+horizon,rect(width:size.width,height:.55pt,fill:border))
      place(left+horizon,dx:pos(0),rect(width:.6pt,height:14pt,fill:slate))
      place(left+horizon,dx:pos(calc.min(a,b)),rect(width:calc.abs(pos(a)-pos(b)),height:1.65pt,fill:slate))
      place(left+horizon,dx:pos(a)-3pt,circle(radius:3pt,fill:ocean))
      place(left+horizon,dx:pos(b)-3pt,rect(width:6pt,height:6pt,fill:rust))
    })
  })
  table(columns:(auto,1fr,auto,auto),stroke:none,inset:(x:5pt,y:4pt),
    align:(left+horizon,left+horizon,right+horizon,right+horizon),fill:(x,y)=>if calc.odd(y){paper},
    ..heads.map(label),
    ..rows.map(row=>{
      let a=float(row.at(1))
      let b=float(row.at(2))
      (text(size:11.7pt,row.first()),seg(a,b),text(fill:ocean,size:11.7pt,signed(a,d:n)),text(fill:rust,size:11.7pt,signed(b,d:n)))
    }).flatten())
}

#cover("Earth observation   ·   Technical report")
#lead[On the same fields, a classifier’s apparent advantage can depend on where its reference pixels come from, which test pixels count and how the audit links its draws.]

We tested meadow against soft winter wheat on 160 selected French fields. Each classifier in the main comparison stored four labeled pixels. When we narrowed the local region from a tile to one sampled patch, the average advantage of using local references increased on both pairs of tiles. Each field received equal weight.

#grid(columns:(1fr,1fr),gutter:9pt,
  shot(p(estimates("main","optical").change)+" points",[First pair, optical imagery]),
  shot(p(estimates("hold","optical").change)+" points",[Geographic check, optical imagery]))
#quiet[Increase in local accuracy relative to the outside classifier, in percentage points. The radar increases were +1.18 and +1.52 points. These are expectations over training libraries.]

#note([A different result for fixed predictions.],[When we held the four references fixed for each comparison, giving pixels equal weight instead of fields reversed all four rankings on the first pair. None reversed on the geographic check.])

Even a known average can leave large uncertainty about an audit. For the first narrow optical comparison, independent random samples of four pixels per field give a 7.84% chance that local loses. Keeping each pixel’s chance of review fixed but allowing dependent choices gives a sharp range from 0% to 92.87%.

#tab(("Guide to the two experiments","Pages"),(
  ("Fields, images and geographic boundaries","2–4"),
  ("Random training libraries with all test pixels scored","5–9"),
  ("Fixed predictions with different test weights and samples","10–14"),
  ("Attainable probabilities and limits on variation","15–19"),
  ("Evidence, related work and credit","20–21")
),pad:2.1pt)
#sep()
#small[Independent research by Ran Baixin with assistance from OpenAI Codex (GPT-6). This report has not undergone peer review. The results concern the selected fields and retrospective comparisons. No production crop map was evaluated.

#fixed([Source revision]) #h(1em) #if draft {[Research copy]}else{cite(doi,"DOI "+doi)} #h(1em) #license]

#start("02","Population","Which fields were eligible?")
#lead[The #pastis archive supplies paired satellite time series and seasonal crop labels for France. We use two classes that support the same field quotas in every tile and every supplied fold.]

#let support=fd("main","support")
#tab(("Pair","Tile","Patches","Eligible patches","Counts in five folds"),support.map(r=>(
  where.at(r.split),upper(r.tile),r.patches,r.eligible,r.per_fold.split(" ").join("  /  ")
)),lefts:(0,1),widths:(auto,auto,1fr,auto,auto),pad:3.8pt)
#quiet[Each eligible 128 by 128 patch has at least four usable fields of each class. We screened all 2,433 patches at 10 m resolution. The five supplied folds guide coverage. This is a separate comparison from the original benchmark. #fref("main","support",[Eligibility counts])]

#sub[Preventing fragments from crossing the split]
Count a nonzero parcel identifier once per patch to obtain 149,534 fragments. There are 148,510 distinct identifiers. The 1,024 repeated identifiers each occur twice within one tile. Of these, 328 have no crop fragment and 696 have one. We exclude every repeated identifier, every field touching a patch edge, fields with inconsistent labels and fields smaller than eight pixels.

The project description reports 124,422 parcels. We could not reconcile that number with the metadata sum of 152,397 or the 85,951 distinct identifiers carrying a crop label. We use verified masks and selected field counts throughout. #ref("fields/results/identity.csv",[Archive counts])

#sub[Twenty patches, chosen before comparing classifiers]
Within each tile begin with the least supported fold. Take one patch per fold, each time maximizing the distance to the nearest earlier choice in that tile. Use fixed hash ranks for the first pick, ties and the four fields per class. A single eligible patch in one fold fixes the starting point for T31TFJ.

#small[We use the first class layer for labels 1 and 2. Background and void are ineligible. The first pair has 12,594 test pixels, with 24–819 per field. The check pair has 18,447, with 29–1,125 per field. #evidence("sizes")]

#note([What the sample represents.],[Each pair has ten patches and 80 fields, half in each class. The panels are deliberately balanced and spatially separated. Their class proportions and error rates do not estimate national quantities.],warm:true)

#start("03","Measurements","Two pairs of tiles and two calendars")
#lead[The first pair shares every acquisition date used here. The other two tiles provide a geographic check with slightly different calendars. No reference field crosses between pairs.]
#let dates=fd("main","calendar")+fd("hold","calendar")
#let calendar(t,m)=only(dates,r=>r.tile==t and r.sensor==m).dates.split(" ").map(s=>s.slice(4,6)+"/"+s.slice(6,8)).join("   ")
#tab(("Tile","Optical · month/day","Radar · month/day"),support.map(r=>(
   upper(r.tile),calendar(r.tile,"optical"),calendar(r.tile,"radar")
)),font:10.5pt,pad:4pt)
#quiet[All dates fall in 2018. The largest offset between corresponding dates in the second pair is four days. For both sensors in each pair the latest first date precedes the earliest last date. #evidence("calendar")]

#sub[What the classifier sees]
For optical imagery we concatenate ten Sentinel-2 bands from each of the first three observations. For radar we use VV and VH from each of the first four descending Sentinel-1 passes. The resulting vectors have 30 and eight entries. Each sensor is evaluated separately. We exclude the radar ratio channel. We use no channel standardization, manual cloud screening or geographic features.

For every test pixel, choose the class of the nearest reference pixel by squared Euclidean distance. Optical values are integers. Multiplying the released half-precision radar values by a common power of two permits exact integer comparisons and preserves distance order. Our calculations check the accumulation range. #ref("fields/FORMAT.md",[Numeric conventions])

#sub[How far apart are the selected patches?]
Enclose each footprint in a disk centered at the mean of its corners. Subtract the two radii from the projected distance between centers. In the metadata projection (EPSG 2154), all 190 bounds exceed 41.5 km. Bounds between tiles within a pair exceed 429.7 km and 414.8 km, respectively. #fref("main","geometry",[Separation checks])

#note([Limits to interpretation.],[Fields inside one patch can still be close. Only one early season is observed. The seasonal crop label may have been unavailable at acquisition time. These results cannot establish forecasting accuracy or a causal sensor effect.])


#start("04","Design","The same test field under two boundaries")
#lead[Remove one field completely. Keep every pixel of that field for scoring. The remaining 79 fields belong to three disjoint sets, which determine where each classifier can look for references.]
#let bank(name,body,tone)=block(fill:tone,width:100%,inset:(x:8pt,y:7.5pt))[
   #set text(size:12pt)
   #set par(leading:.36em)
   *#name* #linebreak()
   #body
]
#let pairrow(local,outside)=grid(columns:(1fr,1fr),gutter:7pt,
    bank([Local],[#local],mint),bank([Outside],[#outside],sand))
#grid(columns:(1fr,1fr,1fr),gutter:7pt,
  bank([A   ·   7 fields],[Home patch, excluding the test field],paper),
  bank([B   ·   32 fields],[Four other patches of the home tile],paper),
  bank([C   ·   40 fields],[Five patches of the other tile],paper))
#v(4pt)
#mark([BROAD BOUNDARY   /   TILE])
#pairrow([A + B   ·   39 fields],[C   ·   40 fields])
#v(4pt)
#mark([NARROW BOUNDARY   /   PATCH])
#pairrow([A   ·   7 fields],[B + C   ·   72 fields])
#quiet[Every site comparison uses the same rule from the perspective of the held field. The change moves the 32 fields in B across the boundary. The classifier never receives a tile or patch identifier. Holding storage fixed need not hold annotation or acquisition costs fixed.]

#sub[What is averaged?]
Within each bank, independently for each class, choose two distinct fields uniformly without replacement. Draw one pixel from each chosen field’s eight fixed candidates, picked in advance by a hash ordering. Charge half an error for ties between classes at the nearest distance. Average over every possible four-pixel library and over every test pixel in the field. Give the 80 fields equal weight.

Let $R(X)$ be this mean error for bank $X$ as a percent. Juxtaposition denotes union. The local advantage is outside error minus local error, in percentage points. The change on narrowing the boundary is
$ Delta = underbrace(R(B C)-R(A),"narrow advantage") - underbrace((R(C)-R(A B)),"broad advantage"). $

#note([Two ways to move the gap.],[A gain of $R(A B)-R(A)$ comes from restricting the local bank. A change of $R(B C)-R(C)$ comes from expanding the outside bank. A positive change in the gap does not require the outside classifier to get worse.])

#start("05","Random references","Both classifiers improve on average")
#lead[The local advantage increased in both pairs and for both sensors. The smaller local bank gained more from the change than the expanded outside bank did.]
#dots(scenarios.map(((s,m,t))=>{
  let a=estimates(s,m)
  (t,a.broad,a.narrow)
}),("Equal fields","Local advantage, points","Broad ●","Narrow ■"),xmin:-.5,xmax:15)
#quiet[Circles give the advantage at the tile boundary. Squares give the advantage at the patch boundary. Each segment links the two results on the same test pixels. #evidence("summary")]

#tab(("Pair and sensor","Local gain","Outside change","Gap change"),scenarios.map(((s,m,t))=>{
  let z=estimates(s,m)
  (t,p(z.local_part),p(z.outside_part),p(z.change))
}),pad:3.8pt)
#quiet[Percentage points. A negative outside change means that classifier improves. The two contributions add to the gap change before rounding.]

#sub[The two directions can disagree]
#tab(("Test tile","Optical broad","Optical narrow","Radar broad","Radar narrow"),support.map(r=>{
  let target=if r.tile in ("t31tfj","t30uxv") {"tile0"}else{"tile1"}
  let a=estimates(r.split,"optical",scope:target)
  let b=estimates(r.split,"radar",scope:target)
  (upper(r.tile),p(a.broad),p(a.narrow),p(b.broad),p(b.narrow))
}),pad:3pt,font:9.65pt)
Broad optical comparisons on the two tiles of the first pair have opposite signs. On the check pair the radar gap narrows by 0.26 points in T30UXV. It widens by 3.30 in T31TFM, where the local classifier goes from losing to winning.

#small[*Check radar in detail.* The local error falls from 42.52% to 40.36%. Outside error also falls, from 44.25% to 43.61%. The advantage rises from 1.73 to 3.25 points because local gains more.]

#note([Changing the scoring population.],[Omitting any single patch from scoring leaves all four pooled changes positive. The smallest remaining radar increases are 0.50 and 0.76 points. We keep the donor libraries for the retained fields unchanged.])
#quiet[The two directions share fields as inputs to different roles. These are descriptive comparisons. The delete-one results measure sensitivity to the test composition. #evidence("omit")]

#start("06","Target weights","The check radar result changes sign")
#lead[Equal field weights ask about the average pixel accuracy of a field. Equal pixel weights ask about the retained area on the grid. Neither score assigns a single predicted label to a whole field.]
#tab(("Change in points","Equal fields","Balanced classes","Equal pixels"),scenarios.map(((s,m,t))=>{
   let z=only(fd(s,"weights"),r=>r.mode==m and r.k=="2" and r.policy=="eight")
   (t,p(z.parcel),p(z.class_pixel),p(z.pixel))
}),highlight:(3,),pad:4pt)
#quiet[Each class receives half of the mass in the middle column and pixels are equal within class. No prediction changed. The last row is the only one with a different direction under pixel weighting. #evidence("weights")]

#sub[Where the sign change occurs]
#let radar=only(fd("hold","weights"),r=>r.mode=="radar" and r.policy=="eight" and r.k=="2")
#tab(("Scoring rule on the check pair","Gap change"),(
   ("Equal weight on each of 80 fields",p(radar.parcel,n:3)),
   ("Equal patch and class cells, pixels equal within cells",p(radar.cell_pixel,n:3)),
   ("Equal classes, patch weights proportional to class pixels",p(radar.class_pixel,n:3)),
   ("Equal pixels everywhere",p(radar.pixel,n:3))
),pad:3.2pt,highlight:(2,))
Allowing patches to take their actual shares inside each class is enough to move the result below zero. If we change class shares first and hold patches equal, the intermediate result is +0.365 points. The contributions depend on the order.

The five largest fields hold 24.86% of the 18,447 check pixels. They have just 6.25% of field mass. Writing $F$ and $P$ for the two gap changes, $(1-u)F+u P$ reaches zero at $u=F/(F-P)$, a pixel coefficient of #val(radar.mix_pct,p:2)%. All fields remain in the calculation.

#note([A narrower gap with local still ahead.],[For equal pixels, local error falls by 0.905 points while outside error falls by 1.571. The local lead shrinks from +3.268 to +2.602. A change in the sign of the gap change need not switch the winning classifier.],warm:true)
#small[Class ties can move the change by less than 0.00011 points here. Every single-field deletion leaves it negative, from −1.007 to −0.029. Two of ten patch deletions turn it positive at +0.063 and +1.089 points. #fref("hold","sizes",[Sizes]) · #fref("hold","targets",[Patch checks])]

#start("07","Controls","What if the label budget or dates change?")
#lead[Every comparison below holds out the same test fields. One field per class halves storage. A separate control limits the library to a single donor patch. The last two controls change which dates enter the distance.]
#let arms=(("Base comparison","2","pool",""),("One field per class","1","pool",""),
   ("One patch first","2","one_patch",""),("Last date on both sides","2","pool","_same"),
   ("First donor, last test","2","pool","_lag"))
#tab(("Equal-field change","Optical 1","Optical 2","Radar 1","Radar 2"),arms.map(a=>{
   (a.first(),)+(("main","optical"),("hold","optical"),("main","radar"),("hold","radar")).map(((s,m))=>
      p(estimates(s,m+a.last(),n:a.at(1),design:a.at(2)).change))
}),highlight:(4,),font:9.8pt,pad:4pt)
#quiet[Changes in the advantage of local classification in percentage points. Columns 1 and 2 refer to the first and check pairs, respectively. #evidence("summary")]

#sub[How often do all four references come from one patch?]
#tab(("Bank","Patches","Field sets","In one patch","Share"),("A","AB","C","BC").map(x=>{
   let r=only(fd("main","coverage"),r=>r.bank==x and r.k=="2")
   (x,r.patches,asInt(r.field_sets),asInt(r.one_patch_sets),val(r.same_patch_pct)+"%")
}),pad:3.2pt)
#quiet[Every field set takes two fields per class. The home patch has three eligible fields of one class and four of the other. For A there are $binom(3,2) binom(4,2)=18$ possible sets. #fref("main","coverage",[Counts for both budgets])]

Picking one patch uniformly before drawing fields removes this difference in coverage. It gives less weight to well-supplied patches than conditioning the pooled draw on co-location would. All four changes shrink but remain positive. In contrast, the radar change for the check pair with equal pixels remains negative at −0.677 points under the one-patch rule. With just one field per class in the pooled draw it is −0.182.

#note([A timing counterexample.],[On the first radar pair, using the earliest reference date against the last test date changes the advantage from +0.308 to −0.523 points as we narrow the boundary. The effect has the opposite sign on the check pair.],warm:true)
#small[First and last refer to the included dates on page 3. These controls can change both the distances and the frequency of ties. The later test pixels stay the same when comparing the last two rows. All comparisons still assume labeled reference pixels.]


#start("08","Counting","Averaging over the reference choices")
#lead[The narrow outside bank offers 396,900 sets of four fields. With eight candidate pixels per field, these give 1,625,702,400 possible libraries for each test field. We can integrate the losses without fitting each library in turn.]

#sub[Follow the nearest distance for each class]
Fix one test pixel. Give each candidate reference unit mass, for total $M=8$ per field. In each class let $s_i(t)$ be the remaining mass in field $i$ at distances strictly above $t$. The mass of draws with class minimum distance greater than $t$ is
$ E_1(t) = sum_i s_i(t), quad E_2(t) = sum_(i < j) s_i(t) s_j(t), $
for one and two fields per class, respectively. The second expression excludes selecting the same field twice. Its initial value for $m$ fields is $binom(m,2) M^2$.

Process all events at the same distance together. Let $L_w,L_c$ be the drops in $E_k$ for the wrong and correct classes and let $T_c$ be the remaining correct mass. The addition to twice the error mass is
$ L_w (2T_c + L_c). $
A strictly nearer incorrect reference costs one. The tied part costs half. Divide the sum by twice the product of the initial class masses. Average first over pixels of the target field, then over fields using the desired weights.

#small[The reverse calculation builds completed draws from the farthest end, counting strict and weak inequalities separately. The two implementations agree on 115,200 loss and tie integers across both panels. #ref("fields/METHODS.md",[Counting method]) · #evidence("counts")]

#sub[When every donor pixel is eligible]
For a field of $n$ pixels, allocate $M=2^23$ integer units as equally as possible. The first $r=M mod n$ pixels in row order receive one extra unit. Total variation from the uniform distribution is $r(n-r)/(n M)$. Weight this bound by each field’s chance of inclusion. Sum over the bank to bound the chance of any mismatch under a coupling.

#note([From one error to a change.],[Each error lies between zero and one. Average the bounds using the scoring weights, then add the four bank bounds. This controls discretization in the next comparison. It carries no confidence level for other regions.])

#start("09","Sensitivity","A candidate list can decide the sign")
#lead[For radar on the check pair, keeping the spatially central donor pixel in each field gives a +3.063 point change with equal pixel weights. That result prompted a calculation over every eligible donor pixel.]
#tab(("All donors eligible","Equal fields","Equal pixels"),scenarios.map(((s,m,t))=>(
   t,band(uniform(s,m)),band(uniform(s,m,unit:"pixel"))
)),pad:3.8pt,highlight:(3,))
#quiet[Bounds on gap changes in percentage points, rounded outward to three decimals. Only one pixel per chosen field enters a library. Each line uses both tiles and all 80 fields in that pair. #evidence("uniform_summary")]

With every donor pixel eligible, local gains more than outside in all four comparisons under either weighting. For check radar with equal pixels, dropping one field at a time keeps the change positive. One of the ten patch deletions gives −0.018 to −0.002 points.

#small[The three check radar changes under pixel weighting are −0.667 points with eight initial candidates, +3.063 with the center and about +0.604 with all eligible. The comparison changes only the possible donor pixels and their probabilities.]

#sub[Sixty-four more sets of eight candidates]
#let more=sets.map(s=>("parcel","pixel").map(w=>{
  let r=only(fd(s,"panel_summary"),z=>z.k=="2" and z.weight==w)
  (where.at(s)+" "+if w=="pixel" {"pixels"} else {"fields"},r.minimum,r.maximum,r.median,r.negative)
})).flatten().chunks(5)
#tab(("Radar","Minimum","Median","Maximum","Negative"),more.map(t=>(
  t.first(),p(t.at(1),n:3),p(t.at(3),n:3),p(t.at(2),n:3),t.at(4)+" / 64"
)),pad:3.6pt,highlight:(3,))
#quiet[Exact average over the four references for each candidate list. The original list is excluded here. The additional lists are deterministic hash rankings without spectral screening. #evidence("panel_summary")]

#note([Why these answers can differ.],[Uniformly resample eight candidates in a field and then one of those eight. Each pixel has probability $(8/n)(1/8)=1/n$. If fields are independent, averaging over the lists reproduces the uniform rule. A particular fixed list can give the opposite sign.],warm:true)

#small[On the check pair, equalizing classes and weighting pixels within class still gives ten negative changes in the 64 extra radar lists. The lists reuse every test field and image. They are sensitivity checks within a finite study.]

#start("10","Fixed predictions","A second experiment with the same fields")
#lead[Now freeze both classifiers. In each bank, take the two lowest ranked field hashes per class and store one pixel nearest each chosen field’s spatial centroid. Break class ties toward meadow.]

#let jobs=(("optical","narrow","Optical, patch"),("optical","broad","Optical, tile"),
  ("radar","narrow","Radar, patch"),("radar","broad","Radar, tile"))
#let record(s,m,scope)=only(sa(s,"panels"),r=>r.sensor==m and r.scope==scope)
#let panelplot(s)=dots(jobs.map(((m,x,t))=>{
  let r=record(s,m,x)
  (t,r.field_pp,r.area_pp)
}),("Boundary","Local advantage, points","Field ●","Pixel ■"),xmin:-6.5,xmax:14,n:3)
#sub[First pair   ·   12,594 test pixels]
#panelplot("main")
#sub[Geographic check   ·   18,447 test pixels]
#panelplot("hold")
#quiet[Circles give equal weight to fields and squares equal weight to pixels. Negative values favor the outside classifier. The first pair’s broad radar difference is just five net pixels out of 12,594. #counts("panels")]

The narrow optical comparison illustrates the difference. Counting all pixels equally, local makes 4,421 errors on the first pair and outside makes 4,019. On the check pair local makes 5,610 errors and outside makes 7,100.

#note([The sign reversal fails to repeat.],[All four comparisons on the first pair switch winners under pixel weights. No comparison on the check pair switches. The geographic check limits what we can infer from the first pair.],warm:true)

#small[Each line compares two scoring rules at one boundary. Pages 5–9 measured the *change between boundaries*, averaging over training draws. Their spatial-center control also drew fields at random. The fixed predictions used from here on have no training randomness.]

#start("11","Composition","Why larger fields can favor either side")
#lead[For the first pair’s narrow optical comparison, local alone classifies 1,987 pixels correctly and outside alone classifies 2,389. The net of −402 favors outside by 3.192 points. Equal field weights give local a 2.684 point advantage.]

Let a pixel contribute $+1$ for a local-only success, $-1$ for an outside-only success, and zero for agreement. Field $i$ has counts $g_i,b_i,c_i$ of the three types and size $n_i$. Its rate is $mu_i=(g_i-b_i)/n_i$. Equal fields average these rates. Pixel weighting instead gives mass $n_i / sum_j n_j$ to the field.

#sub[Four choices of weights along a fixed tree]
Move from tile to patch to class to field. At each level assign children equal shares, or shares proportional to their pixel counts. Evaluate all 16 combinations. Starting from equal shares everywhere, switch each level once. Average each level’s contribution over all 24 orders. The ranges give its smallest and largest contribution across those orders.

#let tiers=(("tile","Between tiles"),("patch","Between patches"),("class","Between classes"),("field","Between fields"))
#let contribution(s,k)=only(sa(s,"attribution"),r=>r.sensor=="optical" and r.scope=="narrow" and r.level==k)
#tab(("Weight change","First","Range","Check","Range"),tiers.map(((k,t))=>{
    (t,)+sets.map(s=>{
      let a=contribution(s,k)
      (p(a.average_pp),p(a.min_pp)+" to "+p(a.max_pp))
    }).flatten()
}),pad:4pt,font:9.9pt)
#quiet[Contributions in points to the change from field weights to pixel weights. They sum to −5.88 on the first pair and +5.17 on the check pair. The order ranges are descriptive. #counts("attribution")]

Start from +2.684 points in the first comparison. Changing only the weighting of sibling fields brings the score to +6.932. Changing only the patch weights brings it to −2.215. Changing only class shares brings it to −1.450. These one-step changes can reinforce or offset changes elsewhere in the tree. #sref("main","weights",[All 16 combinations]) 

#note([Why size alone misleads.],[Giving larger fields greater influence *within the same patch and class* favored local in every order on the first pair. The change in patch and class shares more than offset this. On the check pair the class contribution went the other way in every order.])

#small[The levels are nested. The class change compares shares inside each patch. Changing the hierarchy gives a different attribution. These order averages use #site("https://www.rand.org/pubs/papers/P295.html",[Shapley’s marginal contribution formula]).]


#start("12","Quotas","Moving slots can reverse the mean")
#lead[Suppose the audit can score 320 distinct test pixels and must visit all 80 fields. Each sampled pixel scores both predictions. We focus on the optical comparison at the patch boundary.]

Choose $q_i$ pixels in field $i$, each with inclusion probability $q_i/n_i$. Let $S$ be the sum of their signed scores across fields and $Q=sum_i q_i$. The expected local advantage in points is
$ EE[100 S/Q] = (100/Q) sum_i q_i mu_i . $
No inverse probability correction is applied. Changing field quotas can change the mean. Dependence between the selections at these fixed quotas cannot change it.

#sub[Allocations using only field counts]
#let plans=(("fixed","Four per field"),("patch_class","Each patch and class"),("class","Each class"),("pooled","Entire pair"))
#tab(("Allocate within","First moved","Mean","Check moved","Mean"),plans.map(((k,t))=>{
  (t,)+sets.map(s=>{
    let q=only(sa(s,"quotas"),r=>r.budget=="4" and r.scheme==k and r.sensor=="optical" and r.scope=="narrow")
    (q.slots_moved,p(q.expected_pp,n:3))
  }).flatten()
}),pad:4pt,highlight:(3,))
#quiet[Reserve one slot per field, then allocate the remainder in proportion to unused capacity within each stratum. Give leftover units to the largest fractional remainders. A unit transferred from one field to another counts once. #counts("quotas")]

#sub[How few moves could reverse the sign?]
If the field rates are known, removing a slot from a high-rate field and adding it to a low-rate field reduces the expected total by the rate difference. Sort the removable slots and destinations oppositely within a stratum, keeping only positive improvements. A field cannot occur on both sides of this positive prefix because the gaps decrease. Merge all strata and stop once the initial margin is strictly exceeded.

#note([The count-based rule and the worst case differ.],[Preserving each patch and class total, the first pair needs six well-chosen moves. Five leave a +0.148 point advantage and six give −0.345. The check pair needs nine. Allowing moves across all fields reduces both minima to five.],warm:true)
#quiet[These are feasible extremes with access to the outcomes. They do not predict how an audit planned before scoring would behave. #counts("moves")]

#start("13","Paired sampling","What separate error rates leave out")
#lead[Take four distinct pixels uniformly in every field, independently across fields. The local classifier loses when $S < 0$. Its expected downside is $100 EE[max(-S,0)] / Q$ points, counting zero for a tie or a win.]

A field supplies $u$ positive and $v$ negative scores with probability
$ binom(g_i,u) binom(b_i,v) binom(c_i,q_i-u-v) \/ binom(n_i,q_i) . $
Group equal values of $u-v$ and convolve the 80 field distributions. In the first narrow optical comparison, the resulting win, tie and loss probabilities are 89.62%, 2.54% and 7.84%. On the check pair they are 89.13%, 2.39% and 8.48%.

#sub[The same totals can hide different overlaps]
With $a$ local and $b$ outside errors among $n$ pixels, both predictors can be wrong together on any integer count $w$ from $max(0,a+b-n)$ to $min(a,b)$. The positive and negative counts are $b-w$ and $a-w$. The difference stays fixed.

#let overlaps=(("least","Smallest"),("actual","Observed"),("most","Largest"))
#tab(("Overlap","First count","Loss","Downside","Check count","Loss","Downside"),
  overlaps.map(((k,t))=>(t,)+sets.map(s=>{
     let z=audit(s,overlap:k)
     (asInt(z.both_wrong),probability(z.independent_loss),val(z.mean_negative_pp))
  }).flatten()),font:9.6pt,pad:4pt,highlight:(1,))
#quiet[First pair in the left three columns, check pair in the right three. Each endpoint fixes the two error counts separately in every field and varies their overlap. Downside is in points. #counts("sampling")]

On the first pair the observed intersection of 2,032 errors accounts for both models’ failures on those pixels. With these fixed error totals, the loss probability under independent sampling changes by 2.83 percentage points between the two overlap extremes. On the check pair it changes by 7.86 points.

#note([What is monotone?],[Reducing overlap by one turns two agreements into a +1 and a −1. Randomly swap the two positions with a fair coin. This preserves uniform sampling and preserves the old score in conditional expectation. Jensen’s inequality therefore gives weakly larger expected downside.])

#small[Loss probability can behave differently. Among five pixels let the error counts be two and three. Draw two uniformly. As overlap falls from two to one to zero, loss probability moves from 0 to 1/5 to 1/10. Expected downside on the unscaled total moves from 0 to 1/5 to 1/5. #sref("overlap","example",[Enumeration])]

#start("14","Dependence","The same chances for each pixel")
#lead[Keep the complete uniform distribution of four-pixel subsets within every field. Allow the draws to depend on each other inside a block and require independence between blocks.]

#sub[An attainable upper bound for expected downside]
Use one uniform number per block. In each field take that quantile of the distribution of its signed total. Then choose uniformly from subsets producing that total. This aligns high scores with high scores while preserving each field’s entire sample law.

The #cite("10.2143/AST.32.1.1015",[comonotonicity result]) makes this alignment maximal for the expected value of any convex function of the block sum. Conditioning on all other blocks preserves convexity. Thus we can apply the construction to each block in turn.

#let grouping=(("field","Fields"),("patch_class","Patch and class"),("patch","Patches"),("tile","Tiles"),("all","Entire pair"))
#tab(("Blocks","Number","First downside","Loss","Check downside","Loss"),grouping.map(((k,t))=>{
   let rows=sets.map(s=>only(sa(s,"blocks"),r=>r.sensor=="optical" and r.scope=="narrow"
       and r.scheme=="fixed" and r.budget=="4" and r.block==k))
   (t,rows.first().blocks)+rows.map(z=>(val(z.max_negative_pp),probability(z.aligned_loss))).flatten()
}),font:9.6pt,pad:3.4pt,highlight:(4,))
#quiet[Downside is in points. Each loss probability is attained by the aligned design. A strict loss indicator is generally nonconvex, so those probabilities need not be maximal. #counts("blocks")]

#sub[Keep only the individual chances and field quotas]
Relax the within-field law. Each pixel must still have chance $4/n_i$ of selection, and every realization must contain exactly four distinct pixels per field. The sharpest possible upper bound on expected downside rises to 8.316 and 9.051 points, respectively. The mean remains +2.684 and +2.910 points.

#grid(columns:(1fr,1fr),gutter:10pt,..sets.map(s=>shot("0% to "+probability(audit(s).max_loss),
  [#where.at(s) pair · attainable loss probability],shade:sand)))
#quiet[Each endpoint can be attained by a design with full knowledge of the paired outcomes. A design maximizing downside can differ from one maximizing the chance of a loss. These are sensitivity limits for a specified frame of test pixels. Spatial clustering of errors alone cannot imply such coordination of the draws.]


#start("15","Event probabilities","How large can a tail event be?")
#lead[For an integer threshold $t$, we seek the largest attainable probability of $S >= t$ under fixed field quotas and individual inclusion chances. Reversing every sign and setting $t=1$ gives the largest chance of strict loss.]

Suppose an event $E$ has probability $p$. In a field of $n$ pixels choose $q$ distinct pixels, each with chance $pi=q/n$. Write $z_j$ for the probability that pixel $j$ is selected and $E$ occurs. The two conditional populations impose
$ max(0,pi+p-1) <= z_j <= min(pi,p), quad sum_j z_j = p q. $
These conditions suffice if there is no restriction on the realized score. Divide $z$ by $p$ for one conditional law and $pi-z$ by $1-p$ for the other, omitting zero-mass cases. Each vector in the unit box with integer sum $q$ is a mixture of size-$q$ subsets. A vertex cannot have two fractional entries since they can move oppositely, and cannot have just one.

#sub[One change of slope per cumulative count]
Let $K$ count selected pixels among the $m$ highest scores in this field. Then $h=max(0,q+m-n) <= K <= r=min(m,q)$ and $EE K=m q/n$. So the greatest possible value of $EE[K bold(1)_E]$ is
$ U_m (p) = min(r p, m q / n - h (1-p)). $
The first term caps the count on the event. The second reserves the minimum required off the event. To attain the bound start every pixel at its lower mass and fill toward the upper mass in score order. For the first $m$ pixels this gives the smaller of their combined upper masses and the quota mass left after reserving all other lower masses. Expanding yields the formula.

Use both the positive and nonnegative sets. These are nested, so the same filling order attains both maxima. With a field subscript on $U$, the maximal signed contribution $EE[S bold(1)_E]$ is
$ B(p)=sum_i (U_(i,g_i) (p)+U_(i,n_i-b_i) (p)-p q_i). $

#note([A first necessary test.],[For $S >= t$ on the event we need $B(p) >= t p$. A total can skip an integer when a −1 is replaced by a +1. The next page supplies the additional feasibility condition.])

#start("16","Integer feasibility","A two-state test for missing scores")
#lead[Let $x_j$ be proposed inclusion probabilities on a particular event, summing to the quota in every field. They may vary within a field. Write $d$ for the resulting mean total.]

For a set $D$ of fields, form $J_D$ from the neutral pixels inside $D$ and the nonneutral pixels outside. Write $q(D)$ for the sum of quotas inside $D$. Among subsets $F$ of $J_D$ with $t+q(D)+abs(F)$ odd, minimize
$ sum_(j in J_D without F) x_j + sum_(j in F)(1-x_j) $
over both $D$ and $F$. Call this minimum $phi_t (x)$. It depends only on the parity of $t$.

#note([Support criterion.],[There exists a joint design with probabilities $x_j$ and $S >= t$ in every draw if and only if both $d-t >= 0$ and $d-t+phi_t (x) >= 1$.])

If the selected set is $Y$, then $S$ has the parity of $q(D)+abs(Y inter J_D)$. Let $L$ count positions where $Y inter J_D$ and $F$ differ. Thus $S-t+L$ is odd. If $S >= t$ this integer is at least one. Taking expectations proves necessity. The same reasoning with $abs(S-t)$ gives $EE abs(S-t) >= 1-phi_t (x)$ without any support requirement.

#small[Take one field with scores $+1,-1$, selecting one pixel with equal chances. The mean is zero but a nonnegative score cannot be assured. With the field in $D$ and $F$ empty, $phi_0=0$. The exact chance of a nonnegative score is one half.]

#sub[Apply the criterion to an event of mass p]
Use the maximizing $z$ from page 15, distributing any partly filled score type equally within a field. For $p>0$ take $x=z/p$ and $d=B(p)/p$. The largest feasible $p$ solves
$ B(p) >= t p, quad B(p)+p phi_t (z/p) >= (t+1)p. $
Here $p=0$ is always feasible. To see why this one vector suffices, transfer mass from a lower score to a higher one in the same field. For a one-step improvement only one changed pixel can belong to any $J_D$. For two steps both can. The scaled mismatch cost therefore cannot fall by more than the score gain. Averaging permutations within a score type preserves these inequalities.

#small[Because the success event can be thinned by a coin, feasibility is monotone in its requested mass. The complement needs only the box and quota constraints. Sufficiency follows from the construction on page 17. #ref("sampling/THEOREM.md",[Proof with all boundary cases])]

#start("17","Proof","From inclusion rates to actual subsets")
#lead[The support criterion reduces to a capacitated matching problem. The graph below explains why no further integer conditions are needed.]

Use the unit-edge-capacity matching hull in #site("https://www.lancaster.ac.uk/staff/letchfoa/articles/2008-bmatching.pdf#page=1",[Letchford and Theis, equation 4]). Give vertex $v$ integer capacity $b_v$. A fractional matching with edge values $u_e$ in the unit interval is a mixture of integral ones if it respects capacities and passes the following tests. For a vertex set $W$ and a subset $F$ of crossing edges, whenever $sum_(v in W)b_v + abs(F)$ is odd, require
$ sum_(v in W) "slack"_v + sum_(e in δ(W) without F) u_e + sum_(e in F)(1-u_e) >= 1. $
Slack is capacity less incident mass. A saturated vertex remains saturated in every integral component of positive weight.

#sub[Encode each pixel by its first edge]
Use a field vertex of capacity $q_i$, a common terminal $H$ and private internal vertices and leaves of capacity one. For proposed inclusion $x$ use these paths from the field.
#tab(("Pixel","Successive edge values","Endpoint"),(
   ("Positive",[$x,1-x,x$],"Terminal"),
   ("Negative",[$x,1-x$],"Terminal"),
   ("Neutral",[$x$],"Private leaf")
),pad:2.8pt)
The field and all path interiors are saturated. If $N$ pixels are negative, the terminal receives $N+d$. Each integral realization contributes $N+S$. For $a=d-t >= 0$, choose an integer $l >= max(2,2a)$. Add $l$ terminal leaves with edges of value $1-a/l$. Set terminal capacity to $N+t+l$. Saturation then forces $S >= t$.

#sub[The remaining cuts]
Move leaves outside and path interiors to the terminal side. A single crossing edge swaps with a complementary edge, toggling membership in $F$. Two complementary crossings cost at least one if an even number belong to $F$. If exactly one does, both edges disappear when the vertex moves, preserving parity. These moves do not increase cost in a violating cut. Without $H$ the quota sums alone give cost at least one. With $H$ the crossing pixel edges are precisely $J_D$ for the included fields.

#small[Selecting all added edges in $F$ costs $a$ and leaves the parity test of page 16. Omitting $k>=1$ costs $a+k(1-2a/l)>=1$. All cuts pass. Project the integral mixture onto the first edges to recover a design. See the #ref("sampling/THEOREM.md",[full cut reduction]) for the individual moves.]

#start("18","Spread","One design minimizes every convex penalty")
#lead[The probabilities of a strict loss and the expected size of that loss need different arguments. The latter belongs to a broader family of convex penalties.]

For any real $t$ the largest $EE[(S-t)_+]$ equals $max_(0 <= p <= 1)(B(p)-t p)$. Indeed, take $E$ to be the event $S>t$ for the upper bound. Conversely, use the two conditional subset mixtures for the greedy masses, without restricting scores. Their event contribution is bounded by the positive part. This proves equality. Reflecting scores gives maximum expected downside.

#sub[The least variable law]
For the whole audit, let $d=EE S$ and use the prescribed unconditional inclusion probabilities in $phi$. Write $k=floor(d)$ and $theta=d-k$. If $phi_k >= 1-theta$ and $phi_(k+1) >= theta$, a design can concentrate all mass on $k,k+1$. The mean fixes the probabilities. Otherwise exactly one test fails. For its threshold $t$, set $a=d-t$ and $r=1-phi_t$. Then $abs(a)<r<=1$. A design exists with
#tab(("Total",[$t-1$],[$t$],[$t+1$]),(("Probability",[$(r-a)/2$],[$1-r$],[$(r+a)/2$]),),pad:3.7pt)
#quiet[The two parity costs sum to at least one. Patterns of opposite parity differ in at least one field. For the same set of crossing pixels that costs at least one mismatch in total. For complementary sets the rounded count has the wrong parity for the field quota.]

Use the same terminal construction with one added edge of value $1-theta$ and capacity $N+k+1$ in the adjacent case. In the other case use two edges of values $1-(r+a)/2$ and $(r-a)/2$ with capacity $N+t+1$. The cut tests pass and $EE abs(S-t)=r$, attaining the lower bound on page 16.

Every convex function on the integer score range is affine plus a nonnegative sum of hinges $(S-j)_+$. At every integer $j$ these laws attain the Jensen lower bound except possibly at $j=t$ in the three-point case. There the identity $2(S-t)_+=S-t+abs(S-t)$ proves minimality.

#small[*Why the reverse fails.* From scores $+1,+1,0,-1,-1$ select two, giving each chance $2/5$. To maximize the upper hinge at 1 we must pick both positives together with probability $2/5$. This is attainable by giving each pair from the other three pixels mass $1/5$. The reflected maximum requires both negatives together with the same probability. Attaining both would leave probability $1/5$ for two neutral selections. There is only one neutral pixel.]

#note([The optical audit.],[The least variable laws give only eight or nine net wins on the first pair and nine or ten on the second. Both yield zero downside. A common maximizer for all convex losses need not exist. #ref("sampling/THEOREM.md",[Construction and counterexample])])


#start("19","Algorithms","When the integer test matters")
#lead[For all 864 full-panel thresholds, the simpler bound using the mean alone was attainable. Smaller groups expose cases in which the parity correction changes the answer.]

#sub[Computing the two parity costs]
For a given field and side of $D$, round each boundary probability to the nearer binary value. The cheapest way to obtain the other parity changes one rounding at cost $min_j abs(1-2x_j)$. An empty list permits only the empty pattern. Include the field’s quota parity when it lies in $D$. Keep the cheaper cost per parity while successively combining fields.

For equal inclusion within each field the calculation uses only three counts and a quota per field. The raw bound on page 15 changes slope at most twice per field. To solve the additional parity condition, the #ref("sampling/THEOREM.md",[grouped algorithm]) also tracks where each local score plus mismatch cost changes slope or preferred parity. Between consecutive breakpoints each field prefers a fixed parity. If the total parity is wrong, changing the cheapest single parity suffices. Sorting and searching costs $O(G log(G+1))$ arithmetic operations for $G$ fields. This count excludes the cost of increasing integer precision.

#let cut(s,k)=sa(s,"parity").filter(r=>r.level==k)
#tab(("Unit tested","Thresholds","Tighter","Largest drop"),sets.map(s=>(
  ("patch","patch_class").map(k=>{
    let rows=cut(s,k)
    (where.at(s)+if k=="patch" {" · patch"}else{" · patch and class"},
      str(rows.map(r=>int(r.groups)).sum()),str(rows.map(r=>int(r.tighter)).sum()),
      val(calc.max(..rows.map(r=>float(r.max_reduction)))*100,p:2))
  })
)).flatten().chunks(4),pad:3.3pt)
#quiet[Drop in probability percentage points. We checked both orientations at thresholds zero and one for the four comparisons, three quotas and each group. All 25 strict corrections used one pixel per field. These tests reuse fields. #counts("parity")]

Five of 720 smaller groups and quota settings could not attain an adjacent-integer minimum. Two first-pair cases forced positive mass on both signs under every law. Separate finite optimization programs verified all 2,880 tail and 720 variance calculations. #ref("sampling/CHECKS.md",[Validation method])

#small[*Unequal inclusion.* For different prescribed probabilities per pixel the same support criterion applies. Within a partly filled score type clip a common level to the individual event-mass bounds, matching the required total. Equalizing feasible entries this way preserves the score and cannot reduce the concave, symmetric minimum mismatch. This extension uses synthetic examples only.]

#start("20","Verification","What a reader can reproduce")
#sub[The order of study decisions]
Both #ref("fields/PLAN.md",[the geographic design]) and #ref("sampling/PLAN.md",[the paired audit]) had local plans on 28 December 2026. Field support and calendars were known before comparing images. The first pair’s results were fixed before the study imagery for the check pair was read. One file header outside the selected panels had been inspected for format. The audit also fixed its first-pair results before opening check outcomes. These records have no external timestamp or preregistration.

The calculations over all eligible donor pixels and the additional candidate lists followed the results from both geographic pairs. The smaller groups and dependent blocks followed the first paired results. The faster algorithm and balancing proof followed both pairs. #ref("sampling/CHECKS.md",[Design history])

#sub[Run the independent aggregate check]
In the unpacked report directory with Python 3.12, run
#block(width:100%,inset:9pt,fill:paper)[#tag("python3 -IB checks/verify.py")]
The script uses the standard library and 60 aggregate tables. It reconstructs gaps from integer library counts and checks both panels, 64 additional candidate lists per pair, target weightings and the numerical bounds. The two tables of paired error counts suffice to reconstruct quota allocations, the independent and aligned distributions, and the limits under fixed inclusion chances.

For the full panels the check independently sums the slope changes of $U_m$ and tests parity at the resulting upper bound. Exact rational results agree with the stored digests. For the 25 tighter local cases it brackets each corrected probability within $2^(-50)$ and checks the displayed summaries. Success prints #tag("All aggregate checks passed.")

#note([What this cannot check.],[The source-based #ref("fields/README.md",[imagery reconstruction]) is needed to verify selected fields, distances and the original counts. The #ref("sampling/README.md",[sampling software]) includes the separate optimization checks. Both are available at the #fixed([source revision]).])
#small[The #ref("sampling/Sampling.lean",[sampling]) and #ref("sampling/Balance.lean",[balancing]) files contain 13 auxiliary statements checked with Lean. The complete matching reduction, existence arguments, runtime analysis and experiments remain outside those formal statements. The checks share authorship and inputs.]

#start("21","Context and credit","What to keep with an accuracy estimate")
#lead[Record the eligible reference pool and the rule for selecting from it. For paired test samples, keep the field quotas, inclusion probabilities, dependence assumptions and counts of errors in common.]

#sub[Geographic and field evaluation]
#cite("10.1002/sam.70055",[Hocking and colleagues]) compare training inside and outside subsets. An earlier local Arizona analysis motivated the directional question here. #site("https://www.sciencedirect.com/science/article/pii/S0924271626004508",[Cui and colleagues]) examine holding out a PASTIS region. #cite("10.1016/j.isprsjprs.2022.03.012",[Sainte Fare Garnot, Landrieu and Chehata]) study multi-sensor crop mapping. We keep held fields and class quotas fixed as four patches switch sides of a boundary.

The #site("https://fao-eostat.github.io/UN-Handbook/th_validation.html",[UN crop-map handbook]) and #site("https://www.mdpi.com/2072-4292/9/7/646",[object-based accuracy guidance]) discuss sampling and weights. We distinguish changes in the expected score from changes in its distribution. The latter can depend on paired outcomes even with both field error rates known.

#sub[Balancing and dependence]
#cite("10.1093/biomet/asaf058",[Tillé and Rivest]) study exact balance via integer sampling polytopes. #site("https://arxiv.org/abs/2109.01591",[Padmanabhan and colleagues]) study probability bounds under marginal information. Here a three-valued score and compulsory field quotas lead to the two-parity calculation. #ref("fields/SOURCES.md",[Geographic sources]) · #ref("sampling/SOURCES.md",[Mathematical sources])

Only four tiles supply the two pairs, and both experiments reuse the same selected fields. A ranking that changes with target weights gives no estimate of how commonly that would happen in other years, crop classes or places.

#sep()
#small[*Data.* Vivien Sainte Fare Garnot and Loic Landrieu (2021), #pastis, Zenodo v1, #cite(srcurl,srcurl), #license. Contains modified Copernicus Sentinel data (2018). The #site("https://github.com/VSainteuf/pastis-benchmark",[source project]) credits CNES processing for THEIA with algorithms from its Scientific Expertise Centres and French land parcel annotations from IGN through the RPG.

We filtered masks, classified selected pixels and aggregated results. The input checks cover 46 byte ranges totaling 49,934,569 bytes of a 53,695,489,854-byte archive. We did not verify the entire ZIP. No source imagery, parcel identifiers or coordinates appear here.

*Report.* Ran Baixin, 2026. OpenAI Codex (GPT-6) assisted with design, implementation, analysis, proof, checks and writing. Text, figures and original aggregate analysis under #license. Original software under Apache 2.0. This independent report has not undergone peer review. No provider endorsement is implied.]

