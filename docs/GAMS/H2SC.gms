*Hydrogen Supply Chain Model
*
*notes**************************************************************************
*tki,pei,spi,dei definition
*dei, CH20P for DTD? fixed value should be changed. If dgd=0, CH20P can be directly sent to demand site.
*big M for DR=20000
*upper bound for number of trucks
*TRT1 TRT2 TRT3
*distance for transport=1.44*dgd  and 2.43*(h2de(g,d,t)/ 1 )^0.4909
*check all upper bounds 1.6 factor
*refueling station capacity as 1 for upper bound of RSN
*ttgi,ttli
*dme4a h2de=l=

*DTT,DTR upper bound, bogd
*assumptions********************************************************************
*No direct delivery from g to gg, when g and gg are not in the same counrty, DTD(g,gg,d,i,t)=0
*No loop between two nodes/three nodes for same i
********************************************************************************
*******************
*******************
Sets
t   ordered time periods
c   countries
g   geographical regions
i   hydrogen forms
p   production technologies
e   feedstock
d   demand
j   size of facilities
l   transport modes
y   years in each period/1/
pl  piecewiselinear/1,2,3,4,5,6,7,8,9,10/

indexlf  indexlf/lf,rate/
indexgg  indexgg/truck,pipe,ship/
indexpa  indexpa/capexp,fxopexp,h2p,feedp,powerp,eco2p,cco2p/
indexpb  indexpb/minc,maxc,lt,sf,mincf,maxcf/

indexta  indexta/capext,fxopext,h2t,feedt,powert,eco2t,cco2t,losst/
indextb  indextb/minc,maxc,lt,sf,mincf,maxcf/

indexda  indexda/capexd,fxopexd,fuelre,fuelle,lossd,ltd,asr,asl,at,ac,loadt,unloadt,min,max,bog,sfc/
indexdb  indexdb/capextt,fxopextt,lttt/
indexdc  indexdc/wage,diesel,bunker/

indexsa  indexsa/capexs,fxopexs,h2s,feeds,powers,eco2s,cco2s,losss,stt/
indexsb  indexsb/minc,maxc,lt,sf,mincf,maxcf/

indexrsa  indexrsa/capexrs,fxopexrs,h2rs,feedrs,powerrs,eco2rs,cco2rs,lossrs/
indexrsb  indexrsb/minc,maxc,lt,sf,mincf,maxcf/

indexpla  indexpla/pllo,plup,pla,plb/
indexplb  indexplb/pllo,plup,pla1,pla2,plb1,plb2/
;
alias(c,cc,ccc);
alias(g,gg,ggg);
alias(p,pp,ppp);
alias(i,ii,iii);
alias(t,tt);
alias(e,ee);
alias(y,yy);
alias(j,jj);
alias(l,ll);

Parameters
co2diesel               co2 emission of diesel
co2bunker               co2 emission of bunker
ccapexwe(t) 
powerwe(t)

gtype(g)                location type
gc(g)                   location - country
lfrate(c,indexlf)       location factor of c, including lf and rate
lfg(g)                  location factor of g
rateg(g)                discount rate of g                  
distance(g,gg,indexgg)  distance between two locations
dgg(g,gg,i)             distance between two locations

datapa(g,p,e,i,indexpa) h2 production data
datapb(p,e,indexpb)     h2 production data
ccapexp(g,p,e,i)        h2 production capex coefficient
cfxopexp(g,p,e,i)       h2 fixed opex coefficient
feedp(g,p,e,i)          h2 production feedstock consumption rate
h2p(g,p,e,i)            h2 production reference capacity
powerp(g,p,e,i)         h2 production power consumption rate
eco2(g,p,e,i)           co2 emission amount
cco2(g,p,e,i)           co2 capture amount
mincp(p,e)              minimum capacity
maxcp(p,e)              maximum capacity
ltp(p,e)                lifetime
sf(p,e)                 scaling factor      
mincfp(p,e)             minimum average operating capacity factor
maxcfp(p,e)             maximum average operating capacity factor
crp(p,e,t)              cost reductioni factor
erp(p,e,t)              efficency factor

dtype(d)                demand type, trying to indenty the road transport demand
hdi(g,d,i)              h2 form for each demand, eg LH2 for transport
dgd(g,d)                distribution distance of each demand
h2de(g,d,t)             h2 demand, TPD for each type of demand

datata(g,i,ii,indexta)  h2 terminal data
datatb(g,i,ii,indexta)  h2 terminal data
datatc(g,i,ii,indexta)  h2 terminal data
datatd(i,ii,indextb)    h2 terminal data
ccapext1(g,i,ii)        h2 terminal process capex coefficient
cfxopext1(g,i,ii)       h2 terminal process fixed opex coefficient
h2t1(g,i,ii)            h2 terminal process reference capacity
feedt1(g,i,ii)          h2 terminal process... currently not available
powert1(g,i,ii)         h2 terminal process power consumption rate
losst1(g,i,ii)          h2 terminal process h2 loss rate, percentage
ccapext2(g,i,ii)        h2 terminal process capex coefficient
cfxopext2(g,i,ii)       h2 terminal process fixed opex coefficient
h2t2(g,i,ii)            h2 terminal process reference capacity
feedt2(g,i,ii)          h2 terminal process... currently not available
powert2(g,i,ii)         h2 terminal process power consumption rate
losst2(g,i,ii)          h2 terminal process h2 loss rate, percentage
ccapext3(g,i,ii)        h2 terminal process capex coefficient
cfxopext3(g,i,ii)       h2 terminal process fixed opex coefficient
h2t3(g,i,ii)            h2 terminal process reference capacity
feedt3(g,i,ii)          h2 terminal process... currently not available
powert3(g,i,ii)         h2 terminal process power consumption rate
losst3(g,i,ii)          h2 terminal process h2 loss rate, percentage
minct(i,ii)             minimum capacity 
maxct(i,ii)             maximum capacity
ltt(i,ii)               lifetime
sft(i,ii)               scaling factor
mincft(i,ii)            minimum operating capacity factor
maxcft(i,ii)            maximum operating capacity factor
mincfgt(g,i,ii)         minimum operating capacity factor
maxcfgt(g,i,ii)         maximum operating capacity factor
crt(i,ii,t)             cost reduction factor
ert(i,ii,t)             sec reduction factor 

datasa(g,i,indexsa)     h2 storage data
datasb(i,indexsb)       h2 storage data
ccapexs(g,i)            h2 storage capex coefficient
cfxopexs(g,i)           h2 storage fixed opex coefficient
h2s(g,i)                h2 storage reference capacity
feeds(g,i)              h2 storage... currently not used
powers(g,i)             h2 storage power consumption rate
losss(g,i)              h2 storage h2 loss rate, percentage
stt(g,i)                h2 days of storage  
mincs(i)                minimum capacity
maxcs(i)                maximum capacity
lts(i)                  lifetime
sfs(i)                  scaling factor
mincfs(i)               minimum operating capacity factor
maxcfs(i)               maximum operating capacity factor               
crs(i,t)                cost reduction factor

path(i,ii,iii)          terminal process pathway
datada(i,indexda)       delivery data
datadb(i,indexdb)       delivery data
datadc(g,indexdc)       delivery data
ccapexd(i)              delivery tool capex coefficient 
cfxopexd(i)             delivery tool fixed opex coefficient
fuelre(i)               fuel economy, regional delivery 
fuelle(i)               fuel economy, local delivery
lossd(i)                h2 loss during unloading
ltd(i)                  lifetime
asr(i)                  average speed, regional delivery
asl(i)                  average speed, local delivery
at(i)                   available hours in one day, h per day
ac(i)                   available capacity
loadt(i)                loading time, hour
unloadt(i)              unloading time, hour
mincfd(i)               minimum operating capacity factor 
maxcfd(i)               maximum operating capacity factor
bogd(i)                 boil-off gas loss during delivery, percentage per 1000km
sfc(i)                  fixed cost for shipping

ccapextt(i)             capex coefficient for the tank or tube trailer, ccapexd only includes cab cost
cfxopextt(i)            fixed opex coefficient for the tank or tube trailer
lttt(i)                 lifetime

dwage(g)                driver wage
diesel(g)               diesel price        
bunker(g)               bunker fuel price

gpath(g,i,ii,iii)       terminal pathway in location g

datarsa(g,d,i,indexrsa) refueling station data
datarsb(d,i,indexrsb)   refueling station data
ccapexrs(g,d,i)         refueling station capex coefficient
cfxopexrs(g,d,i)        refueling station fixed opex coefficient
h2rs(g,d,i)             refueling station capacity
feedrs(g,d,i)           refueling station feed consumption rate, only for onsite production
powerrs(g,d,i)          refueling station power consumption rate
lossrs(g,d,i)           refueling station h2 loss rate
mincrs(d,i)             minimum capacity
maxcrs(d,i)             maximum capacity 
ltrs(d,i)               lifetime
sfrs(d,i)               scaling factor
mincfrs(d,i)            minimum operating capacity factor
maxcfrs(d,i)            maximum operating capacity factor

crrs(d,i,t)             cost reduction facotr
avecfrs(d,t)            average operating capacity factor

co2d(g,t)               co2 delivery cost
co2t(g,t)               co2 tax
fsp(g,e,t)              feedstock price
ep(g,t)                 electricity price
co2elec(g,t)            co2 factor of electricity

datapla(pl,g,p,e,i,indexpla)    piecewise linearization coefficient, production 
dataplb(pl,g,i,ii,indexpla)     piecewise linearization coefficient, terminal
dataplc(pl,i,indexplb)          piecewise linearization coefficient, delivery
datapld(pl,g,i,indexpla)        piecewise linearization coefficient, storage

datalia(pl,p,e,i,indexpla)      piecewise linearization coefficient, production 
datalib(pl,i,ii,indexpla)       piecewise linearization coefficient, terminal
datalic(pl,i,indexpla)          piecewise linearization coefficient, storage
datalid(pl,i,indexplb)          piecewise linearization coefficient, delivery
;
$onecho >H2SCData1.txt
set=t rng=Set!A2:A102 Cdim=0 Rdim=1 trace=0
set=c rng=Set!B2:B20 Cdim=0 Rdim=1 trace=0
set=g rng=Set!C2:C50 Cdim=0 Rdim=1 trace=0
set=i rng=Set!D2:D20 Cdim=0 Rdim=1 trace=0
dset=p rng=Production!C3:C50 Cdim=0 Rdim=1 trace=0
dset=e rng=Production!D3:D50 Cdim=0 Rdim=1 trace=0
dset=d rng=Demand!F3:F20 Cdim=0 Rdim=1 trace=0
$offecho

$CALL GDXXRW H2SCData.xlsx @H2SCData1.txt
$GDXIN H2SCData.gdx
$LOAD t,c,g,i,p,e,d
$GDXIN

Display t,c,g,p,e,i,d;


$onecho >H2SCData2.txt
par=lfrate rng=LF!A1:C20 Cdim=1 Rdim=1 trace=0

par=co2diesel rng=Basic!R3 Cdim=0 Rdim=0 trace=0
par=co2bunker rng=Basic!S3 Cdim=0 Rdim=0 trace=0

par=gtype rng=Basic!F3:G50 Cdim=0 Rdim=1 trace=0
par=gc rng=Basic!K2:L50 Cdim=0 Rdim=1 trace=0
par=distance rng=Distance!A1:F270 Cdim=1 Rdim=2 trace=0

par=datapa rng=Production!B2:O50 Cdim=1 Rdim=4 trace=0
par=datapb rng=Production!Q2:X50 Cdim=1 Rdim=2 trace=0
par=crp rng=Production!Z2:BE50 Cdim=1 Rdim=2 trace=0
par=erp rng=Production!BG2:CL50 Cdim=1 Rdim=2 trace=0

par=dtype rng=Demand!B3:C40 Cdim=0 Rdim=1 trace=0
par=hdi rng=Demand!E3:H40 Cdim=0 Rdim=3 trace=0
par=dgd rng=Demand!J3:L40 Cdim=0 Rdim=2 trace=0
par=h2de rng=Demand!N2:AS40 Cdim=1 Rdim=2 trace=0

par=datata rng=Terminal!B2:L70 Cdim=1 Rdim=3 trace=0
par=datatb rng=Terminal!N2:X70 Cdim=1 Rdim=3 trace=0
par=datatc rng=Terminal!Z2:AJ70 Cdim=1 Rdim=3 trace=0
par=datatd rng=Terminal!AL2:AS70 Cdim=1 Rdim=2 trace=0
par=crt rng=Terminal!AU2:BZ70 Cdim=1 Rdim=2 trace=0
par=ert rng=Terminal!CB2:DG70 Cdim=1 Rdim=2 trace=0

par=datasa rng=Storage!B2:M40 Cdim=1 Rdim=2 trace=0
par=datasb rng=Storage!O2:V40 Cdim=1 Rdim=1 trace=0
par=crs rng=Storage!X2:BB40 Cdim=1 Rdim=1 trace=0

par=path rng=Delivery!B3:E40 Cdim=0 Rdim=3 trace=0
par=datada rng=Delivery!G2:W20 Cdim=1 Rdim=1 trace=0
par=datadb rng=Delivery!Y2:AB20 Cdim=1 Rdim=1 trace=0
par=datadc rng=Delivery!AD2:AG20 Cdim=1 Rdim=1 trace=0

par=datarsa rng=RStation!B2:L20 Cdim=1 Rdim=3 trace=0
par=datarsb rng=RStation!N2:U20 Cdim=1 Rdim=2 trace=0
par=crrs rng=RStation!W2:BB12 Cdim=1 Rdim=2 trace=0
par=avecfrs rng=RStation!X26:BB28 Cdim=1 Rdim=1 trace=0

par=co2d rng=CO2D!A1:AE50 Cdim=1 Rdim=1 trace=0
par=co2t rng=CT!A1:AE50 Cdim=1 Rdim=1 trace=0
par=fsp rng=Price!A1:AF50 Cdim=1 Rdim=2 trace=0
par=co2elec rng=ElecCF!A1:AE50 Cdim=1 Rdim=1 trace=0
par=ep rng=Elec!A1:AE50 Cdim=1 Rdim=1 trace=0

par=datapla rng=PL!B2:L300 Cdim=1 Rdim=5 trace=0
par=dataplb rng=PL!L2:S300 Cdim=1 Rdim=4 trace=0
par=dataplc rng=PL!U2:AB300 Cdim=1 Rdim=2 trace=0
par=datapld rng=PL!AD2:AJ300 Cdim=1 Rdim=3 trace=0

par=datalia rng=Linearization!B2:I150 Cdim=1 Rdim=4 trace=0
par=datalib rng=Linearization!K2:Q150 Cdim=1 Rdim=3 trace=0
par=datalic rng=Linearization!S2:X150 Cdim=1 Rdim=2 trace=0
par=datalid rng=Linearization!Z2:AG150 Cdim=1 Rdim=2 trace=0

par=ccapexwe rng=WE!B1:AE2 Cdim=1 Rdim=0 trace=0
par=powerwe rng=WE!B5:AE6 Cdim=1 Rdim=0 trace=0
$offecho

$CALL GDXXRW H2SCData.xlsx @H2SCData2.txt

$GDXIN H2SCData.gdx
$LOAD lfrate

$LOAD co2diesel,co2bunker
$LOAD gtype,gc,distance
$LOAD datapa,datapb,crp,erp
$LOAD dtype,hdi,dgd,h2de
$LOAD datata,datatb,datatc,datatd,crt,ert
$LOAD datasa,datasb,crs
$LOAD path,datada,datadb,datadc
$LOAD datarsa,datarsb,crrs,avecfrs
$LOAD co2t,co2d,fsp,co2elec,ep
$LOAD datapla,dataplb,dataplc,datapld
$LOAD datalia,datalib,datalic,datalid
$LOAD ccapexwe,powerwe
$GDXIN

*******************
*******************
Display lfrate;
rateg(g)=sum(c$(gc(g)=ord(c)),lfrate(c,'rate'));
*Display rateg;

Display co2diesel,co2bunker;
Display ccapexwe,powerwe;
Display gtype,gc,distance;
lfg(g)=sum(c$(gc(g)=ord(c)),lfrate(c,'lf'));
Display lfg;
*H2 demand**********************************************************************
Display dtype,hdi,dgd,h2de;
*co2 tax, co2 delivery cost, feedstock price, electricity price***************** 
Display co2t,co2d,fsp,co2elec,ep;
********************************************************************************
*indentify location, location connections***************************************
Sets
gp(g)   production location 
gd(g)   demand location
gt(g)   terminal location
gr(g)   co2 reservoir location;

gp(g)$(gtype(g)=1 or gtype(g)=2 or gtype(g)=4)=Yes;
gd(g)$(gtype(g)=1 or gtype(g)=3 or gtype(g)=6)=Yes;
gt(g)$(gtype(g)=1 or gtype(g)=2 or gtype(g)=3 or gtype(g)=5)=Yes;
gr(g)$(gtype(g)=7)=Yes;

Display gp,gd,gt,gr;

Sets
hgg(g,gg)        potential connection for H2 delivery
;

hgg(g,gg)$(not gr(g) and not gr(gg))=yes;
hgg(g,gg)$(smax(indexgg,distance(g,gg,indexgg))<0)=no;

Display hgg;

Sets
co2gg(g,gg)      potential connection for co2 delivery
;
co2gg(g,gg)$(smax(indexgg,distance(g,gg,indexgg))>0 and gr(gg))=yes;
Display co2gg;

*H2 production******************************************************************
loop((g,p,e,i,indexpa)$(ord(indexpa)=1),
      ccapexp(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );
loop((g,p,e,i,indexpa)$(ord(indexpa)=2),
      cfxopexp(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );
loop((g,p,e,i,indexpa)$(ord(indexpa)=3),
      h2p(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );
loop((g,p,e,i,indexpa)$(ord(indexpa)=4),
      feedp(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );
loop((g,p,e,i,indexpa)$(ord(indexpa)=5),
      powerp(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );
loop((g,p,e,i,indexpa)$(ord(indexpa)=6),
      eco2(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );
loop((g,p,e,i,indexpa)$(ord(indexpa)=7),
      cco2(g,p,e,i)=datapa(g,p,e,i,indexpa);
    );

Display ccapexp,cfxopexp,h2p,feedp,powerp,eco2,cco2;

Sets
gpp(g,p,e,i)    potential production in location g;
gpp(g,p,e,i)$(ccapexp(g,p,e,i)<>0)=yes;
gpp(g,p,e,i)$(ccapexp(g,p,e,i)=0)=no;
Display gpp;

loop((p,e,indexpb)$(ord(indexpb)=1),
      mincp(p,e)=datapb(p,e,indexpb);
    );
loop((p,e,indexpb)$(ord(indexpb)=2),
      maxcp(p,e)=datapb(p,e,indexpb);
    );
loop((p,e,indexpb)$(ord(indexpb)=3),
      ltp(p,e)=datapb(p,e,indexpb);
    );
loop((p,e,indexpb)$(ord(indexpb)=4),
      sf(p,e)=datapb(p,e,indexpb);
    );
loop((p,e,indexpb)$(ord(indexpb)=5),
      mincfp(p,e)=datapb(p,e,indexpb);
    );
loop((p,e,indexpb)$(ord(indexpb)=6),
      maxcfp(p,e)=datapb(p,e,indexpb);
    );
Display mincp,maxcp,ltp,sf,mincfp,maxcfp;

Parameter
afp(g,p,e)    annual factor;
afp(g,p,e)$(ltp(p,e)<>0)=(rateg(g)*(1+rateg(g))**ltp(p,e))/((1+rateg(g))**ltp(p,e)-1);

Display afp;
Display crp,erp;

*H2 terminal********************************************************************
loop((g,i,ii,indexta)$(ord(indexta)=1),
      ccapext1(g,i,ii)=datata(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=2),
      cfxopext1(g,i,ii)=datata(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=3),
      h2t1(g,i,ii)=datata(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=4),
      feedt1(g,i,ii)=datata(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=5),
      powert1(g,i,ii)=datata(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=8),
      losst1(g,i,ii)=datata(g,i,ii,indexta);
    );

Display ccapext1,cfxopext1,h2t1,feedt1,powert1,losst1;

loop((g,i,ii,indexta)$(ord(indexta)=1),
      ccapext2(g,i,ii)=datatb(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=2),
      cfxopext2(g,i,ii)=datatb(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=3),
      h2t2(g,i,ii)=datatb(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=4),
      feedt2(g,i,ii)=datatb(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=5),
      powert2(g,i,ii)=datatb(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=8),
      losst2(g,i,ii)=datatb(g,i,ii,indexta);
    );

Display ccapext2,cfxopext2,h2t2,feedt2,powert2,losst2;

loop((g,i,ii,indexta)$(ord(indexta)=1),
      ccapext3(g,i,ii)=datatc(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=2),
      cfxopext3(g,i,ii)=datatc(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=3),
      h2t3(g,i,ii)=datatc(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=4),
      feedt3(g,i,ii)=datatc(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=5),
      powert3(g,i,ii)=datatc(g,i,ii,indexta);
    );
loop((g,i,ii,indexta)$(ord(indexta)=8),
      losst3(g,i,ii)=datatc(g,i,ii,indexta);
    );

Display ccapext3,cfxopext3,h2t3,feedt3,powert3,losst3;

loop((i,ii,indextb)$(ord(indextb)=1),
      minct(i,ii)=datatd(i,ii,indextb);
    );
loop((i,indextb)$(ord(indextb)=2),
      maxct(i,ii)=datatd(i,ii,indextb);
    );
loop((i,indextb)$(ord(indextb)=3),
      ltt(i,ii)=datatd(i,ii,indextb);
    );
loop((i,indextb)$(ord(indextb)=4),
      sft(i,ii)=datatd(i,ii,indextb);
    );
loop((i,indextb)$(ord(indextb)=5),
      mincft(i,ii)=datatd(i,ii,indextb);
    );
loop((i,indextb)$(ord(indextb)=6),
      maxcft(i,ii)=datatd(i,ii,indextb);
    );

Display minct,maxct,ltt,sft,mincft,maxcft;
Display crt;


loop((g,i,ii),
if((ccapext1(g,i,ii)<>0 or ccapext3(g,i,ii)<>0) and smax((p,e)$(ccapexp(g,p,e,i)<>0),maxcfp(p,e))>0,
maxcfgt(g,i,ii)=min(maxcft(i,ii),smax((p,e)$(ccapexp(g,p,e,i)<>0),maxcfp(p,e)));
mincfgt(g,i,ii)=min(mincft(i,ii),smax((p,e)$(ccapexp(g,p,e,i)<>0),maxcfp(p,e))-0.1);
else
maxcfgt(g,i,ii)=maxcft(i,ii);
mincfgt(g,i,ii)=mincft(i,ii);
);
);

Display mincfgt,maxcfgt;

Sets
gtii1(g,i,ii)   potential terminal in location g
gtii2(g,i,ii)   potential terminal in location g
gtii3(g,i,ii)   potential terminal in location g
tii(i,ii);

gtii1(g,i,ii)=no;
gtii2(g,i,ii)=no;
gtii3(g,i,ii)=no;
tii(i,ii)=no;
gtii1(g,i,ii)$(h2t1(g,i,ii)<>0)=yes;
gtii2(g,i,ii)$(h2t2(g,i,ii)<>0)=yes;
gtii3(g,i,ii)$(h2t3(g,i,ii)<>0)=yes;
tii(i,ii)$(ltt(i,ii)<>0)=yes;

Display gtii1,gtii2,gtii3,tii;

Display ert;
loop((i,ii,t)$tii(i,ii),
    if(ert(i,ii,t)=0,
       ert(i,ii,t)=1;
       );
    );

*Ensure all parameter are provided
loop((g,i,ii)$(gtii1(g,i,ii) or gtii2(g,i,ii) or gtii3(g,i,ii)),
        abort$(not tii(i,ii)) "gtii-tii error";
    );

Parameter
aft(g,i,ii)   annual factor;
aft(g,i,ii)$(tii(i,ii))=(rateg(g)*(1+rateg(g))**ltt(i,ii))/((1+rateg(g))**ltt(i,ii)-1);
Display aft;

*H2 storage*********************************************************************

loop((g,i,indexsa)$(ord(indexsa)=1),
      ccapexs(g,i)=datasa(g,i,indexsa);
    );
loop((g,i,indexsa)$(ord(indexsa)=2),
      cfxopexs(g,i)=datasa(g,i,indexsa);
    );
loop((g,i,indexsa)$(ord(indexsa)=3),
      h2s(g,i)=datasa(g,i,indexsa);
    );
loop((g,i,indexsa)$(ord(indexsa)=4),
      feeds(g,i)=datasa(g,i,indexsa);
    );
loop((g,i,indexsa)$(ord(indexsa)=5),
      powers(g,i)=datasa(g,i,indexsa);
    );
loop((g,i,indexsa)$(ord(indexsa)=8),
      losss(g,i)=datasa(g,i,indexsa);
    );
loop((g,i,indexsa)$(ord(indexsa)=9),
      stt(g,i)=datasa(g,i,indexsa);
    );

Display ccapexs,cfxopexs,h2s,feeds,powers,losss,stt;

loop((i,indexsb)$(ord(indexsb)=1),
      mincs(i)=datasb(i,indexsb);
    );
loop((i,indexsb)$(ord(indexsb)=2),
      maxcs(i)=datasb(i,indexsb);
    );
loop((i,indexsb)$(ord(indexsb)=3),
      lts(i)=datasb(i,indexsb);
    );
loop((i,indexsb)$(ord(indexsb)=4),
      sfs(i)=datasb(i,indexsb);
    );
loop((i,indexsb)$(ord(indexsb)=5),
      mincfs(i)=datasb(i,indexsb);
    );
loop((i,indexsb)$(ord(indexsb)=6),
      maxcfs(i)=datasb(i,indexsb);
    );

Display mincs,maxcs,lts,sfs,mincfs,maxcfs;

Display crs;

Sets
gsi(g,i)    potential storage in location g
si(i);
gsi(g,i)=no;
si(i)=no;
gsi(g,i)$(ccapexs(g,i)<>0)=yes;
si(i)$(lts(i)<>0)=yes;

Display gsi,si;

loop((g,i)$(gsi(g,i)),
    abort$(not si(i)) "gsi-si error";
);
*check whether storage data is provided for the terminal process
loop((g,i,ii)$(gtii1(g,i,ii)),
    abort$(not gsi(g,ii)) "gtii1-gsi error";
);
loop((g,i,ii)$(gtii2(g,i,ii)),
    abort$(not gsi(g,i)) "gtii2-gsi error";
);

Parameter
afs(g,i)  annual factor;
afs(g,i)$(si(i))=(rateg(g)*(1+rateg(g))**lts(i))/((1+rateg(g))**lts(i)-1);
Display afs;

*H2 delivery********************************************************************
Display path;

*check whether the terminal process is included in the pathway
loop((i,ii,iii)$(path(i,ii,iii)=1),
        abort$(not tii(i,ii) or not tii(ii,iii)) "path-tii error";
    );

Parameter
gpath(g,i,ii,iii)   terminal pathway in location g
;

gpath(g,i,ii,iii)=0;
gpath(g,i,ii,iii)$(path(i,ii,iii)=1 and gtii1(g,i,ii) and gtii2(g,ii,iii))=1;

Display gpath;
loop((i,indexda)$(ord(indexda)=1),
      ccapexd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=2),
      cfxopexd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=3),
      fuelre(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=4),
      fuelle(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=5),
      lossd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=6),
      ltd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=7),
      asr(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=8),
      asl(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=9),
      at(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=10),
      ac(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=11),
      loadt(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=12),
      unloadt(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=13),
      mincfd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=14),
      maxcfd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=15),
      bogd(i)=datada(i,indexda);
    );
loop((i,indexda)$(ord(indexda)=16),
      sfc(i)=datada(i,indexda);
    );


Display ccapexd,cfxopexd,fuelre,fuelle,lossd,ltd,asr,asl,at,ac,loadt,unloadt,mincfd,maxcfd,bogd,sfc;

loop((i,indexdb)$(ord(indexdb)=1),
      ccapextt(i)=datadb(i,indexdb);
    );
loop((i,indexdb)$(ord(indexdb)=2),
      cfxopextt(i)=datadb(i,indexdb);
    );
loop((i,indexdb)$(ord(indexdb)=3),
      lttt(i)=datadb(i,indexdb);
    );

Display ccapextt,cfxopextt,lttt;

sets
dei(i)  h2 forms for delivery
tki(i)  h2 forms for trucks
spi(i)  h2 forms for ships
pei(i)  h2 forms for pipelines
ttgi(i) h2 forms for tube trailer CH540T
ttli(i) h2 forms for tank trailer LH2
;
dei(i)=no;
dei(i)$(ccapexd(i)<>0 or cfxopexd(i)<>0)=yes;

tki(i)$(dei(i) and asr(i)<>0 and asl(i)<>0)=yes;
spi(i)$(dei(i) and asr(i)<>0 and asl(i)=0)=yes;
pei(i)$(dei(i) and asr(i)=0 and asl(i)=0)=yes;
ttgi('CH540T')=yes;
ttli('LH2T')=yes;

Display dei,tki,spi,pei,ttgi,ttli;

loop((g,indexdc)$(ord(indexdc)=1),
      dwage(g)=datadc(g,indexdc);
    );
loop((i,indexdc)$(ord(indexdc)=2),
      diesel(g)=datadc(g,indexdc);
    );
loop((g,indexdc)$(ord(indexdc)=3),
      bunker(g)=datadc(g,indexdc);
    );

Display dwage,diesel,bunker;

Parameter
afd(g,i)  annual factor;
afd(g,i)$(ltd(i)<>0)=(rateg(g)*(1+rateg(g))**ltd(i))/((1+rateg(g))**ltd(i)-1);
Display afd;

Parameter
aftt(g,i) annual factor;
aftt(g,i)$(lttt(i)<>0)=(rateg(g)*(1+rateg(g))**lttt(i))/((1+rateg(g))**lttt(i)-1);
Display aftt;

*H2 refueling station***********************************************************

loop((g,d,i,indexrsa)$(ord(indexrsa)=1),
      ccapexrs(g,d,i)=datarsa(g,d,i,indexrsa);
    );
loop((g,d,i,indexrsa)$(ord(indexrsa)=2),
      cfxopexrs(g,d,i)=datarsa(g,d,i,indexrsa);
    );
loop((g,d,i,indexrsa)$(ord(indexrsa)=3),
      h2rs(g,d,i)=datarsa(g,d,i,indexrsa);
    );
loop((g,d,i,indexrsa)$(ord(indexrsa)=4),
      feedrs(g,d,i)=datarsa(g,d,i,indexrsa);
    );
loop((g,d,i,indexrsa)$(ord(indexrsa)=5),
      powerrs(g,d,i)=datarsa(g,d,i,indexrsa);
    );
loop((g,d,i,indexrsa)$(ord(indexrsa)=8),
      lossrs(g,d,i)=datarsa(g,d,i,indexrsa);
    );

Display ccapexrs,cfxopexrs,h2rs,feedrs,powerrs,lossrs;

loop((d,i,indexrsb)$(ord(indexrsb)=1),
      mincrs(d,i)=datarsb(d,i,indexrsb);
    );
loop((d,i,indexrsb)$(ord(indexrsb)=2),
      maxcrs(d,i)=datarsb(d,i,indexrsb);
    );
loop((d,i,indexrsb)$(ord(indexrsb)=3),
      ltrs(d,i)=datarsb(d,i,indexrsb);
    );
loop((d,i,indexrsb)$(ord(indexrsb)=4),
      sfrs(d,i)=datarsb(d,i,indexrsb);
    );
loop((d,i,indexrsb)$(ord(indexrsb)=5),
      mincfrs(d,i)=datarsb(d,i,indexrsb);
    );
loop((d,i,indexrsb)$(ord(indexrsb)=6),
      maxcfrs(d,i)=datarsb(d,i,indexrsb);
    );
Display mincrs,maxcrs,ltrs,sfrs,mincfrs,maxcfrs;

sets
rsi(d,i)    
grsi(g,d,i) refueling station in location g
;
rsi(d,i)=no;
grsi(g,d,i)=no;
rsi(d,i)$(ltrs(d,i)<>0)=yes;
grsi(g,d,i)$(ccapexrs(g,d,i)<>0)=yes;

loop((g,d,i)$(grsi(g,d,i)),
         abort$(not rsi(d,i)) "gsi-si error";
);

Display rsi,grsi;

Parameter
afrs(g,d,i)   annual factor;
afrs(g,d,i)$(rsi(d,i))=(rateg(g)*(1+rateg(g))**ltrs(d,i))/((1+rateg(g))**ltrs(d,i)-1);
Display afrs;

Display crrs,avecfrs;

*distribution distance**********************************************************
Parameters
dgdt(g,d)       distribution distance of trucks estimated by the radius of the city
dgdp(g,d,t)     distribution distance of pipelines estimated by the radius of the city
dgdi(g,d,i)     distribution distance by i estimated by the radius of the city
;
dgdi(g,d,i)=0;
dgdi(g,d,i)$(gd(g) and hdi(g,d,i)=1 and dgd(g,d)<>0 and tki(i))=1.44*dgd(g,d);
dgdi(g,d,i)$(gd(g) and hdi(g,d,i)=1 and dgd(g,d)<>0 and pei(i))=dgd(g,d);

dgdt(g,d)=0;
dgdp(g,d,t)=0;
dgdt(g,d)$(gd(g) and dtype(d)=1)=1.44*dgd(g,d);
dgdp(g,d,t)$(gd(g) and dtype(d)=1 and h2de(g,d,t)<>0)=2.43*dgd(g,d)*(ceil(h2de(g,d,t)/(h2rs(g,d,'CH20P')*avecfrs(d,t)*(1-lossrs(g,d,'CH20P')))))**0.4909;
dgdp(g,d,t)$(gd(g) and dtype(d)<>1)=dgd(g,d);

Display dgdi,dgdt,dgdp;


Display datalia,datalib,datalic,datalid;
*$ontext
*piecewise coefficients*********************************************************
*production
Parameters
aplp(pl,g,p,e,i),bplp(pl,g,p,e,i),loplp(pl,g,p,e,i),upplp(pl,g,p,e,i);

loop((pl,g,p,e,i,indexpla)$(ord(indexpla)=1),
      loplp(pl,g,p,e,i)=datalia(pl,p,e,i,indexpla)*lfg(g);
    );
loop((pl,g,p,e,i,indexpla)$(ord(indexpla)=2),
      upplp(pl,g,p,e,i)=datalia(pl,p,e,i,indexpla)*lfg(g);
    );
loop((pl,g,p,e,i,indexpla)$(ord(indexpla)=3),
      aplp(pl,g,p,e,i)=datalia(pl,p,e,i,indexpla)*lfg(g);
    );
loop((pl,g,p,e,i,indexpla)$(ord(indexpla)=4),
      bplp(pl,g,p,e,i)=datalia(pl,p,e,i,indexpla)*lfg(g);
    );

Display loplp,upplp,aplp,bplp;

Sets
plp(pl,g,p,e,i);
plp(pl,g,p,e,i)$(upplp(pl,g,p,e,i)>0)=yes;
Display plp;
*terminal
Parameters
aplt(pl,g,i,ii),bplt(pl,g,i,ii),loplt(pl,g,i,ii),upplt(pl,g,i,ii);

loop((pl,g,i,ii,indexpla)$(ord(indexpla)=1),
      loplt(pl,g,i,ii)=datalib(pl,i,ii,indexpla)*lfg(g);
    );
loop((pl,g,i,ii,indexpla)$(ord(indexpla)=2),
      upplt(pl,g,i,ii)=datalib(pl,i,ii,indexpla)*lfg(g);
    );
loop((pl,g,i,ii,indexpla)$(ord(indexpla)=3),
      aplt(pl,g,i,ii)=datalib(pl,i,ii,indexpla)*lfg(g);
    );
loop((pl,g,i,ii,indexpla)$(ord(indexpla)=4),
      bplt(pl,g,i,ii)=datalib(pl,i,ii,indexpla)*lfg(g);
    );

Display loplt,upplt,aplt,bplt;

Sets
plt(pl,g,i,ii);
plt(pl,g,i,ii)$(upplt(pl,g,i,ii)>0)=yes;
Display plt;
*storage
Parameters
apls(pl,g,i),bpls(pl,g,i),lopls(pl,g,i),uppls(pl,g,i);

loop((pl,g,i,indexpla)$(ord(indexpla)=1),
      lopls(pl,g,i)=datalic(pl,i,indexpla)*lfg(g);
    );
loop((pl,g,i,indexpla)$(ord(indexpla)=2),
      uppls(pl,g,i)=datalic(pl,i,indexpla)*lfg(g);
    );
loop((pl,g,i,indexpla)$(ord(indexpla)=3),
      apls(pl,g,i)=datalic(pl,i,indexpla)*lfg(g);
    );
loop((pl,g,i,indexpla)$(ord(indexpla)=4),
      bpls(pl,g,i)=datalic(pl,i,indexpla)*lfg(g);
    );

Display lopls,uppls,apls,bpls;

Sets
pls(pl,g,i);
pls(pl,g,i)$(uppls(pl,g,i)>0)=yes;
Display pls;
*delivery
Parameters
apli1(pl,i),apli2(pl,i),bpli1(pl,i),bpli2(pl,i),lopli(pl,i),uppli(pl,i);

loop((pl,g,i,indexplb)$(ord(indexplb)=1),
      lopli(pl,i)=datalid(pl,i,indexplb);
    );
loop((pl,g,i,indexplb)$(ord(indexplb)=2),
      uppli(pl,i)=datalid(pl,i,indexplb);
    );
loop((pl,i,indexplb)$(ord(indexplb)=3),
      apli1(pl,i)=datalid(pl,i,indexplb);
    );
loop((pl,i,indexplb)$(ord(indexplb)=4),
      apli2(pl,i)=datalid(pl,i,indexplb);
    );
loop((pl,i,indexplb)$(ord(indexplb)=5),
      bpli1(pl,i)=datalid(pl,i,indexplb);
    );
loop((pl,i,indexplb)$(ord(indexplb)=6),
      bpli2(pl,i)=datalid(pl,i,indexplb);
    );

Display lopli,uppli,apli1,apli2,bpli1,bpli2;

Sets
pli(pl,i);
pli(pl,i)$(uppli(pl,i)>0)=yes;
Display pli;
*$offtext
************************
Set
gtout(g,i)      Possible hydrogen form from terminal g
gtin(g,i)       Possible hydrogen form into terminal g
gdin(g,i)       Possible hydrogen form into demand in g
hggi(g,gg,i)    Possible hydrogen form between two locations
;
gtout(g,i)=no;
gtin(g,i)=no;
gdin(g,i)=no;
hggi(g,gg,i)=no;

loop((g,i)$(gt(g)),
      loop(ii$(tii(ii,i)),
           if(gtii2(g,ii,i) or gtii3(g,ii,i),
              gtout(g,i)=yes;
            );
        );
    );

loop((g,i)$(gt(g)),
      loop(ii$(tii(i,ii)),
           if(gtii1(g,i,ii) or gtii3(g,i,ii),
              gtin(g,i)=yes;
            );
        );
    );

loop((g,i)$(gd(g)),
      loop(d$(hdi(g,d,i)=1),
              gdin(g,i)=yes;
        );
    );
hggi(g,gg,i)$(hgg(g,gg) and tki(i) and distance(g,gg,'truck')<>-1)=yes;
hggi(g,gg,i)$(hgg(g,gg) and pei(i) and distance(g,gg,'pipe')<>-1)=yes;
hggi(g,gg,i)$(hgg(g,gg) and spi(i) and distance(g,gg,'ship')<>-1)=yes;

Display gtout,gtin,gdin,hggi;

dgg(g,gg,i)$(hggi(g,gg,i) and tki(i))=distance(g,gg,'truck');
dgg(g,gg,i)$(hggi(g,gg,i) and pei(i))=distance(g,gg,'pipe');
dgg(g,gg,i)$(hggi(g,gg,i) and spi(i))=distance(g,gg,'ship');

Display dgg;

Parameters
h2dec(c,t)  h2 demand in country c
h2cup(c,t)  h2 demand upper bound for country c
h2gup(g,t)  h2 demand upper bound for location g
hcc(c,cc)   possible connection between two countries
;
loop((c,cc)$(ord(c)<>ord(cc)),
     loop((g,gg)$(gc(g)=ord(c) and gc(gg)=ord(cc)),
          if(hgg(g,gg),
             hcc(c,cc)=1;
          );
     );
);

loop((c,t),
    h2dec(c,t)=sum((g,d)$(gc(g)=ord(c)),h2de(g,d,t))
);
h2cup(c,t)=h2dec(c,t)+sum(cc$(hcc(c,cc)),h2dec(cc,t));
h2gup(g,t)=sum(c$(ord(c)=gc(g)),h2cup(c,t));

Display h2dec,h2cup,h2gup;

*H2 production******************************************************************
Positive Variables
PRN(g,p,e,i,t)      production capacity in g by pe built in t
PRA(g,p,e,i,t,tt)   production rate in g by p e in tt built in t
PRT(g,p,e,i,t)      production rate in g by p e in t
PR(g,i,t)           production rate in t
;
Integer Variables
PNN(g,p,e,i,t)
;
*lower and upper bounds*********************************************************
PRN.up(g,p,e,i,t)$(gpp(g,p,e,i) and ord(t)=1)=h2gup(g,t)/mincfp(p,e)*1.6;
PRN.up(g,p,e,i,t)$(gpp(g,p,e,i) and ord(t)>1)=(h2gup(g,t)-(h2gup(g,t-1)-h2gup(g,t-ltp(p,e)))*mincfp(p,e))/mincfp(p,e)*1.6;
PRA.up(g,p,e,i,t,tt)$(gpp(g,p,e,i))=h2gup(g,t)*1.6;
PRT.up(g,p,e,i,t)$(gpp(g,p,e,i))=h2gup(g,t)*1.6;
PR.up(g,i,t)$(gp(g))=h2gup(g,t)*1.6;

PNN.up(g,p,e,i,t)$(gpp(g,p,e,i))=ceil(PRN.up(g,p,e,i,t)/maxcp(p,e));
Display PRN.up,PNN.up;
*Fixed value********************************************************************
PRN.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
PRA.fx(g,p,e,i,t,tt)$(not gpp(g,p,e,i) or ord(tt)<ord(t) or ord(tt)>=ord(t)+(ltp(p,e)/card(y)))=0;
PRT.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
PR.fx(g,i,t)$(not gp(g))=0;
loop((g,i)$(gp(g)),
     if(sum((p,e),ccapexp(g,p,e,i))=0,
        PR.fx(g,i,t)=0;
        );
     );

PNN.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
*H2 delivery********************************************************************
Positive Variables
DR(g,gg,i,t)        delivery rate from g to gg by mode i in t
DTT(g,gg,i,t)       delivery rate from g to gg in t
DTD(g,gg,d,i,t)     delivery rate from g to gg in t
CDR(g,gg,t)         CO2 delivery
;
*lower and upper bounds*********************************************************
DR.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and hggi(g,gg,i) and gtout(g,i))=max(h2gup(g,t),h2gup(gg,t))*1.6;
DR.up(g,gg,i,t)$(hgg(g,gg) and ord(g)=ord(gg) and hggi(g,gg,i) and gtout(g,i))=sum(d,h2de(gg,d,t))*1.6;
DTT.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and hggi(g,gg,i) and gtout(g,i))=max(h2gup(g,t),h2gup(gg,t))*1.6;
DTD.up(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i) and hggi(g,gg,i) and gtout(g,i))=h2de(gg,d,t)/(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(1-lossrs(gg,d,i));

Display DR.up,DTT.up,DTD.up;

*Fixed value********************************************************************
DR.fx(g,gg,i,t)$(not hgg(g,gg) or not hggi(g,gg,i))=0;
DR.fx(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and (not dei(i) or not gtout(g,i)))=0;
DTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not dei(i) or not gtout(g,i) or not gtin(gg,i) or not hggi(g,gg,i))=0;
DTD.fx(g,gg,d,i,t)$(not hgg(g,gg) or not hdi(gg,d,i) or not gtout(g,i) or not hggi(g,gg,i))=0;
DTD.fx(g,gg,d,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and not dei(i))=0;
DTD.fx(g,gg,d,i,t)$(hgg(g,gg) and ord(g)=ord(gg) and dgd(gg,d)<>0 and not dei(i))=0;
CDR.fx(g,gg,t)$(not co2gg(g,gg))=0;

Binary Variables
BDR(g,gg,i,t);
*Fixed value********************************************************************
BDR.fx(g,gg,i,t)$(not hgg(g,gg) or not gt(g) or ord(g)=ord(gg) or not dei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

*H2 conditioning****************************************************************
Positive Variables
TRN1(g,i,ii,t)      terminal process nominal capacity in g from i to ii built in t
TRA1(g,i,ii,t,tt)   terminal process rate in g from i to ii in tt built in t
TRT1(g,i,ii,t)      terminal process rate in g from i to ii in t
TRN2(g,i,ii,t)      terminal process nominal capacity in g from i to ii built in t
TRA2(g,i,ii,t,tt)   terminal process rate in g from i to ii in tt built in t
TRT2(g,i,ii,t)      terminal process rate in g from i to ii in t
TRN3(g,i,ii,t)      terminal process nominal capacity in g from i to ii built in t
TRA3(g,i,ii,t,tt)   terminal process rate in g from i to ii in tt built in t
TRT3(g,i,ii,t)      terminal process rate in g from i to ii in t
;
Integer Variables
TNN1(g,i,ii,t)
TNN2(g,i,ii,t)
TNN3(g,i,ii,t)
;
*lower and upper bounds*********************************************************
TRN1.up(g,i,ii,t)$(gtii1(g,i,ii) and ord(t)=1)=h2gup(g,t)/mincfgt(g,i,ii)*1.6;
TRN1.up(g,i,ii,t)$(gtii1(g,i,ii) and ord(t)>1)=(h2gup(g,t)-(h2gup(g,t-1)-h2gup(g,t-ltt(i,ii)))*mincfgt(g,i,ii))/mincfgt(g,i,ii)*1.6;
TRA1.up(g,i,ii,t,tt)$(gtii1(g,i,ii))=h2gup(g,t)*1.6;
TRT1.up(g,i,ii,t)$(gtii1(g,i,ii))=h2gup(g,t)*1.6;
Display TRN1.up,TRA1.up,TRT1.up;
TRN2.up(g,i,ii,t)$(gtii2(g,i,ii) and ord(t)=1)=h2gup(g,t)/mincfgt(g,i,ii)*1.6;
TRN2.up(g,i,ii,t)$(gtii2(g,i,ii) and ord(t)>1)=(h2gup(g,t)-(h2gup(g,t-1)-h2gup(g,t-ltt(i,ii)))*mincfgt(g,i,ii))/mincfgt(g,i,ii)*1.6;
TRA2.up(g,i,ii,t,tt)$(gtii2(g,i,ii))=h2gup(g,t)*1.6;
TRT2.up(g,i,ii,t)$(gtii2(g,i,ii))=h2gup(g,t)*1.6;
Display TRN2.up,TRA2.up,TRT2.up;
TRN3.up(g,i,ii,t)$(gtii3(g,i,ii) and ord(t)=1)=h2gup(g,t)/mincfgt(g,i,ii)*1.6;
TRN3.up(g,i,ii,t)$(gtii3(g,i,ii) and ord(t)>1)=(h2gup(g,t)-(h2gup(g,t-1)-h2gup(g,t-ltt(i,ii)))*mincfgt(g,i,ii))/mincfgt(g,i,ii)*1.6;
TRA3.up(g,i,ii,t,tt)$(gtii3(g,i,ii))=h2gup(g,t)*1.6;
TRT3.up(g,i,ii,t)$(gtii3(g,i,ii))=h2gup(g,t)*1.6;
Display TRN3.up,TRA3.up,TRT3.up;

TNN1.up(g,i,ii,t)$(gtii1(g,i,ii))=ceil(TRN1.up(g,i,ii,t)/maxct(i,ii));
TNN2.up(g,i,ii,t)$(gtii2(g,i,ii))=ceil(TRN2.up(g,i,ii,t)/maxct(i,ii));
TNN3.up(g,i,ii,t)$(gtii3(g,i,ii))=ceil(TRN3.up(g,i,ii,t)/maxct(i,ii));
Display TNN1.up,TNN2.up,TNN3.up;

*Fixed value********************************************************************
TRN1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
TRA1.fx(g,i,ii,t,tt)$(ord(tt)<ord(t) or ord(tt)>=ord(t)+(ltt(i,ii)/card(y)) or not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
TRT1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;

TRN2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
TRA2.fx(g,i,ii,t,tt)$(ord(tt)<ord(t) or ord(tt)>=ord(t)+(ltt(i,ii)/card(y)) or not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
TRT2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;

TRN3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
TRA3.fx(g,i,ii,t,tt)$(ord(tt)<ord(t) or ord(tt)>=ord(t)+(ltt(i,ii)/card(y)) or not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
TRT3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;

TNN1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
TNN2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
TNN3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
*H2 storage*********************************************************************
Positive Variables
SRN(g,i,t)          storage capacity in g by mode i built in t
SRA(g,i,t,tt)       storage rate in g by mode i in tt built in t
SRT(g,i,t)          storage rate in g by mode i in t
;
Integer Variables
SNN(g,i,t)
;
*lower and upper bounds*********************************************************

*Fixed value********************************************************************
SRN.fx(g,i,t)$(not gsi(g,i))=0;
SRA.fx(g,i,t,tt)$(ord(tt)<ord(t) or ord(tt)>=ord(t)+(lts(i)/card(y)) or not gsi(g,i))=0;
SRT.fx(g,i,t)$(not gsi(g,i))=0;

SNN.fx(g,i,t)$(not gsi(g,i))=0;
*Refueling station*********************************************************************
Integer Variables
RSN(g,d,i,t)
RST(g,d,i,t)
;
*lower and upper bounds*********************************************************
RSN.up(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)=1)=ceil(h2de(g,d,t)/(h2rs(g,d,i)*avecfrs(d,t)*(1-lossrs(g,d,i))));
RSN.up(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)>1)=ceil(h2de(g,d,t)/(h2rs(g,d,i)*avecfrs(d,t)*(1-lossrs(g,d,i))))-ceil(h2de(g,d,t-1)/(h2rs(g,d,i)*avecfrs(d,t-1)*(1-lossrs(g,d,i))));
RSN.up(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)>ltrs(d,i))=ceil(h2de(g,d,t)/(h2rs(g,d,i)*avecfrs(d,t)*(1-lossrs(g,d,i))))-ceil(h2de(g,d,t-1)/(h2rs(g,d,i)*avecfrs(d,t-1)*(1-lossrs(g,d,i))))+ceil(h2de(g,d,t-ltrs(d,i))/(h2rs(g,d,i)*avecfrs(d,t-ltrs(d,i))*(1-lossrs(g,d,i))));

RST.up(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1)=ceil(h2de(g,d,t)/(h2rs(g,d,i)*avecfrs(d,t)*(1-lossrs(g,d,i))));

Display RSN.up,RST.up;
*Fixed value********************************************************************
RSN.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;
RST.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;

*H2 Delivery,truck,ship,pipeline************************************************
Integer variables
TKT(g,i,t)
TKN(g,i,t)
TTT(g,i,t)
TTN(g,i,t)
SPT(g,gg,i,t)
SPN(g,gg,i,t)
TKTT(g,gg,i,t)
TKTN(g,gg,i,t)
TKDT(g,gg,d,i,t)
TKDN(g,gg,d,i,t)
TTTT(g,gg,i,t)
TTTN(g,gg,i,t)
TTDT(g,gg,d,i,t)
TTDN(g,gg,d,i,t)
;
Positive variables
PETT(g,gg,i,t)
PETA(g,gg,i,t,tt)
PETN(g,gg,i,t)
PEDT(g,d,i,t)
PEDA(g,d,i,t,tt)
PEDN(g,d,i,t)
;
*lower and upper bounds*********************************************************
TKT.up(g,i,t)$(gt(g) and tki(i) and gtout(g,i))=ceil(sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),DTT.up(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))
+sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),DTD.up(g,gg,d,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i))));
TKN.up(g,i,t)$(gt(g) and tki(i) and gtout(g,i))=TKT.up(g,i,t);
TTT.up(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ttgi(i))=ceil(sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),DTT.up(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))
+sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),DTD.up(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(h2rs(gg,d,i)*avecfrs(d,t))))+TKT.up(g,i,t);
TTT.up(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ttli(i))=TKT.up(g,i,t);
TTN.up(g,i,t)$(gt(g) and tki(i) and gtout(g,i))=TTT.up(g,i,t);

TKTT.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and tki(i) and gtout(g,i) and hggi(g,gg,i))=ceil(DTT.up(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)));
TKTN.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and tki(i) and gtout(g,i) and hggi(g,gg,i))=TKTT.up(g,gg,i,t);
TKDT.up(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and hggi(g,gg,i))=ceil(DTD.up(g,gg,d,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i)));
TKDN.up(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and hggi(g,gg,i))=TKDT.up(g,gg,d,i,t);

TTTT.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and tki(i) and gtout(g,i) and hggi(g,gg,i) and ttgi(i))=ceil(DTT.up(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))+TKTT.up(g,gg,i,t);
TTTT.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and tki(i) and gtout(g,i) and hggi(g,gg,i) and ttli(i))=TKTT.up(g,gg,i,t);
TTTN.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and tki(i) and gtout(g,i) and hggi(g,gg,i))=TTTT.up(g,gg,i,t);
TTDT.up(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and hggi(g,gg,i) and ttgi(i))=ceil(DTD.up(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(h2rs(gg,d,i)*avecfrs(d,t)))+TKDT.up(g,gg,d,i,t);
TTDT.up(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and hggi(g,gg,i) and ttli(i))=TKDT.up(g,gg,d,i,t);
TTDN.up(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and hggi(g,gg,i))=TTDT.up(g,gg,d,i,t);

SPT.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and spi(i) and gtout(g,i) and hggi(g,gg,i))=ceil(DTT.up(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)));
SPN.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and spi(i) and gtout(g,i) and hggi(g,gg,i))=SPT.up(g,gg,i,t);

PETN.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and pei(i) and gtout(g,i) and hggi(g,gg,i))=h2gup(gg,t)*1.6/mincfd(i);
PETA.up(g,gg,i,t,tt)$(hgg(g,gg) and ord(g)<>ord(gg) and pei(i) and gtout(g,i) and hggi(g,gg,i) and (ord(tt)>=ord(t) and ord(tt)<ord(t)+(ltd(i)/card(y))))=h2gup(gg,t)*1.6;
PETT.up(g,gg,i,t)$(hgg(g,gg) and ord(g)<>ord(gg) and pei(i) and gtout(g,i) and hggi(g,gg,i))=h2gup(gg,t)*1.6;
PEDN.up(g,d,i,t)$(hdi(g,d,i) and pei(i))=h2de(g,d,t)*1.6/mincfd(i);
PEDA.up(g,d,i,t,tt)$(hdi(g,d,i) and pei(i) and (ord(tt)>=ord(t) and ord(tt)<ord(t)+(ltd(i)/card(y))))=h2de(g,d,t)*1.6;
PEDT.up(g,d,i,t)$(hdi(g,d,i) and pei(i))=h2de(g,d,t)*1.6;
Display TKT.up,TTT.up;
Display TKTT.up,TTTT.up,TKDT.up,TTDT.up;
Display SPT.up,PETT.up,PEDT.up;

*Fixed value********************************************************************
TKN.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
TKT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
TTN.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
TTT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;

TKTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
TKTN.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
TKDT.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
TKDN.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

TTTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
TTTN.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
TTDT.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
TTDN.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

SPN.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
SPT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

PETN.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
PETA.fx(g,gg,i,t,tt)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
PETA.fx(g,gg,i,t,tt)$(ord(tt)<ord(t) or ord(tt)>=ord(t)+(ltd(i)/card(y)))=0;
PETT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

PEDN.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;
PEDA.fx(g,d,i,t,tt)$(not hdi(g,d,i) or not pei(i))=0;
PEDA.fx(g,d,i,t,tt)$(ord(tt)<ord(t) or ord(tt)>=ord(t)+(ltd(i)/card(y)))=0;
PEDT.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;

*Cost***************************************************************************
Positive Variables
CAPEXP(g,p,e,i,t),ACCAPEXP(g,p,e,i,t),FXOPEXP(g,p,e,i,t),VAOPEXP(g,p,e,i,t),VAOPEXP2(g,p,e,i,t),CO2P2(g,p,e,i,t)
;
Variables
CO2P(g,p,e,i,t)
;
*Fixed value********************************************************************
CAPEXP.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
ACCAPEXP.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
FXOPEXP.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
VAOPEXP.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;
CO2P.fx(g,p,e,i,t)$(not gpp(g,p,e,i))=0;

Positive Variables
CAPEXS(g,i,t),ACCAPEXS(g,i,t),FXOPEXS(g,i,t),VAOPEXS(g,i,t),CO2S(g,i,t)
;
*Fixed value********************************************************************
CAPEXS.fx(g,i,t)$(not gsi(g,i))=0;
ACCAPEXS.fx(g,i,t)$(not gsi(g,i))=0;
FXOPEXS.fx(g,i,t)$(not gsi(g,i))=0;
VAOPEXS.fx(g,i,t)$(not gsi(g,i))=0;
CO2S.fx(g,i,t)$(not gsi(g,i))=0;

Positive Variables
CAPEXRS(g,d,i,t),ACCAPEXRS(g,d,i,t),FXOPEXRS(g,d,i,t),VAOPEXRS(g,d,i,t),CO2RS(g,d,i,t),
CAPEXRSP(g,d,i,t),ACCAPEXRSP(g,d,i,t),FXOPEXRSP(g,d,i,t),VAOPEXRSP(g,d,i,t),CO2RSP(g,d,i,t)
;
*Fixed value********************************************************************
CAPEXRS.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;
ACCAPEXRS.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;
FXOPEXRS.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;
VAOPEXRS.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;
CO2RS.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0)=0;
CO2RSP.fx(g,d,i,t)$(dtype(d)=0 or hdi(g,d,i)=0 or feedrs(g,d,i)=0)=0;
Positive Variables
CAPEXT1(g,i,ii,t),ACCAPEXT1(g,i,ii,t),FXOPEXT1(g,i,ii,t),VAOPEXT1(g,i,ii,t),CO2T1(g,i,ii,t),
CAPEXT2(g,i,ii,t),ACCAPEXT2(g,i,ii,t),FXOPEXT2(g,i,ii,t),VAOPEXT2(g,i,ii,t),CO2T2(g,i,ii,t),
CAPEXT3(g,i,ii,t),ACCAPEXT3(g,i,ii,t),FXOPEXT3(g,i,ii,t),VAOPEXT3(g,i,ii,t),CO2T3(g,i,ii,t)
;
*Fixed value********************************************************************
CAPEXT1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
ACCAPEXT1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
FXOPEXT1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
VAOPEXT1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
CO2T1.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii1(g,i,ii))=0;
CAPEXT2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
ACCAPEXT2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
FXOPEXT2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
VAOPEXT2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
CO2T2.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii2(g,i,ii))=0;
CAPEXT3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
ACCAPEXT3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
FXOPEXT3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
VAOPEXT3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;
CO2T3.fx(g,i,ii,t)$(not gt(g) or not tii(i,ii) or not gtii3(g,i,ii))=0;

Positive Variables
CAPEXTK(g,i,t),ACCAPEXTK(g,i,t),FXOPEXTK(g,i,t),VAOPEXTK(g,i,t),CO2TK(g,i,t)
CAPEXTT(g,i,t),ACCAPEXTT(g,i,t),FXOPEXTT(g,i,t),VAOPEXTt(g,i,t),CO2TT(g,i,t)
CAPEXTKT(g,gg,i,t),ACCAPEXTKT(g,gg,i,t),FXOPEXTKT(g,gg,i,t),VAOPEXTKT(g,gg,i,t),CO2TKT(g,gg,i,t),
CAPEXTTT(g,gg,i,t),ACCAPEXTTT(g,gg,i,t),FXOPEXTTT(g,gg,i,t),VAOPEXTTT(g,gg,i,t),CO2TTT(g,gg,i,t),
CAPEXTKD(g,gg,d,i,t),ACCAPEXTKD(g,gg,d,i,t),FXOPEXTKD(g,gg,d,i,t),VAOPEXTKD(g,gg,d,i,t),CO2TKD(g,gg,d,i,t),
CAPEXTTD(g,gg,d,i,t),ACCAPEXTTD(g,gg,d,i,t),FXOPEXTTD(g,gg,d,i,t),VAOPEXTTD(g,gg,d,i,t),CO2TTD(g,gg,d,i,t)
;
*Fixed value********************************************************************
CAPEXTK.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
ACCAPEXTK.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
FXOPEXTK.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
VAOPEXTK.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
CO2TK.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
CAPEXTT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
ACCAPEXTT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
FXOPEXTT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
VAOPEXTT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;
CO2TT.fx(g,i,t)$(not gt(g) or not tki(i) or not gtout(g,i))=0;

CAPEXTKT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
ACCAPEXTKT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
FXOPEXTKT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
VAOPEXTKT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
CO2TKT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
CAPEXTTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
ACCAPEXTTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
FXOPEXTTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
VAOPEXTTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;
CO2TTT.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not tki(i) or not gtout(g,i))=0;

CAPEXTKD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
ACCAPEXTKD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
FXOPEXTKD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
VAOPEXTKD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
CO2TKD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
CAPEXTTD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
ACCAPEXTTD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
FXOPEXTTD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
VAOPEXTTD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;
CO2TTD.fx(g,gg,d,i,t)$(not hgg(g,gg) or hdi(gg,d,i)<>1 or not tki(i) or not gtout(g,i))=0;

Positive Variables
CAPEXSP(g,gg,i,t),ACCAPEXSP(g,gg,i,t),FXOPEXSP(g,gg,i,t),VAOPEXSP(g,gg,i,t),CO2SP(g,gg,i,t)
;
*Fixed value********************************************************************
CAPEXSP.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
ACCAPEXSP.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
FXOPEXSP.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
VAOPEXSP.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
CO2SP.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not spi(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

Positive Variables
CAPEXPET(g,gg,i,t),ACCAPEXPET(g,gg,i,t),FXOPEXPET(g,gg,i,t),VAOPEXPET(g,gg,i,t),CO2PET(g,gg,i,t)
;
*Fixed value********************************************************************
CAPEXPET.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
ACCAPEXPET.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
FXOPEXPET.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
VAOPEXPET.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;
CO2PET.fx(g,gg,i,t)$(not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i) or not hggi(g,gg,i))=0;

Positive Variables
CAPEXPED(g,d,i,t),ACCAPEXPED(g,d,i,t),FXOPEXPED(g,d,i,t),VAOPEXPED(g,d,i,t),CO2PED(g,d,i,t)
;
*Fixed value********************************************************************
CAPEXPED.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;
ACCAPEXPED.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;
FXOPEXPED.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;
VAOPEXPED.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;
CO2PED.fx(g,d,i,t)$(not hdi(g,d,i) or not pei(i))=0;

Positive Variables
PRNPL(pl,g,p,e,i,t),SRNPL(pl,g,i,t),TRN1PL(pl,g,i,ii,t),TRN2PL(pl,g,i,ii,t),TRN3PL(pl,g,i,ii,t),PETNPL(pl,g,gg,i,t),PEDNPL(pl,g,d,i,t)
;
*lower and upper bounds*********************************************************
PRNPL.up(pl,g,p,e,i,t)$(plp(pl,g,p,e,i) and gpp(g,p,e,i))=upplp(pl,g,p,e,i);
SRNPL.up(pl,g,i,t)$(pls(pl,g,i) and gsi(g,i))=uppls(pl,g,i);
TRN1PL.up(pl,g,i,ii,t)$(plt(pl,g,i,ii) and gtii1(g,i,ii))=upplt(pl,g,i,ii);
TRN2PL.up(pl,g,i,ii,t)$(plt(pl,g,i,ii) and gtii2(g,i,ii))=upplt(pl,g,i,ii);
TRN3PL.up(pl,g,i,ii,t)$(plt(pl,g,i,ii) and gtii3(g,i,ii))=upplt(pl,g,i,ii);
PETNPL.up(pl,g,gg,i,t)$(pli(pl,i) and hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))=uppli(pl,i);
PEDNPL.up(pl,g,d,i,t)$(not hdi(g,d,i) or not pei(i) or not gtout(g,i))=uppli(pl,i);

*Fixed value********************************************************************
PRNPL.fx(pl,g,p,e,i,t)$(not plp(pl,g,p,e,i) or not gpp(g,p,e,i))=0;
SRNPL.fx(pl,g,i,t)$(not pls(pl,g,i) or not gsi(g,i))=0;
TRN1PL.fx(pl,g,i,ii,t)$(not plt(pl,g,i,ii) or not gtii1(g,i,ii))=0;
TRN2PL.fx(pl,g,i,ii,t)$(not plt(pl,g,i,ii) or not gtii2(g,i,ii))=0;
TRN3PL.fx(pl,g,i,ii,t)$(not plt(pl,g,i,ii) or not gtii3(g,i,ii))=0;
PETNPL.fx(pl,g,gg,i,t)$(not pli(pl,i) or not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i))=0;
PEDNPL.fx(pl,g,d,i,t)$(not hdi(g,d,i) or not pei(i) or not gtout(g,i))=0;

Binary Variables
PLGPT(pl,g,p,e,i,t),PLSRN(pl,g,i,t),PLTRN1(pl,g,i,ii,t),PLTRN2(pl,g,i,ii,t),PLTRN3(pl,g,i,ii,t),PLPETN(pl,g,gg,i,t),PLPEDN(pl,g,d,i,t)
;
*Fixed value********************************************************************
PLGPT.fx(pl,g,p,e,i,t)$(not plp(pl,g,p,e,i) or not gpp(g,p,e,i))=0;
SRNPL.fx(pl,g,i,t)$(not pls(pl,g,i) or not gsi(g,i))=0;
PLTRN1.fx(pl,g,i,ii,t)$(not plt(pl,g,i,ii) or not gtii1(g,i,ii))=0;
PLTRN2.fx(pl,g,i,ii,t)$(not plt(pl,g,i,ii) or not gtii2(g,i,ii))=0;
PLTRN3.fx(pl,g,i,ii,t)$(not plt(pl,g,i,ii) or not gtii3(g,i,ii))=0;
PLPETN.fx(pl,g,gg,i,t)$(not pli(pl,i) or not hgg(g,gg) or ord(g)=ord(gg) or not pei(i) or not gtout(g,i))=0;
PLPEDN.fx(pl,g,d,i,t)$(not hdi(g,d,i) or not pei(i) or not gtout(g,i))=0;

Variables
TC,TC2,TCO2,TCO2T(t);

*assumptions********************************************************************
*no direct delivery to demand betweet two countries
DTD.fx(g,gg,d,i,t)$(gc(g)<>gc(gg))=0;
********************************************************************************

*ASEAN********************************
DTD.fx('MY1','MY2','total','CH40P',t)=0;
DTD.fx('MY1','MY3','total','CH40P',t)=0;
DTD.fx('MY1','MY4','total','CH40P',t)=0;
DTD.fx('MY2','MY1','total','CH40P',t)=0;
DTD.fx('MY2','MY3','total','CH40P',t)=0;
DTD.fx('MY2','MY4','total','CH40P',t)=0;
DTD.fx('MY3','MY1','total','CH40P',t)=0;
DTD.fx('MY3','MY2','total','CH40P',t)=0;
DTD.fx('MY3','MY4','total','CH40P',t)=0;
DTD.fx('MY4','MY1','total','CH40P',t)=0;
DTD.fx('MY4','MY2','total','CH40P',t)=0;
DTD.fx('MY4','MY3','total','CH40P',t)=0;

DTD.fx('ID1','ID2','total','CH40P',t)=0;
DTD.fx('ID1','ID3','total','CH40P',t)=0;
DTD.fx('ID1','ID4','total','CH40P',t)=0;
DTD.fx('ID1','ID5','total','CH40P',t)=0;

DTD.fx('ID2','ID1','total','CH40P',t)=0;
DTD.fx('ID2','ID3','total','CH40P',t)=0;
DTD.fx('ID2','ID4','total','CH40P',t)=0;
DTD.fx('ID2','ID5','total','CH40P',t)=0;

DTD.fx('ID3','ID1','total','CH40P',t)=0;
DTD.fx('ID3','ID2','total','CH40P',t)=0;
DTD.fx('ID3','ID4','total','CH40P',t)=0;
DTD.fx('ID3','ID5','total','CH40P',t)=0;

DTD.fx('ID4','ID1','total','CH40P',t)=0;
DTD.fx('ID4','ID2','total','CH40P',t)=0;
DTD.fx('ID4','ID3','total','CH40P',t)=0;
DTD.fx('ID4','ID5','total','CH40P',t)=0;

DTD.fx('ID5','ID1','total','CH40P',t)=0;
DTD.fx('ID5','ID2','total','CH40P',t)=0;
DTD.fx('ID5','ID3','total','CH40P',t)=0;
DTD.fx('ID5','ID4','total','CH40P',t)=0;

DTD.fx('VN2','VN1','total','CH40P',t)=0;
DTD.fx('VN1','VN2','total','CH40P',t)=0;
*ASEAN********************************

*Indonesia***************************
PRN.fx('ID1',p,e,i,t)=0;
PRN.fx('ID1','CGCCS',e,i,t)=0;
PRN.fx('ID1','CG',e,i,t)=0;
PRN.fx('ID1','BG',e,i,t)=0;
PRN.fx('ID1','BGCCS',e,i,t)=0;
PRN.fx('ID1','SMR',e,i,t)=0;
PRN.fx('ID1','SMRCCS',e,i,t)=0;

TRN1.fx('ID1','CH20P','LH2',t)=0;
TRN2.fx('ID1','LH2','LH2S',t)=0;
SPT.fx('ID1','SG1','LH2S',t)=0;
SPN.fx('ID1','SG1','LH2S',t)=0;
DTT.fx('ID1','SG1','LH2S',t)=0;

TRN1.fx('ID1','CH20P','MCH',t)=0;
TRN2.fx('ID1','MCH','MCHS',t)=0;
SPT.fx('ID1','SG1','MCHS',t)=0;
SPN.fx('ID1','SG1','MCHS',t)=0;
DTT.fx('ID1','SG1','MCHS',t)=0;

TRN1.fx('ID1','CH20P','LNH3',t)=0;
TRN2.fx('ID1','LNH3','LNH3S',t)=0;
SPT.fx('ID1','SG1','LNH3S',t)=0;
SPN.fx('ID1','SG1','LNH3S',t)=0;
DTT.fx('ID1','SG1','LNH3S',t)=0;

********************************

*Malaysia***********************
*PRN.fx('MY1',p,e,i,t)=0;
*PRN.fx('MY1','SMRCCS',e,i,t)=0;
PRN.fx('MY1','SMR',e,i,t)=0;

*TRN1.fx('MY1','CH20P','LH2',t)=0;
*TRN2.fx('MY1','LH2','LH2S',t)=0;
*SPT.fx('MY1','SG1','LH2S',t)=0;
*SPN.fx('MY1','SG1','LH2S',t)=0;
*DTT.fx('MY1','SG1','LH2S',t)=0;
TRN2.fx('MY1','LH2','LH2T',t)=0;
TKTT.fx('MY1','SG1','LH2T',t)=0;
TKTN.fx('MY1','SG1','LH2T',t)=0;

TRN1.fx('MY1','CH20P','MCH',t)=0;
TRN2.fx('MY1','MCH','MCHS',t)=0;
SPT.fx('MY1','SG1','MCHS',t)=0;
SPN.fx('MY1','SG1','MCHS',t)=0;
DTT.fx('MY1','SG1','MCHS',t)=0;

TRN1.fx('MY1','CH20P','LNH3',t)=0;
TRN2.fx('MY1','LNH3','LNH3S',t)=0;
SPT.fx('MY1','SG1','LNH3S',t)=0;
SPN.fx('MY1','SG1','LNH3S',t)=0;
DTT.fx('MY1','SG1','LNH3S',t)=0;

TRN3.fx('MY1','CH20P','CH70P',t)=0;
PETT.fx('MY1','SG1','CH70P',t)=0;
PETN.fx('MY1','SG1','CH70P',t)=0;
TRN3.fx('MY1','CH20P','CH540T',t)=0;
TKTT.fx('MY1','SG1','CH540T',t)=0;
TKTN.fx('MY1','SG1','CH540T',t)=0;

*Australia*********************
PRN.fx('AU1',p,e,i,t)=0;
PRN.fx('AU1','WEPEM',e,i,t)=0;
PRN.fx('AU1','WEALK',e,i,t)=0;

TRN1.fx('AU1','CH20P','LH2',t)=0;
TRN2.fx('AU1','LH2','LH2S',t)=0;
SPT.fx('AU1','SG1','LH2S',t)=0;
SPN.fx('AU1','SG1','LH2S',t)=0;
DTT.fx('AU1','SG1','LH2S',t)=0;

TRN1.fx('AU1','CH20P','MCH',t)=0;
TRN2.fx('AU1','MCH','MCHS',t)=0;
SPT.fx('AU1','SG1','MCHS',t)=0;
SPN.fx('AU1','SG1','MCHS',t)=0;
DTT.fx('AU1','SG1','MCHS',t)=0;

TRN1.fx('AU1','CH20P','LNH3',t)=0;
TRN2.fx('AU1','LNH3','LNH3S',t)=0;
SPT.fx('AU1','SG1','LNH3S',t)=0;
SPN.fx('AU1','SG1','LNH3S',t)=0;
DTT.fx('AU1','SG1','LNH3S',t)=0;

********************************

*Singapore**********************
PRN.fx('SG1',p,e,i,t)=0;
PRN.fx('SG1','SMRCCS',e,i,t)=0;
PRN.fx('SG1','SMR',e,i,t)=0;
TKDN.fx('SG1','SG1',d,'CH540T',t)=0;
*TKDN.fx('SG1','SG1',d,'LH2T',t)=0;

TRN2.fx('SG1','MCH','CH40P',t)=0;
TRN2.fx('SG1','MCH','CH540T',t)=0;

*TRN2.fx('SG1','LH2','CH40P',t)=0;
*TRN2.fx('SG1','LH2','LH2T',t)=0;

TRN2.fx('SG1','LNH3','CH40P',t)=0;
TRN2.fx('SG1','LNH3','CH540T',t)=0;

TRN3.fx('SG1','CH70P','CH40P',t)=0;
TRN3.fx('SG1','CH70P','CH540T',t)=0;

PEDN.fx('SG1','transport1','CH40P',t)=0;
PEDN.fx('SG1','transport2','CH40P',t)=0;
PEDN.fx('SG1','transport1','LNH3P',t)=0;
PEDN.fx('SG1','transport2','LNH3P',t)=0;
*PEDN.fx('SG1','power','CH40P',t)=0;
*PEDN.fx('SG1','industry','CH40P',t)=0;
PEDN.fx('SG1','power','LNH3P',t)=0;
PEDN.fx('SG1','industry','LNH3P',t)=0;
*******************************

Equations
pme1a,pme1b,pme1c,pme2a,pme2b
ple1a,ple1b,ple1c
pcme1a
tme1a,tme1b,tme1c,tme1d,tme1e,tme1f,tme1g,tme1h,tme1i,tme2a,tme2b,tme2c,tme3a,tme3b,tme3c
tle1a,tle1b,tle1c,tle2a,tle2b,tle2c,tle3a,tle3b,tle3c
dme1a,dme2a,dme3a,dme4a
dle1a,dle1b,dle1c,dle2a
sme1a,sme1b,sme1c,sme2a,sme2b,sle1a,sle1b,sle1c
rse1a,rse1b,rse2a,rse2b
*rspe1a,rspe1b,rspe2a,rspe2b

dtkte1a,dtkte1b,dtkte1c,dtkte1d
dttte1a,dttte1b,dttte1c,dttte1d,dttte1e
dtkde1a,dtkde1b,dtkde1c,dtkde1d
dttde1a,dttde1b,dttde1c,dttde1d,dttde1e
dspe1a,dspe1b,dspe1c
dpee1a,dpee1b,dpee1c,dpee1d,dpee2,dpee3a,dpee3b,dpee3c,dpee3d,dpee4

npcoste1
pcoste1a,pcoste1b,pcoste1c,pcoste1d,pcoste1e,pcoste1f,pcoste1g
pcoste2a,pcoste2b,pcoste3,pcoste4,pcoste5,pcoste6
scoste1a,scoste1b,scoste1c,scoste1d,scoste1e,scoste1e2,scoste1f,scoste1g
scoste2a,scoste2b,scoste3,scoste4
rscoste1a,rscoste1b,rscoste1c,rscoste2a,rscoste2b,rscoste3,rscoste4
rscoste5a,rscoste5b,rscoste5c,rscoste6a,rscoste6b,rscoste7,rscoste8
rspcoste1a,rspcoste1b,rspcoste1c,rspcoste2a,rspcoste2b,rspcoste3,rspcoste4

t1coste1a,t1coste1b,t1coste1c,t1coste1d,t1coste1e,t1coste1f,t1coste1g,t1coste2a,t1coste2b,t1coste3,t1coste4
t2coste1a,t2coste1b,t2coste1c,t2coste1d,t2coste1e,t2coste1f,t2coste1g,t2coste2a,t2coste2b,t2coste3,t2coste4
t3coste1a,t3coste1b,t3coste1c,t3coste1d,t3coste1e,t3coste1f,t3coste1g,t3coste2a,t3coste2b,t3coste3,t3coste4

dtktcoste1a,dtktcoste1b,dtktcoste1c,dtktcoste2a,dtktcoste2b,dtktcoste3,dtktcoste4
dtttcoste1a,dtttcoste1b,dtttcoste1c,dtttcoste2a,dtttcoste2b,dtttcoste3,dtttcoste4
dtkdcoste1a,dtkdcoste1b,dtkdcoste1c,dtkdcoste2a,dtkdcoste2b,dtkdcoste3,dtkdcoste4
dttdcoste1a,dttdcoste1b,dttdcoste1c,dttdcoste2a,dttdcoste2b,dttdcoste3,dttdcoste4
dspcoste1a,dspcoste1b,dspcoste1c,dspcoste2a,dspcoste2b,dspcoste3,dspcoste4
dpecoste1a,dpecoste1b,dpecoste1c,dpecoste1d,dpecoste1e,dpecoste1f,dpecoste1g,dpecoste2a,dpecoste2b,dpecoste3,dpecoste4
dpedcoste1a,dpedcoste1b,dpedcoste1c,dpedcoste1d,dpedcoste1e,dpedcoste1f,dpedcoste1g,dpedcoste2a,dpedcoste2b,dpedcoste3,dpedcoste4

obje1,obje1a,obje2,obje2a,obje2b
;
pme1a(g,p,e,i,t,tt)$(gpp(g,p,e,i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltp(p,e)))..                     PRA(g,p,e,i,t,tt)=l=maxcfp(p,e)*PRN(g,p,e,i,t);
pme1b(g,p,e,i,t,tt)$(gpp(g,p,e,i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltp(p,e)))..                     PRA(g,p,e,i,t,tt)=g=mincfp(p,e)*PRN(g,p,e,i,t);
pme1c(g,p,e,i,t,tt)$(gpp(g,p,e,i) and ord(tt)>=ord(t)+ltp(p,e) and ord(tt)<(ord(t)+ltp(p,e)/card(y)))..    PRA(g,p,e,i,t,tt)=e=maxcfp(p,e)*PRN(g,p,e,i,t);
pme2a(g,p,e,i,t)$(gpp(g,p,e,i))..                                                                   PRT(g,p,e,i,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltp(p,e)/card(y)))),PRA(g,p,e,i,tt,t));
pme2b(g,i,t)$(gp(g))..                                                                              sum((p,e)$(gpp(g,p,e,i)),PRT(g,p,e,i,t))=e=PR(g,i,t);

ple1a(g,p,e,i,t)$(gpp(g,p,e,i))..                                                                   PRN(g,p,e,i,t)=g=mincp(p,e)*PNN(g,p,e,i,t);
ple1b(g,p,e,i,t)$(gpp(g,p,e,i))..                                                                   PRN(g,p,e,i,t)=l=maxcp(p,e)*PNN(g,p,e,i,t);
ple1c(g,p,e,i,t)$(gpp(g,p,e,i))..                                                                   PRN(g,p,e,i,t)=g=maxcp(p,e)*(PNN(g,p,e,i,t)-1);

pcme1a(g,t)$(gp(g))..                                                                               sum((p,e,i)$(gpp(g,p,e,i)),PRT(g,p,e,i,t)*cco2(g,p,e,i))=e=sum((gg)$(co2gg(g,gg)),CDR(g,gg,t));

tme1a(g,i,ii,t,tt)$(gtii1(g,i,ii) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltt(i,ii)))..                     TRA1(g,i,ii,t,tt)=l=maxcfgt(g,i,ii)*TRN1(g,i,ii,t);
tme1b(g,i,ii,t,tt)$(gtii1(g,i,ii) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltt(i,ii)))..                     TRA1(g,i,ii,t,tt)=g=mincfgt(g,i,ii)*TRN1(g,i,ii,t);
tme1c(g,i,ii,t,tt)$(gtii1(g,i,ii) and ord(tt)>=ord(t)+ltt(i,ii) and ord(tt)<(ord(t)+ltt(i,ii)/card(y)))..   TRA1(g,i,ii,t,tt)=e=maxcfgt(g,i,ii)*TRN1(g,i,ii,t);
tme1d(g,i,ii,t,tt)$(gtii2(g,i,ii) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltt(i,ii)))..                     TRA2(g,i,ii,t,tt)=l=maxcfgt(g,i,ii)*TRN2(g,i,ii,t);
tme1e(g,i,ii,t,tt)$(gtii2(g,i,ii) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltt(i,ii)))..                     TRA2(g,i,ii,t,tt)=g=mincfgt(g,i,ii)*TRN2(g,i,ii,t);
tme1f(g,i,ii,t,tt)$(gtii2(g,i,ii) and ord(tt)>=ord(t)+ltt(i,ii) and ord(tt)<(ord(t)+ltt(i,ii)/card(y)))..   TRA2(g,i,ii,t,tt)=e=maxcfgt(g,i,ii)*TRN2(g,i,ii,t);
tme1g(g,i,ii,t,tt)$(gtii3(g,i,ii) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltt(i,ii)))..                     TRA3(g,i,ii,t,tt)=l=maxcfgt(g,i,ii)*TRN3(g,i,ii,t);
tme1h(g,i,ii,t,tt)$(gtii3(g,i,ii) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltt(i,ii)))..                     TRA3(g,i,ii,t,tt)=g=mincfgt(g,i,ii)*TRN3(g,i,ii,t);
tme1i(g,i,ii,t,tt)$(gtii3(g,i,ii) and ord(tt)>=ord(t)+ltt(i,ii) and ord(tt)<(ord(t)+ltt(i,ii)/card(y)))..   TRA3(g,i,ii,t,tt)=e=maxcfgt(g,i,ii)*TRN3(g,i,ii,t);

tme2a(g,i,ii,t)$(gtii1(g,i,ii))..           TRT1(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA1(g,i,ii,tt,t));
tme2b(g,i,ii,t)$(gtii2(g,i,ii))..           TRT2(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA2(g,i,ii,tt,t));
tme2c(g,i,ii,t)$(gtii3(g,i,ii))..           TRT3(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA3(g,i,ii,tt,t));

tme3a(g,i,t)$(gt(g) and gsi(g,i))..         sum((ii)$(gtii1(g,ii,i)),TRT1(g,ii,i,t)*(1-losst1(g,ii,i)))=e=sum((ii)$(gtii2(g,i,ii)),TRT2(g,i,ii,t));
tme3b(g,i,ii,t)$(gtii2(g,i,ii))..           sum((iii)$(gtii1(g,iii,i)),TRT1(g,iii,i,t)*(1-losst1(g,iii,i)))=g=TRT2(g,i,ii,t);
tme3c(g,i,t)$(gt(g) and gtin(g,i))..        sum((gg)$(hgg(gg,g) and dgg(gg,g,i)<>0),DTT(gg,g,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000)))+PR(g,i,t)=e=sum((ii)$(gtii1(g,i,ii)),TRT1(g,i,ii,t))+sum((ii)$(gtii3(g,i,ii)),TRT3(g,i,ii,t));

tle1a(g,i,ii,t)$(gtii1(g,i,ii))..           TRN1(g,i,ii,t)=g=minct(i,ii)*TNN1(g,i,ii,t);
tle1b(g,i,ii,t)$(gtii1(g,i,ii))..           TRN1(g,i,ii,t)=l=maxct(i,ii)*TNN1(g,i,ii,t);
tle1c(g,i,ii,t)$(gtii1(g,i,ii))..           TRN1(g,i,ii,t)=g=maxct(i,ii)*(TNN1(g,i,ii,t)-1);
tle2a(g,i,ii,t)$(gtii2(g,i,ii))..           TRN2(g,i,ii,t)=g=minct(i,ii)*TNN2(g,i,ii,t);
tle2b(g,i,ii,t)$(gtii2(g,i,ii))..           TRN2(g,i,ii,t)=l=maxct(i,ii)*TNN2(g,i,ii,t);
tle2c(g,i,ii,t)$(gtii2(g,i,ii))..           TRN2(g,i,ii,t)=g=maxct(i,ii)*(TNN2(g,i,ii,t)-1);
tle3a(g,i,ii,t)$(gtii3(g,i,ii))..           TRN3(g,i,ii,t)=g=minct(i,ii)*TNN3(g,i,ii,t);
tle3b(g,i,ii,t)$(gtii3(g,i,ii))..           TRN3(g,i,ii,t)=l=maxct(i,ii)*TNN3(g,i,ii,t);
tle3c(g,i,ii,t)$(gtii3(g,i,ii))..           TRN3(g,i,ii,t)=g=maxct(i,ii)*(TNN3(g,i,ii,t)-1);

dme1a(g,i,t)$(gt(g) and gtout(g,i))..                                       sum((gg)$(hgg(g,gg)),DR(g,gg,i,t))=e=sum((ii)$(gtii2(g,ii,i)),TRT2(g,ii,i,t)*(1-losst2(g,ii,i)))+sum(ii$(gtii3(g,ii,i)),TRT3(g,ii,i,t)*(1-losst3(g,ii,i)));
dme2a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and dei(i) and gtout(g,i))..    DR(g,gg,i,t)=e=DTT(g,gg,i,t)+sum(d$(hdi(gg,d,i)),DTD(g,gg,d,i,t));
dme3a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)=0 and gtout(g,i))..                DR(g,gg,i,t)=e=sum(d$(hdi(gg,d,i)),DTD(g,gg,d,i,t));
dme4a(g,d,t)$(gd(g))..                                                      h2de(g,d,t)=l=sum((gg,i)$(hgg(gg,g) and hdi(g,d,i)=1),DTD(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000))*(1-lossrs(g,d,i)))
                                                                                         +sum(i$(hdi(g,d,i)=1),RST(g,d,i,t)*avecfrs(d,t)*feedrs(g,d,i)*(1-lossrs(g,d,i)));
*                                                                                       +sum(i$(hdi(g,d,i)=1 and feedrs(g,d,i)<>0),RSP(g,d,i,t)*(1-lossrs(g,d,i)))
dle1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and gtout(g,i))..                                       DR(g,gg,i,t)=l=30000*BDR(g,gg,i,t);
dle1b(g,gg,i,t)$(hgg(g,gg) and hgg(gg,g) and dgg(g,gg,i)<>0 and gtout(g,i) and gtout(gg,i))..         BDR(g,gg,i,t)+BDR(gg,g,i,t)=l=1;
dle1c(g,gg,ggg,i,t)$(hgg(g,gg) and hgg(gg,ggg) and hgg(ggg,g) and dgg(g,gg,i)<>0 and dgg(gg,ggg,i)<>0 and dgg(ggg,g,i)<>0 and gtout(g,i) and gtout(gg,i) and gtout(ggg,i))..
                                                                                                    BDR(g,gg,i,t)+BDR(gg,ggg,i,t)+BDR(ggg,g,i,t)=l=2;
dle2a(g,gg,d,i,t)$(hgg(g,gg) and gd(gg) and hdi(gg,d,i)=1 and gtout(g,i))..                         DTD(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*(1-lossrs(gg,d,i))=l=h2de(gg,d,t)*hdi(gg,d,i);

sme1a(g,i,t,tt)$(gsi(g,i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+lts(i)))..                     SRA(g,i,t,tt)=l=maxcfs(i)*SRN(g,i,t);
sme1b(g,i,t,tt)$(gsi(g,i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+lts(i)))..                     SRA(g,i,t,tt)=g=mincfs(i)*SRN(g,i,t);
sme1c(g,i,t,tt)$(gsi(g,i) and ord(tt)>=ord(t)+lts(i) and ord(tt)<(ord(t)+lts(i)/card(y)))..      SRA(g,i,t,tt)=e=maxcfs(i)*SRN(g,i,t);
sme2a(g,i,t)$(gsi(g,i))..                                                                   SRT(g,i,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(lts(i)/card(y)))),SRA(g,i,tt,t));
sme2b(g,i,t)$(gsi(g,i))..                                                                   SRT(g,i,t)=e=stt(g,i)*sum(ii$(gtii2(g,i,ii)),TRT2(g,i,ii,t));

sle1a(g,i,t)$(gsi(g,i))..                                                                   SRN(g,i,t)=g=mincs(i)*SNN(g,i,t);
sle1b(g,i,t)$(gsi(g,i))..                                                                   SRN(g,i,t)=l=maxcs(i)*SNN(g,i,t);
sle1c(g,i,t)$(gsi(g,i))..                                                                   SRN(g,i,t)=g=maxcs(i)*(SNN(g,i,t)-1);

rse1a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)=1)..        RST(g,d,i,t)=e=RSN(g,d,i,t);
rse1b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)>1)..        RST(g,d,i,t)=e=RST(g,d,i,t-1)+RSN(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),RSN(g,d,i,tt));
rse2a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1)..                     RST(g,d,i,t)*h2rs(g,d,i)*avecfrs(d,t)=g=sum((gg)$(hgg(gg,g)),DTD(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)));
*rse2b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1)..                     (RST(g,d,i,t)-1)*h2rs(g,d,i)*avecfrs(d,t)=l=sum((gg)$(hgg(gg,g)),DTD(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)));

*rspe1a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                     RSPN(g,d,i,t)=e=RSN(g,d,i,t)*feedrs(g,d,i);
*rspe1b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0 and ord(t)=1)..        RSPT(g,d,i,t)=e=RSPN(g,d,i,t);
*rspe1c(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0 and ord(t)>1)..        RSPT(g,d,i,t)=e=RSPT(g,d,i,t-1)+RSPN(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),RSPT(g,d,i,tt));
*rspe1d(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                     RSPA(g,d,i,t)=l=sum(i$(hdi(g,d,i)=1 and feedrs(g,d,i)<>0),RST(g,d,i,t)*avecfrs(d,t)*feedrs(g,d,i));

dtkte1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                  TKTT(g,gg,i,t)=g=DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i));                                                                                              
dtkte1b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                  TKTT(g,gg,i,t)-1=l=DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i));
dtkte1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)=1)..     TKTT(g,gg,i,t)=e=TKTN(g,gg,i,t);
dtkte1d(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)>1)..     TKTT(g,gg,i,t)=e=TKTT(g,gg,i,t-1)+TKTN(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),TKTN(g,gg,i,tt));

dttte1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ttgi(i))..      TTTT(g,gg,i,t)=g=DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i))+TKTT(g,gg,i,t);
dttte1b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ttgi(i))..      TTTT(g,gg,i,t)-1=l=DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i))+TKTT(g,gg,i,t);
dttte1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ttli(i))..      TTTT(g,gg,i,t)=e=TKTT(g,gg,i,t);
dttte1d(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)=1)..     TTTT(g,gg,i,t)=e=TTTN(g,gg,i,t);
dttte1e(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)>1)..     TTTT(g,gg,i,t)=e=TTTT(g,gg,i,t-1)+TTTN(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),TTTN(g,gg,i,tt));

dtkde1a(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..               TKDT(g,gg,d,i,t)=g=DTD(g,gg,d,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i));                                                                                           
dtkde1b(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..               TKDT(g,gg,d,i,t)-1=l=DTD(g,gg,d,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i));
dtkde1c(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)=1)..  TKDT(g,gg,d,i,t)=e=TKDN(g,gg,d,i,t);
dtkde1d(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)>1)..  TKDT(g,gg,d,i,t)=e=TKDT(g,gg,d,i,t-1)+TKDN(g,gg,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),TKDN(g,gg,d,i,tt));

dttde1a(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ttgi(i))..   TTDT(g,gg,d,i,t)=g=DTD(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(h2rs(gg,d,i)*avecfrs(d,t))+TKDT(g,gg,d,i,t);
dttde1b(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ttgi(i))..   TTDT(g,gg,d,i,t)-1=l=DTD(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(h2rs(gg,d,i)*avecfrs(d,t))+TKDT(g,gg,d,i,t);
dttde1c(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ttli(i))..   TTDT(g,gg,d,i,t)=e=TKDT(g,gg,d,i,t);
dttde1d(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)=1)..  TTDT(g,gg,d,i,t)=e=TTDN(g,gg,d,i,t);
dttde1e(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)>1)..  TTDT(g,gg,d,i,t)=e=TTDT(g,gg,d,i,t-1)+TTDN(g,gg,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),TTDN(g,gg,d,i,tt));

dspe1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i))..                   SPT(g,gg,i,t)=g=DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i));
dspe1b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i)  and gtout(g,i)and ord(t)=1)..      SPT(g,gg,i,t)=e=SPN(g,gg,i,t);
dspe1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i)  and gtout(g,i)and ord(t)>1)..      SPT(g,gg,i,t)=e=SPT(g,gg,i,t-1)+SPN(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),SPN(g,gg,i,tt));

dpee1a(g,gg,i,t,tt)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltd(i)))..                 PETA(g,gg,i,t,tt)=l=maxcfd(i)*PETN(g,gg,i,t);
dpee1b(g,gg,i,t,tt)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltd(i)))..                 PETA(g,gg,i,t,tt)=g=mincfd(i)*PETN(g,gg,i,t);
dpee1c(g,gg,i,t,tt)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(tt)>=ord(t)+ltd(i) and ord(tt)<(ord(t)+ltd(i)/card(y)))..  PETA(g,gg,i,t,tt)=e=maxcfd(i)*PETN(g,gg,i,t);
dpee1d(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                                                               PETT(g,gg,i,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltd(i)/card(y)))),PETA(g,gg,i,tt,t));
dpee2(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                                                                PETT(g,gg,i,t)=e=DTT(g,gg,i,t)+sum(d$(hdi(gg,d,i)),DTD(g,gg,d,i,t));

dpee3a(g,d,i,t,tt)$(hdi(g,d,i) and pei(i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltd(i)))..                 PEDA(g,d,i,t,tt)=l=maxcfd(i)*PEDN(g,d,i,t);
dpee3b(g,d,i,t,tt)$(hdi(g,d,i) and pei(i) and ord(tt)>=ord(t) and ord(tt)<(ord(t)+ltd(i)))..                 PEDA(g,d,i,t,tt)=g=mincfd(i)*PEDN(g,d,i,t);
dpee3c(g,d,i,t,tt)$(hdi(g,d,i) and pei(i) and ord(tt)>=ord(t)+ltd(i) and ord(tt)<(ord(t)+ltd(i)/card(y)))..  PEDA(g,d,i,t,tt)=e=maxcfd(i)*PEDN(g,d,i,t);
dpee3d(g,d,i,t)$(hdi(g,d,i) and pei(i))..                                                               PEDT(g,d,i,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltd(i)/card(y)))),PEDA(g,d,i,tt,t));
dpee4(g,d,i,t)$(hdi(g,d,i) and pei(i))..                                                                PEDT(g,d,i,t)=e=sum(gg$(hgg(gg,g)),DTD(gg,g,d,i,t));

npcoste1(g,p,e,i,t)$(gpp(g,p,e,i))..      CAPEXP(g,p,e,i,t)=e=crp(p,e,t)*(ccapexp(g,p,e,i)*(PRN(g,p,e,i,t)/(PNN(g,p,e,i,t)+1e-6)/h2p(g,p,e,i)+1e-6)**sf(p,e));

pcoste1a(pl,g,p,e,i,t)$(gpp(g,p,e,i) and plp(pl,g,p,e,i))..     PRNPL(pl,g,p,e,i,t)=l=upplp(pl,g,p,e,i)*PLGPT(pl,g,p,e,i,t);
pcoste1b(pl,g,p,e,i,t)$(gpp(g,p,e,i) and plp(pl,g,p,e,i))..     PRNPL(pl,g,p,e,i,t)=g=loplp(pl,g,p,e,i)*PLGPT(pl,g,p,e,i,t);
pcoste1c(g,p,e,i,t)$(gpp(g,p,e,i))..                            PRN(g,p,e,i,t)=e=sum(pl$(plp(pl,g,p,e,i)),PRNPL(pl,g,p,e,i,t));
pcoste1d(g,p,e,i,t)$(gpp(g,p,e,i))..                            sum(pl$(plp(pl,g,p,e,i)),PLGPT(pl,g,p,e,i,t))=l=1;
pcoste1e(g,p,e,i,t)$(gpp(g,p,e,i))..                            CAPEXP(g,p,e,i,t)=e=crp(p,e,t)*sum(pl$(plp(pl,g,p,e,i)),aplp(pl,g,p,e,i)*PRNPL(pl,g,p,e,i,t)+bplp(pl,g,p,e,i)*PLGPT(pl,g,p,e,i,t));
pcoste1f(g,p,e,i,t)$(gpp(g,p,e,i) and ord(t)=1)..               ACCAPEXP(g,p,e,i,t)=e=afp(g,p,e)*CAPEXP(g,p,e,i,t);
pcoste1g(g,p,e,i,t)$(gpp(g,p,e,i) and ord(t)>1)..               ACCAPEXP(g,p,e,i,t)=e=ACCAPEXP(g,p,e,i,t-1)+afp(g,p,e)*(CAPEXP(g,p,e,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltp(p,e)/card(y))),CAPEXP(g,p,e,i,tt)));

pcoste2a(g,p,e,i,t)$(gpp(g,p,e,i) and ord(t)=1)..               FXOPEXP(g,p,e,i,t)=e=cfxopexp(g,p,e,i)*CAPEXP(g,p,e,i,t);
pcoste2b(g,p,e,i,t)$(gpp(g,p,e,i) and ord(t)>1)..               FXOPEXP(g,p,e,i,t)=e=FXOPEXP(g,p,e,i,t-1)+cfxopexp(g,p,e,i)*(CAPEXP(g,p,e,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltp(p,e)/card(y))),CAPEXP(g,p,e,i,tt)));
pcoste3(g,p,e,i,t)$(gpp(g,p,e,i))..                             VAOPEXP(g,p,e,i,t)=e=PRT(g,p,e,i,t)*(feedp(g,p,e,i)*365*fsp(g,e,t)+cco2(g,p,e,i)*365*co2d(g,t))/1e6
                                                                            +sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltp(p,e)/card(y)))),PRA(g,p,e,i,tt,t)*erp(p,e,tt)*powerp(g,p,e,i))*365*ep(g,t)/1e6
                                                                            +(sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltp(p,e)/card(y)))),PRA(g,p,e,i,tt,t)*erp(p,e,tt)*powerp(g,p,e,i)*co2elec(g,t))+PRT(g,p,e,i,t)*(max(0,eco2(g,p,e,i))))*365*co2t(g,t)/1e6;
pcoste4(g,p,e,i,t)$(gpp(g,p,e,i))..                             CO2P(g,p,e,i,t)=e=PRT(g,p,e,i,t)*(eco2(g,p,e,i)+powerp(g,p,e,i)*co2elec(g,t))*365;
pcoste5(g,p,e,i,t)$(gpp(g,p,e,i))..                             CO2P2(g,p,e,i,t)=e=PRT(g,p,e,i,t)*fsp(g,e,t)*0*365;
pcoste6(g,p,e,i,t)$(gpp(g,p,e,i))..                             VAOPEXP2(g,p,e,i,t)=e=CO2P2(g,p,e,i,t)*co2t(g,t)/1e6;

scoste1a(pl,g,i,t)$(gsi(g,i) and pls(pl,g,i))..     SRNPL(pl,g,i,t)=l=uppls(pl,g,i)*PLSRN(pl,g,i,t);
scoste1b(pl,g,i,t)$(gsi(g,i) and pls(pl,g,i))..     SRNPL(pl,g,i,t)=g=lopls(pl,g,i)*PLSRN(pl,g,i,t);
scoste1c(g,i,t)$(gsi(g,i))..                        SRN(g,i,t)=e=sum(pl$(pls(pl,g,i)),SRNPL(pl,g,i,t));
scoste1d(g,i,t)$(gsi(g,i))..                        sum(pl$(pls(pl,g,i)),PLSRN(pl,g,i,t))=l=1;
scoste1e(g,i,t)$(gsi(g,i) and sum(pl$(pls(pl,g,i)),ord(pl))>1)..                        CAPEXS(g,i,t)=e=crs(i,t)*sum(pl$(pls(pl,g,i)),apls(pl,g,i)*SRNPL(pl,g,i,t)+bpls(pl,g,i)*PLSRN(pl,g,i,t));
scoste1e2(g,i,t)$(gsi(g,i) and sum(pl$(pls(pl,g,i)),ord(pl))=1)..                       CAPEXS(g,i,t)=e=crs(i,t)*SRN(g,i,t)*sum(pl$(pls(pl,g,i)),apls(pl,g,i))+SNN(g,i,t)*sum(pl$(pls(pl,g,i)),bpls(pl,g,i));

scoste1f(g,i,t)$(gsi(g,i) and ord(t)=1)..           ACCAPEXS(g,i,t)=e=afs(g,i)*CAPEXS(g,i,t);
scoste1g(g,i,t)$(gsi(g,i) and ord(t)>1)..           ACCAPEXS(g,i,t)=e=ACCAPEXS(g,i,t-1)+afs(g,i)*(CAPEXS(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-lts(i)/card(y))),CAPEXS(g,i,tt)));
scoste2a(g,i,t)$(gsi(g,i) and ord(t)=1)..           FXOPEXS(g,i,t)=e=cfxopexs(g,i)*CAPEXS(g,i,t);
scoste2b(g,i,t)$(gsi(g,i) and ord(t)>1)..           FXOPEXS(g,i,t)=e=FXOPEXS(g,i,t-1)+cfxopexs(g,i)*(CAPEXS(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-lts(i)/card(y))),CAPEXS(g,i,tt)));
scoste3(g,i,t)$(gsi(g,i))..                         VAOPEXS(g,i,t)=e=0;
scoste4(g,i,t)$(gsi(g,i))..                         CO2S(g,i,t)=e=0;

rscoste1a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0)..                  CAPEXRS(g,d,i,t)=e=ccapexrs(g,d,i)*crrs(d,i,t)*RSN(g,d,i,t);
rscoste1b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0 and ord(t)=1)..     ACCAPEXRS(g,d,i,t)=e=afrs(g,d,i)*CAPEXRS(g,d,i,t);
rscoste1c(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0 and ord(t)>1)..     ACCAPEXRS(g,d,i,t)=e=ACCAPEXRS(g,d,i,t-1)+afrs(g,d,i)*(CAPEXRS(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),CAPEXRS(g,d,i,tt)));
rscoste2a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0 and ord(t)=1)..     FXOPEXRS(g,d,i,t)=e=cfxopexrs(g,d,i)*CAPEXRS(g,d,i,t);
rscoste2b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0 and ord(t)>1)..     FXOPEXRS(g,d,i,t)=e=FXOPEXRS(g,d,i,t-1)+cfxopexrs(g,d,i)*(CAPEXRS(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),CAPEXRS(g,d,i,tt)));
rscoste3(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0)..                   VAOPEXRS(g,d,i,t)=e=sum((gg)$(hgg(gg,g)),DTD(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)))*powerrs(g,d,i)*365*ep(g,t)/1e6+CO2RS(g,d,i,t)*co2t(g,t)/1e6;
rscoste4(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)=0)..                   CO2RS(g,d,i,t)=e=sum((gg)$(hgg(gg,g)),DTD(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)))*powerrs(g,d,i)*co2elec(g,t)*365;

rscoste5a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                 CAPEXRS(g,d,i,t)=e=ccapexrs(g,d,i)*crrs(d,i,t)*RSN(g,d,i,t);
rscoste5b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)=1 and feedrs(g,d,i)<>0)..    ACCAPEXRS(g,d,i,t)=e=afrs(g,d,i)*CAPEXRS(g,d,i,t);
rscoste5c(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)>1 and feedrs(g,d,i)<>0)..    ACCAPEXRS(g,d,i,t)=e=ACCAPEXRS(g,d,i,t-1)+afrs(g,d,i)*(CAPEXRS(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),CAPEXRS(g,d,i,tt)));
rscoste6a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)=1 and feedrs(g,d,i)<>0)..    FXOPEXRS(g,d,i,t)=e=cfxopexrs(g,d,i)*CAPEXRS(g,d,i,t);
rscoste6b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and ord(t)>1 and feedrs(g,d,i)<>0)..    FXOPEXRS(g,d,i,t)=e=FXOPEXRS(g,d,i,t-1)+cfxopexrs(g,d,i)*(CAPEXRS(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),CAPEXRS(g,d,i,tt)));
rscoste7(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                  VAOPEXRS(g,d,i,t)=e=  sum(tt$(ord(tt)<=ord(t) and ord(tt)>(ord(t)-ltrs(d,i)/card(y))),RSN(g,d,i,tt)*feedrs(g,d,i)*avecfrs(d,t))  *powerrs(g,d,i)*365*ep(g,t)/1e6+CO2RS(g,d,i,t)*co2t(g,t)/1e6;
rscoste8(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                  CO2RS(g,d,i,t)=e=     sum(tt$(ord(tt)<=ord(t) and ord(tt)>(ord(t)-ltrs(d,i)/card(y))),RSN(g,d,i,tt)*feedrs(g,d,i)*avecfrs(d,t))   *powerrs(g,d,i)*co2elec(g,t)*365;

rspcoste1a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                CAPEXRSP(g,d,i,t)=e=ccapexwe(t)*RSN(g,d,i,t)*feedrs(g,d,i);
rspcoste1b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0 and ord(t)=1)..   ACCAPEXRSP(g,d,i,t)=e=afrs(g,d,i)*CAPEXRSP(g,d,i,t);
rspcoste1c(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0 and ord(t)>1)..   ACCAPEXRSP(g,d,i,t)=e=ACCAPEXRSP(g,d,i,t-1)+afrs(g,d,i)*(CAPEXRSP(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),CAPEXRSP(g,d,i,tt)));
rspcoste2a(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0 and ord(t)=1)..   FXOPEXRSP(g,d,i,t)=e=0.03*CAPEXRSP(g,d,i,t);
rspcoste2b(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0 and ord(t)>1)..   FXOPEXRSP(g,d,i,t)=e=FXOPEXRSP(g,d,i,t-1)+0.03*(CAPEXRSP(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltrs(d,i)/card(y))),CAPEXRSP(g,d,i,tt)));
rspcoste3(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                 VAOPEXRSP(g,d,i,t)=e=   sum(tt$(ord(tt)<=ord(t) and ord(tt)>(ord(t)-ltrs(d,i)/card(y))),RSN(g,d,i,tt)*feedrs(g,d,i)*avecfrs(d,t)*powerwe(tt)) *ep(g,t)*365/1e6+CO2RSP(g,d,i,t)*co2t(g,t)/1e6;
rspcoste4(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and feedrs(g,d,i)<>0)..                 CO2RSP(g,d,i,t)=e=     sum(tt$(ord(tt)<=ord(t) and ord(tt)>(ord(t)-ltrs(d,i)/card(y))),RSN(g,d,i,tt)*feedrs(g,d,i)*avecfrs(d,t)*powerwe(tt)) *co2elec(g,t)*365;

t1coste1a(pl,g,i,ii,t)$(gtii1(g,i,ii) and plt(pl,g,i,ii))..     TRN1PL(pl,g,i,ii,t)=l=upplt(pl,g,i,ii)*PLTRN1(pl,g,i,ii,t);
t1coste1b(pl,g,i,ii,t)$(gtii1(g,i,ii) and plt(pl,g,i,ii))..     TRN1PL(pl,g,i,ii,t)=g=loplt(pl,g,i,ii)*PLTRN1(pl,g,i,ii,t);
t1coste1c(g,p,i,ii,t)$(gtii1(g,i,ii))..                         TRN1(g,i,ii,t)=e=sum(pl$(plt(pl,g,i,ii)),TRN1PL(pl,g,i,ii,t));
t1coste1d(g,p,i,ii,t)$(gtii1(g,i,ii))..                         sum(pl$(plt(pl,g,i,ii)),PLTRN1(pl,g,i,ii,t))=l=1;
t1coste1e(g,p,i,ii,t)$(gtii1(g,i,ii))..                         CAPEXT1(g,i,ii,t)=e=crt(i,ii,t)*sum(pl$(plt(pl,g,i,ii)),aplt(pl,g,i,ii)*TRN1PL(pl,g,i,ii,t)+bplt(pl,g,i,ii)*PLTRN1(pl,g,i,ii,t));
t1coste1f(g,i,ii,t)$(gtii1(g,i,ii) and ord(t)=1)..              ACCAPEXT1(g,i,ii,t)=e=aft(g,i,ii)*CAPEXT1(g,i,ii,t);
t1coste1g(g,i,ii,t)$(gtii1(g,i,ii) and ord(t)>1)..              ACCAPEXT1(g,i,ii,t)=e=ACCAPEXT1(g,i,ii,t-1)+aft(g,i,ii)*(CAPEXT1(g,i,ii,t)-sum((tt)$(ord(tt)=(ord(t)-ltt(i,ii)/card(y))),CAPEXT1(g,i,ii,tt)));
t1coste2a(g,i,ii,t)$(gtii1(g,i,ii) and ord(t)=1)..              FXOPEXT1(g,i,ii,t)=e=cfxopext1(g,i,ii)*CAPEXT1(g,i,ii,t);
t1coste2b(g,i,ii,t)$(gtii1(g,i,ii) and ord(t)>1)..              FXOPEXT1(g,i,ii,t)=e=FXOPEXT1(g,i,ii,t-1)+cfxopext1(g,i,ii)*(CAPEXT1(g,i,ii,t)-sum((tt)$(ord(tt)=(ord(t)-ltt(i,ii)/card(y))),CAPEXT1(g,i,ii,tt)));
t1coste3(g,i,ii,t)$(gtii1(g,i,ii))..                            VAOPEXT1(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA1(g,i,ii,tt,t)*ert(i,ii,tt)*powert1(g,i,ii))*365*ep(g,t)/1e6+CO2T1(g,i,ii,t)*co2t(g,t)/1e6;
t1coste4(g,i,ii,t)$(gtii1(g,i,ii))..                            CO2T1(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA1(g,i,ii,tt,t)*ert(i,ii,tt)*powert1(g,i,ii))*co2elec(g,t)*365;

t2coste1a(pl,g,i,ii,t)$(gtii2(g,i,ii) and plt(pl,g,i,ii))..     TRN2PL(pl,g,i,ii,t)=l=upplt(pl,g,i,ii)*PLTRN2(pl,g,i,ii,t);
t2coste1b(pl,g,i,ii,t)$(gtii2(g,i,ii) and plt(pl,g,i,ii))..     TRN2PL(pl,g,i,ii,t)=g=loplt(pl,g,i,ii)*PLTRN2(pl,g,i,ii,t);
t2coste1c(g,p,i,ii,t)$(gtii2(g,i,ii))..                         TRN2(g,i,ii,t)=e=sum(pl$(plt(pl,g,i,ii)),TRN2PL(pl,g,i,ii,t));
t2coste1d(g,p,i,ii,t)$(gtii2(g,i,ii))..                         sum(pl$(plt(pl,g,i,ii)),PLTRN2(pl,g,i,ii,t))=l=1;
t2coste1e(g,p,i,ii,t)$(gtii2(g,i,ii))..                         CAPEXT2(g,i,ii,t)=e=crt(i,ii,t)*sum(pl$(plt(pl,g,i,ii)),aplt(pl,g,i,ii)*TRN2PL(pl,g,i,ii,t)+bplt(pl,g,i,ii)*PLTRN2(pl,g,i,ii,t));
t2coste1f(g,i,ii,t)$(gtii2(g,i,ii) and ord(t)=1)..              ACCAPEXT2(g,i,ii,t)=e=aft(g,i,ii)*CAPEXT2(g,i,ii,t);
t2coste1g(g,i,ii,t)$(gtii2(g,i,ii) and ord(t)>1)..              ACCAPEXT2(g,i,ii,t)=e=ACCAPEXT2(g,i,ii,t-1)+aft(g,i,ii)*(CAPEXT2(g,i,ii,t)-sum((tt)$(ord(tt)=(ord(t)-ltt(i,ii)/card(y))),CAPEXT2(g,i,ii,tt)));
t2coste2a(g,i,ii,t)$(gtii2(g,i,ii) and ord(t)=1)..              FXOPEXT2(g,i,ii,t)=e=cfxopext2(g,i,ii)*CAPEXT2(g,i,ii,t);
t2coste2b(g,i,ii,t)$(gtii2(g,i,ii) and ord(t)>1)..              FXOPEXT2(g,i,ii,t)=e=FXOPEXT2(g,i,ii,t-1)+cfxopext2(g,i,ii)*(CAPEXT2(g,i,ii,t)-sum((tt)$(ord(tt)=(ord(t)-ltt(i,ii)/card(y))),CAPEXT2(g,i,ii,tt)));
t2coste3(g,i,ii,t)$(gtii2(g,i,ii))..                            VAOPEXT2(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA2(g,i,ii,tt,t)*ert(i,ii,tt)*powert2(g,i,ii))*365*ep(g,t)/1e6+CO2T2(g,i,ii,t)*co2t(g,t)/1e6;
t2coste4(g,i,ii,t)$(gtii2(g,i,ii))..                            CO2T2(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA2(g,i,ii,tt,t)*ert(i,ii,tt)*powert2(g,i,ii))*co2elec(g,t)*365;

t3coste1a(pl,g,i,ii,t)$(gtii3(g,i,ii) and plt(pl,g,i,ii))..     TRN3PL(pl,g,i,ii,t)=l=upplt(pl,g,i,ii)*PLTRN3(pl,g,i,ii,t);
t3coste1b(pl,g,i,ii,t)$(gtii3(g,i,ii) and plt(pl,g,i,ii))..     TRN3PL(pl,g,i,ii,t)=g=loplt(pl,g,i,ii)*PLTRN3(pl,g,i,ii,t);
t3coste1c(g,p,i,ii,t)$(gtii3(g,i,ii))..                         TRN3(g,i,ii,t)=e=sum(pl$(plt(pl,g,i,ii)),TRN3PL(pl,g,i,ii,t));
t3coste1d(g,p,i,ii,t)$(gtii3(g,i,ii))..                         sum(pl$(plt(pl,g,i,ii)),PLTRN3(pl,g,i,ii,t))=l=1;
t3coste1e(g,p,i,ii,t)$(gtii3(g,i,ii))..                         CAPEXT3(g,i,ii,t)=e=crt(i,ii,t)*sum(pl$(plt(pl,g,i,ii)),aplt(pl,g,i,ii)*TRN3PL(pl,g,i,ii,t)+bplt(pl,g,i,ii)*PLTRN3(pl,g,i,ii,t));
t3coste1f(g,i,ii,t)$(gtii3(g,i,ii) and ord(t)=1)..              ACCAPEXT3(g,i,ii,t)=e=aft(g,i,ii)*CAPEXT3(g,i,ii,t);
t3coste1g(g,i,ii,t)$(gtii3(g,i,ii) and ord(t)>1)..              ACCAPEXT3(g,i,ii,t)=e=ACCAPEXT3(g,i,ii,t-1)+aft(g,i,ii)*(CAPEXT3(g,i,ii,t)-sum((tt)$(ord(tt)=(ord(t)-ltt(i,ii)/card(y))),CAPEXT3(g,i,ii,tt)));
t3coste2a(g,i,ii,t)$(gtii3(g,i,ii) and ord(t)=1)..              FXOPEXT3(g,i,ii,t)=e=cfxopext3(g,i,ii)*CAPEXT3(g,i,ii,t);
t3coste2b(g,i,ii,t)$(gtii3(g,i,ii) and ord(t)>1)..              FXOPEXT3(g,i,ii,t)=e=FXOPEXT3(g,i,ii,t-1)+cfxopext3(g,i,ii)*(CAPEXT3(g,i,ii,t)-sum((tt)$(ord(tt)=(ord(t)-ltt(i,ii)/card(y))),CAPEXT3(g,i,ii,tt)));
t3coste3(g,i,ii,t)$(gtii3(g,i,ii))..                            VAOPEXT3(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA3(g,i,ii,tt,t)*ert(i,ii,tt)*powert3(g,i,ii))*365*ep(g,t)/1e6+CO2T3(g,i,ii,t)*co2t(g,t)/1e6;
t3coste4(g,i,ii,t)$(gtii3(g,i,ii))..                            CO2T3(g,i,ii,t)=e=sum(tt$(ord(t)>=ord(tt) and ord(tt)>(ord(t)-(ltt(i,ii)/card(y)))),TRA3(g,i,ii,tt,t)*ert(i,ii,tt)*powert3(g,i,ii))*co2elec(g,t)*365;

dtktcoste1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                  CAPEXTKT(g,gg,i,t)=e=ccapexd(i)*TKTN(g,gg,i,t);
dtktcoste1b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)=1)..     ACCAPEXTKT(g,gg,i,t)=e=afd(g,i)*CAPEXTKT(g,gg,i,t);
dtktcoste1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)>1)..     ACCAPEXTKT(g,gg,i,t)=e=ACCAPEXTKT(g,gg,i,t-1)+afd(g,i)*(CAPEXTKT(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXTKT(g,gg,i,tt)));
dtktcoste2a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)=1)..     FXOPEXTKT(g,gg,i,t)=e=cfxopexd(i)*CAPEXTKT(g,gg,i,t);
dtktcoste2b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)>1)..     FXOPEXTKT(g,gg,i,t)=e=FXOPEXTKT(g,gg,i,t-1)+cfxopexd(i)*(CAPEXTKT(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXTKT(g,gg,i,tt)));
dtktcoste3(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                   VAOPEXTKT(g,gg,i,t)=e=(dwage(g)*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))+(diesel(g)+diesel(gg)/2)*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i))))*365/1e6
                                                                                                                  +CO2TKT(g,gg,i,t)*co2t(g,t)/1e6;
dtktcoste4(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                   CO2TKT(g,gg,i,t)=e=365*co2diesel/1000*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i)));

dtttcoste1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                  CAPEXTTT(g,gg,i,t)=e=ccapextt(i)*TTTN(g,gg,i,t);
dtttcoste1b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)=1)..     ACCAPEXTTT(g,gg,i,t)=e=aftt(g,i)*CAPEXTTT(g,gg,i,t);
dtttcoste1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)>1)..     ACCAPEXTTT(g,gg,i,t)=e=ACCAPEXTTT(g,gg,i,t-1)+aftt(g,i)*(CAPEXTTT(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),CAPEXTTT(g,gg,i,tt)));
dtttcoste2a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)=1)..     FXOPEXTTT(g,gg,i,t)=e=cfxopextt(i)*CAPEXTTT(g,gg,i,t);
dtttcoste2b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i) and ord(t)>1)..     FXOPEXTTT(g,gg,i,t)=e=FXOPEXTTT(g,gg,i,t-1)+cfxopextt(i)*(CAPEXTTT(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),CAPEXTTT(g,gg,i,tt)));
dtttcoste3(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                   VAOPEXTTT(g,gg,i,t)=e=0;
dtttcoste4(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i))..                   CO2TTT(g,gg,i,t)=e=0;

dtkdcoste1a(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..               CAPEXTKD(g,gg,d,i,t)=e=ccapexd(i)*TKDN(g,gg,d,i,t);
dtkdcoste1b(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)=1)..  ACCAPEXTKD(g,gg,d,i,t)=e=afd(g,i)*CAPEXTKD(g,gg,d,i,t);
dtkdcoste1c(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)>1)..  ACCAPEXTKD(g,gg,d,i,t)=e=ACCAPEXTKD(g,gg,d,i,t-1)+afd(g,i)*(CAPEXTKD(g,gg,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXTKD(g,gg,d,i,tt)));
dtkdcoste2a(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)=1)..  FXOPEXTKD(g,gg,d,i,t)=e=cfxopexd(i)*CAPEXTKD(g,gg,d,i,t);
dtkdcoste2b(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)>1)..  FXOPEXTKD(g,gg,d,i,t)=e=FXOPEXTKD(g,gg,d,i,t-1)+cfxopexd(i)*(CAPEXTKD(g,gg,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXTKD(g,gg,d,i,tt)));
dtkdcoste3(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..                VAOPEXTKD(g,gg,d,i,t)=e=(dwage(g)*(DTD(g,gg,d,i,t)/ac(i)*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i)))+(diesel(g)+diesel(gg)/2)*(DTD(g,gg,d,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i)+2*dgdi(gg,d,i)/fuelle(i))))*365/1e6
                                                                                                                  +CO2TKD(g,gg,d,i,t)*co2t(g,t)/1e6;
*                                                                                                                  
dtkdcoste4(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..                CO2TKD(g,gg,d,i,t)=e=365*co2diesel/1000*(DTD(g,gg,d,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i)+2*dgdi(gg,d,i)/fuelle(i)));

dttdcoste1a(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..               CAPEXTTD(g,gg,d,i,t)=e=ccapextt(i)*TTDN(g,gg,d,i,t);
dttdcoste1b(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)=1)..  ACCAPEXTTD(g,gg,d,i,t)=e=aftt(g,i)*CAPEXTTD(g,gg,d,i,t);
dttdcoste1c(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)>1)..  ACCAPEXTTD(g,gg,d,i,t)=e=ACCAPEXTTD(g,gg,d,i,t-1)+aftt(g,i)*(CAPEXTTD(g,gg,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),CAPEXTTD(g,gg,d,i,tt)));
dttdcoste2a(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)=1)..  FXOPEXTTD(g,gg,d,i,t)=e=cfxopextt(i)*CAPEXTTD(g,gg,d,i,t);
dttdcoste2b(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i) and ord(t)>1)..  FXOPEXTTD(g,gg,d,i,t)=e=FXOPEXTTD(g,gg,d,i,t-1)+cfxopextt(i)*(CAPEXTTD(g,gg,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),CAPEXTTD(g,gg,d,i,tt)));
dttdcoste3(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..                VAOPEXTTD(g,gg,d,i,t)=e=0;
dttdcoste4(g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i))..                CO2TTD(g,gg,d,i,t)=e=0;

dspcoste1a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i))..                   CAPEXSP(g,gg,i,t)=e=0;
*ccapexd(i)*SPN(g,gg,i,t);
dspcoste1b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i) and ord(t)=1)..      ACCAPEXSP(g,gg,i,t)=e=0;
*afd(g,i)*CAPEXSP(g,gg,i,t);
dspcoste1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i) and ord(t)>1)..      ACCAPEXSP(g,gg,i,t)=e=0;
*ACCAPEXSP(g,gg,i,t-1)+afd(g,i)*(CAPEXSP(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXSP(g,gg,i,tt)));
dspcoste2a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i) and ord(t)=1)..      FXOPEXSP(g,gg,i,t)=e=0;
*cfxopexd(i)*CAPEXSP(g,gg,i,t);
dspcoste2b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i) and ord(t)>1)..      FXOPEXSP(g,gg,i,t)=e=0;
*FXOPEXSP(g,gg,i,t-1)+cfxopexd(i)*(CAPEXSP(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXSP(g,gg,i,tt)));
dspcoste3(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i))..                    VAOPEXSP(g,gg,i,t)=e=DTT(g,gg,i,t)*(sfc(i)*24*365/1e6)+
                                                                                                                    ((bunker(g)+bunker(gg)/2)*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i))))*365/1e6
                                                                                                                     +CO2SP(g,gg,i,t)*co2t(g,t)/1e6;
*                                                                                                                dwage(g)*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))+
dspcoste4(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i))..                    CO2SP(g,gg,i,t)=e=365*co2bunker/1000*1000*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i)));

dpecoste1a(pl,g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and pli(pl,i))..  PETNPL(pl,g,gg,i,t)=l=uppli(pl,i)*PLPETN(pl,g,gg,i,t);
dpecoste1b(pl,g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and pli(pl,i))..  PETNPL(pl,g,gg,i,t)=g=lopli(pl,i)*PLPETN(pl,g,gg,i,t);
dpecoste1c(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                   PETN(g,gg,i,t)=e=sum(pl$(pli(pl,i)),PETNPL(pl,g,gg,i,t));
dpecoste1d(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                   sum(pl$(pli(pl,i)),PLPETN(pl,g,gg,i,t))=l=1;
dpecoste1e(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                   CAPEXPET(g,gg,i,t)=e=(sum(pl$(pli(pl,i)),apli1(pl,i)*((dgg(g,gg,i)/1000)**apli2(pl,i))*PETNPL(pl,g,gg,i,t)+bpli1(pl,i)*((dgg(g,gg,i)/1000)**bpli2(pl,i))*PLPETN(pl,g,gg,i,t)));
dpecoste1f(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(t)=1)..      ACCAPEXPET(g,gg,i,t)=e=afd(g,i)*CAPEXPET(g,gg,i,t);
dpecoste1g(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(t)>1)..      ACCAPEXPET(g,gg,i,t)=e=ACCAPEXPET(g,gg,i,t-1)+afd(g,i)*(CAPEXPET(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXPET(g,gg,i,tt)));
dpecoste2a(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(t)=1)..      FXOPEXPET(g,gg,i,t)=e=cfxopexd(i)*CAPEXPET(g,gg,i,t);
dpecoste2b(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i) and ord(t)>1)..      FXOPEXPET(g,gg,i,t)=e=FXOPEXPET(g,gg,i,t-1)+cfxopexd(i)*(CAPEXPET(g,gg,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXPET(g,gg,i,tt)));
dpecoste3(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                    VAOPEXPET(g,gg,i,t)=e=0;
dpecoste4(g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i) and gtout(g,i))..                    CO2PET(g,gg,i,t)=e=0;

dpedcoste1a(pl,g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i) and pli(pl,i))..  PEDNPL(pl,g,d,i,t)=l=uppli(pl,i)*PLPEDN(pl,g,d,i,t);
dpedcoste1b(pl,g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i) and pli(pl,i))..  PEDNPL(pl,g,d,i,t)=g=lopli(pl,i)*PLPEDN(pl,g,d,i,t);
dpedcoste1c(g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i))..                   PEDN(g,d,i,t)=e=sum(pl$(pli(pl,i)),PEDNPL(pl,g,d,i,t));
dpedcoste1d(g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i))..                   sum(pl$(pli(pl,i)),PLPEDN(pl,g,d,i,t))=l=1;
dpedcoste1e(g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i))..                   CAPEXPED(g,d,i,t)=e=0;
*(sum(pl$(pli(pl,i)),apli1(pl,i)*((dgdi(g,d,i)/1000)**apli2(pl,i))*PEDNPL(pl,g,d,i,t)+bpli1(pl,i)*((dgdi(g,d,i)/1000)**bpli2(pl,i))*PLPEDN(pl,g,d,i,t)));
dpedcoste1f(g,d,i,t)$(hdi(g,d,i) and pei(i) and ord(t)=1)..    ACCAPEXPED(g,d,i,t)=e=0;
*afd(g,i)*CAPEXPED(g,d,i,t);
dpedcoste1g(g,d,i,t)$(hdi(g,d,i) and pei(i) and ord(t)>1)..    ACCAPEXPED(g,d,i,t)=e=0;
*ACCAPEXPED(g,d,i,t-1)+afd(g,i)*(CAPEXPED(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXPED(g,d,i,tt)));
dpedcoste2a(g,d,i,t)$(hdi(g,d,i) and pei(i) and ord(t)=1)..    FXOPEXPED(g,d,i,t)=e=0;
*cfxopexd(i)*CAPEXPED(g,d,i,t);
dpedcoste2b(g,d,i,t)$(hdi(g,d,i) and pei(i) and ord(t)>1)..    FXOPEXPED(g,d,i,t)=e=0;
*FXOPEXPED(g,d,i,t-1)+cfxopexd(i)*(CAPEXPED(g,d,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXPED(g,d,i,tt)));
dpedcoste3(g,d,i,t)$(hdi(g,d,i) and pei(i))..                  VAOPEXPED(g,d,i,t)=e=sum(gg$(hgg(gg,g)),DTD(gg,g,d,i,t))*365*1000*sfc(i)/1e6;                

dpedcoste4(g,d,i,t)$(hdi(g,d,i) and pei(i))..                  CO2PED(g,d,i,t)=e=0;


obje1..                           TC=e=sum((g,p,e,i,t)$(gpp(g,p,e,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXP(g,p,e,i,t)+VAOPEXP(g,p,e,i,t)+FXOPEXP(g,p,e,i,t)))
*+VAOPEXP2(g,p,e,i,t)
                                      +sum((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXRS(g,d,i,t)+VAOPEXRS(g,d,i,t)+FXOPEXRS(g,d,i,t)))

                                      +sum((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXRSP(g,d,i,t)+VAOPEXRSP(g,d,i,t)+FXOPEXRSP(g,d,i,t)))

                                      +sum((g,i,t)$(gsi(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXS(g,i,t)+VAOPEXS(g,i,t)+FXOPEXS(g,i,t)))

                                      +sum((g,i,ii,t)$(gtii1(g,i,ii)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXT1(g,i,ii,t)+VAOPEXT1(g,i,ii,t)+FXOPEXT1(g,i,ii,t)))
                                      +sum((g,i,ii,t)$(gtii2(g,i,ii)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXT2(g,i,ii,t)+VAOPEXT2(g,i,ii,t)+FXOPEXT2(g,i,ii,t)))
                                      +sum((g,i,ii,t)$(gtii3(g,i,ii)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXT3(g,i,ii,t)+VAOPEXT3(g,i,ii,t)+FXOPEXT3(g,i,ii,t)))

*                                      +sum((g,i,t)$(gt(g) and tki(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXTK(g,i,t)+VAOPEXTK(g,i,t)+FXOPEXTK(g,i,t)))
*                                      +sum((g,i,t)$(gt(g) and tki(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXTT(g,i,t)+VAOPEXTT(g,i,t)+FXOPEXTT(g,i,t)))

                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXTKT(g,gg,i,t)+VAOPEXTKT(g,gg,i,t)+FXOPEXTKT(g,gg,i,t)))
                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXTTT(g,gg,i,t)+VAOPEXTTT(g,gg,i,t)+FXOPEXTTT(g,gg,i,t)))
                                      +sum((g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXTKD(g,gg,d,i,t)+VAOPEXTKD(g,gg,d,i,t)+FXOPEXTKD(g,gg,d,i,t)))
                                      +sum((g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXTTD(g,gg,d,i,t)+VAOPEXTTD(g,gg,d,i,t)+FXOPEXTTD(g,gg,d,i,t)))

                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXSP(g,gg,i,t)+VAOPEXSP(g,gg,i,t)+FXOPEXSP(g,gg,i,t)))

                                      +sum((g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXPED(g,d,i,t)+VAOPEXPED(g,d,i,t)+FXOPEXPED(g,d,i,t)))
                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i)),1/((1+rateg(g))**(ord(t)-1))*(ACCAPEXPET(g,gg,i,t)+VAOPEXPET(g,gg,i,t)+FXOPEXPET(g,gg,i,t)))
;

obje1a..                           TC2=e=sum((g,p,e,i,t)$(gpp(g,p,e,i)),(ACCAPEXP(g,p,e,i,t)+VAOPEXP(g,p,e,i,t)+FXOPEXP(g,p,e,i,t)))
*+VAOPEXP2(g,p,e,i,t)
                                      +sum((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1),(ACCAPEXRS(g,d,i,t)+VAOPEXRS(g,d,i,t)+FXOPEXRS(g,d,i,t)))

                                      +sum((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1),(ACCAPEXRSP(g,d,i,t)+VAOPEXRSP(g,d,i,t)+FXOPEXRSP(g,d,i,t)))

                                      +sum((g,i,t)$(gsi(g,i)),(ACCAPEXS(g,i,t)+VAOPEXS(g,i,t)+FXOPEXS(g,i,t)))

                                      +sum((g,i,ii,t)$(gtii1(g,i,ii)),(ACCAPEXT1(g,i,ii,t)+VAOPEXT1(g,i,ii,t)+FXOPEXT1(g,i,ii,t)))
                                      +sum((g,i,ii,t)$(gtii2(g,i,ii)),(ACCAPEXT2(g,i,ii,t)+VAOPEXT2(g,i,ii,t)+FXOPEXT2(g,i,ii,t)))
                                      +sum((g,i,ii,t)$(gtii3(g,i,ii)),(ACCAPEXT3(g,i,ii,t)+VAOPEXT3(g,i,ii,t)+FXOPEXT3(g,i,ii,t)))

*                                      +sum((g,i,t)$(gt(g) and tki(i) and gtout(g,i)),(ACCAPEXTK(g,i,t)+VAOPEXTK(g,i,t)+FXOPEXTK(g,i,t)))
*                                      +sum((g,i,t)$(gt(g) and tki(i) and gtout(g,i)),(ACCAPEXTT(g,i,t)+VAOPEXTT(g,i,t)+FXOPEXTT(g,i,t)))
                                      
                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i)),(ACCAPEXTKT(g,gg,i,t)+VAOPEXTKT(g,gg,i,t)+FXOPEXTKT(g,gg,i,t)))
                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i)),(ACCAPEXTTT(g,gg,i,t)+VAOPEXTTT(g,gg,i,t)+FXOPEXTTT(g,gg,i,t)))
                                      +sum((g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i)),(ACCAPEXTKD(g,gg,d,i,t)+VAOPEXTKD(g,gg,d,i,t)+FXOPEXTKD(g,gg,d,i,t)))
                                      +sum((g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i)),(ACCAPEXTTD(g,gg,d,i,t)+VAOPEXTTD(g,gg,d,i,t)+FXOPEXTTD(g,gg,d,i,t)))

                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i)),(ACCAPEXSP(g,gg,i,t)+VAOPEXSP(g,gg,i,t)+FXOPEXSP(g,gg,i,t)))

                                      +sum((g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i)),(ACCAPEXPED(g,d,i,t)+VAOPEXPED(g,d,i,t)+FXOPEXPED(g,d,i,t)))
                                      +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i)),(ACCAPEXPET(g,gg,i,t)+VAOPEXPET(g,gg,i,t)+FXOPEXPET(g,gg,i,t)))
;

obje2..                          TCO2=e=sum((g,p,e,i,t)$(gpp(g,p,e,i)),(sum(y,1))*(CO2P(g,p,e,i,t)))
*+CO2P2(g,p,e,i,t)
                                       +sum((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1),(sum(y,1))*(CO2RS(g,d,i,t)))
                                       +sum((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1),(sum(y,1))*(CO2RSP(g,d,i,t)))
                                       +sum((g,i,t)$(gsi(g,i)),(sum(y,1))*(CO2S(g,i,t)))
                                       +sum((g,i,ii,t)$(gtii1(g,i,ii)),(sum(y,1))*(CO2T1(g,i,ii,t)))
                                       +sum((g,i,ii,t)$(gtii2(g,i,ii)),(sum(y,1))*(CO2T2(g,i,ii,t)))
                                       +sum((g,i,ii,t)$(gtii3(g,i,ii)),(sum(y,1))*(CO2T3(g,i,ii,t)))
*                                       +sum((g,i,t)$(gt(g) and tki(i) and gtout(g,i)),(sum(y,1))*(CO2TK(g,i,t)+CO2TT(g,i,t)))
                                       +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i)),(sum(y,1))*(CO2TKT(g,gg,i,t)+CO2TTT(g,gg,i,t)))
                                       +sum((g,gg,d,i,t)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i)),(sum(y,1))*(CO2TKD(g,gg,d,i,t)+CO2TTD(g,gg,d,i,t)))                                       
                                       +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i)),(sum(y,1))*(CO2SP(g,gg,i,t)))
                                       +sum((g,d,i,t)$(hdi(g,d,i) and pei(i) and gtout(g,i)),(sum(y,1))*(CO2PED(g,d,i,t)))
                                       +sum((g,gg,i,t)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i)),(sum(y,1))*(CO2PET(g,gg,i,t)))
;
obje2a(t)..                      TCO2T(t)=e=sum((g,p,e,i)$(gpp(g,p,e,i)),(sum(y,1))*(CO2P(g,p,e,i,t)))
*+CO2P2(g,p,e,i,t)
                                       +sum((g,d,i)$(dtype(d)=1 and hdi(g,d,i)=1),(sum(y,1))*(CO2RS(g,d,i,t)))
                                       +sum((g,d,i)$(dtype(d)=1 and hdi(g,d,i)=1),(sum(y,1))*(CO2RSP(g,d,i,t)))
                                       +sum((g,i)$(gsi(g,i)),(sum(y,1))*(CO2S(g,i,t)))
                                       +sum((g,i,ii)$(gtii1(g,i,ii)),(sum(y,1))*(CO2T1(g,i,ii,t)))
                                       +sum((g,i,ii)$(gtii2(g,i,ii)),(sum(y,1))*(CO2T2(g,i,ii,t)))
                                       +sum((g,i,ii)$(gtii3(g,i,ii)),(sum(y,1))*(CO2T3(g,i,ii,t)))
*                                       +sum((g,i)$(gt(g) and tki(i) and gtout(g,i)),(sum(y,1))*(CO2TK(g,i,t)+CO2TT(g,i,t)))
                                       +sum((g,gg,i)$(hgg(g,gg) and dgg(g,gg,i)<>0 and tki(i) and gtout(g,i)),(sum(y,1))*(CO2TKT(g,gg,i,t)+CO2TTT(g,gg,i,t)))
                                       +sum((g,gg,d,i)$(hgg(g,gg) and hdi(gg,d,i)=1 and tki(i) and gtout(g,i)),(sum(y,1))*(CO2TKD(g,gg,d,i,t)+CO2TTD(g,gg,d,i,t)))
                                       +sum((g,gg,i)$(hgg(g,gg) and dgg(g,gg,i)<>0 and spi(i) and gtout(g,i)),(sum(y,1))*(CO2SP(g,gg,i,t)))
                                       +sum((g,d,i)$(hdi(g,d,i) and pei(i) and gtout(g,i)),(sum(y,1))*(CO2PED(g,d,i,t)))
                                       +sum((g,gg,i)$(hgg(g,gg) and dgg(g,gg,i)<>0 and pei(i)),(sum(y,1))*(CO2PET(g,gg,i,t)))
;
obje2b(t)..                      TCO2T(t)=l=0;

$ontext
dtke1a,dtke1b,dtke1c,dtke1d
dtte1a,dtte1b,dtte1c,dtte1d,dtte1e
dtkcoste1a,dtkcoste1b,dtkcoste1c,dtkcoste2a,dtkcoste2b,dtkcoste3,dtkcoste4
dttcoste1a,dttcoste1b,dttcoste1c,dttcoste2a,dttcoste2b,dttcoste3,dttcoste4

dtke1a(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..     TKT(g,i,t)=g=sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))
                                                      +sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),DTD(g,gg,d,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i)));
dtke1b(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..     TKT(g,i,t)-1=l=sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))
                                                      +sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),DTD(g,gg,d,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i)));
dtke1c(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)=1)..   TKT(g,i,t)=e=TKN(g,i,t);
dtke1d(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)>1)..   TKT(g,i,t)=e=TKT(g,i,t-1)+TKN(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),TKN(g,i,tt));

dtte1a(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ttgi(i))..     TTT(g,i,t)=g=sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))
                                                      +sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),DTD(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(h2rs(gg,d,i)*avecfrs(d,t)))+TKT(g,i,t);
dtte1b(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ttgi(i))..     TTT(g,i,t)-1=l=sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),DTT(g,gg,i,t)/(at(i)*ac(i))*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))
                                                      +sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),DTD(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))/(h2rs(gg,d,i)*avecfrs(d,t)))+TKT(g,i,t);
dtte1c(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ttli(i))..     TTT(g,i,t)=e=TKT(g,i,t);
dtte1d(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)=1)..    TTT(g,i,t)=e=TTN(g,i,t);
dtte1e(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)>1)..    TTT(g,i,t)=e=TTT(g,i,t-1)+TTN(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),TTN(g,i,tt));

dtkcoste1a(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..                CAPEXTK(g,i,t)=e=ccapexd(i)*TKN(g,i,t);
dtkcoste1b(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)=1)..   ACCAPEXTK(g,i,t)=e=afd(g,i)*CAPEXTK(g,i,t);
dtkcoste1c(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)>1)..   ACCAPEXTK(g,i,t)=e=ACCAPEXTK(g,i,t-1)+afd(g,i)*(CAPEXTK(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXTK(g,i,tt)));
dtkcoste2a(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)=1)..   FXOPEXTK(g,i,t)=e=cfxopexd(i)*CAPEXTK(g,i,t);
dtkcoste2b(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)>1)..   FXOPEXTK(g,i,t)=e=FXOPEXTK(g,i,t-1)+cfxopexd(i)*(CAPEXTK(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-ltd(i)/card(y))),CAPEXTK(g,i,tt)));
dtkcoste3(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..                 VAOPEXTK(g,i,t)=e=sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),(dwage(g)*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/asr(i)+loadt(i)+unloadt(i)))+(diesel(g)+diesel(gg)/2)*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i))))*365/1e6)
                                                                       +sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),(dwage(g)*(DTD(g,gg,d,i,t)/ac(i)*(2*dgg(g,gg,i)/asr(i)+2*dgdi(gg,d,i)/asl(i)+loadt(i)+unloadt(i)))+(diesel(g)+diesel(gg)/2)*(DTD(g,gg,d,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i)+2*dgdi(gg,d,i)/fuelle(i))))*365/1e6)
                                                                       +CO2TK(g,i,t)*co2t(g,t)/1e6;
dtkcoste4(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..                 CO2TK(g,i,t)=e=sum(gg$(hgg(g,gg) and dgg(g,gg,i)<>0),365*co2diesel/1000*(DTT(g,gg,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i))))
                                                                                   +sum((gg,d)$(hgg(g,gg) and hdi(gg,d,i)),365*co2diesel/1000*(DTD(g,gg,d,i,t)/ac(i)*(2*dgg(g,gg,i)/fuelre(i)+2*dgdi(gg,d,i)/fuelle(i))));

dttcoste1a(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..                CAPEXTT(g,i,t)=e=ccapextt(i)*TTN(g,i,t);
dttcoste1b(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)=1)..   ACCAPEXTT(g,i,t)=e=aftt(g,i)*CAPEXTT(g,i,t);
dttcoste1c(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)>1)..   ACCAPEXTT(g,i,t)=e=ACCAPEXTT(g,i,t-1)+aftt(g,i)*(CAPEXTT(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),CAPEXTT(g,i,tt)));
dttcoste2a(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)=1)..   FXOPEXTT(g,i,t)=e=cfxopextt(i)*CAPEXTT(g,i,t);
dttcoste2b(g,i,t)$(gt(g) and tki(i) and gtout(g,i) and ord(t)>1)..   FXOPEXTT(g,i,t)=e=FXOPEXTT(g,i,t-1)+cfxopextt(i)*(CAPEXTT(g,i,t)-sum((tt)$(ord(tt)=(ord(t)-lttt(i)/card(y))),CAPEXTT(g,i,tt)));
dttcoste3(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..                 VAOPEXTT(g,i,t)=e=0;
dttcoste4(g,i,t)$(gt(g) and tki(i) and gtout(g,i))..                 CO2TT(g,i,t)=e=0;


dtke1a,dtke1b,dtke1c,dtke1d
dtte1a,dtte1b,dtte1c,dtte1d,dtte1e
dtkcoste1a,dtkcoste1b,dtkcoste1c,dtkcoste2a,dtkcoste2b,dtkcoste3,dtkcoste4
dttcoste1a,dttcoste1b,dttcoste1c,dttcoste2a,dttcoste2b,dttcoste3,dttcoste4
$offtext

*******************
*******************
option mip=cplex;
*option mip=gurobi;
*option minlp=dicopt;
*option minlp=baron;
*option nlp=baron;
*option nlp=baron;
*option nlp=snopt;
*option nlp=conopt;
*option nlp=antigone;
*option minlp=antigone;
*option rminlp=antigone;
*******************
option reslim=36000;
option decimals=3;
option iterlim=2e9;
option limrow=0;
option limcol=0;
option solprint=off;
*******************
*******************
;
$onecho > cplex.opt
threads 0
optcr 0.00
$offecho
$onecho > baron.opt
optcr 0
$offecho
$onecho > antigone.opt
rel_opt_tol 0.00
cplex_optfile cplex.opt
$offecho

*******************
*******************

Model H2SC
/
pme1a,pme1b,pme1c,pme2a,pme2b
ple1a,ple1b,ple1c
pcme1a
tme1a,tme1b,tme1c,tme1d,tme1e,tme1f,tme1g,tme1h,tme1i,tme2a,tme2b,tme2c,tme3a,tme3b,tme3c
tle1a,tle1b,tle1c,tle2a,tle2b,tle2c,tle3a,tle3b,tle3c

dme1a,dme2a,dme3a,dme4a
dle1a,dle1b,dle1c
sme1a,sme1b,sme1c,sme2a,sme2b,sle1a,sle1b,sle1c
rse1a,rse1b,rse2a
*,rse2b

dtkte1a,dtkte1b,dtkte1c,dtkte1d
dttte1a,dttte1b,dttte1c,dttte1d,dttte1e
dtkde1a,dtkde1b,dtkde1c,dtkde1d
dttde1a,dttde1b,dttde1c,dttde1d,dttde1e

dspe1a,dspe1b,dspe1c
dpee1a,dpee1b,dpee1c,dpee1d,dpee2,dpee3a,dpee3b,dpee3c,dpee3d,dpee4

*npcoste1
pcoste1a,pcoste1b,pcoste1c,pcoste1d,pcoste1e,pcoste1f,pcoste1g
pcoste2a,pcoste2b,pcoste3,pcoste4,pcoste5,pcoste6
scoste1a,scoste1b,scoste1c,scoste1d,scoste1e,scoste1e2,scoste1f,scoste1g
scoste2a,scoste2b,scoste3,scoste4
rscoste1a,rscoste1b,rscoste1c,rscoste2a,rscoste2b,rscoste3,rscoste4
rscoste5a,rscoste5b,rscoste5c,rscoste6a,rscoste6b,rscoste7,rscoste8
rspcoste1a,rspcoste1b,rspcoste1c,rspcoste2a,rspcoste2b,rspcoste3,rspcoste4

t1coste1a,t1coste1b,t1coste1c,t1coste1d,t1coste1e,t1coste1f,t1coste1g,t1coste2a,t1coste2b,t1coste3,t1coste4
t2coste1a,t2coste1b,t2coste1c,t2coste1d,t2coste1e,t2coste1f,t2coste1g,t2coste2a,t2coste2b,t2coste3,t2coste4
t3coste1a,t3coste1b,t3coste1c,t3coste1d,t3coste1e,t3coste1f,t3coste1g,t3coste2a,t3coste2b,t3coste3,t3coste4

dtktcoste1a,dtktcoste1b,dtktcoste1c,dtktcoste2a,dtktcoste2b,dtktcoste3,dtktcoste4
dtttcoste1a,dtttcoste1b,dtttcoste1c,dtttcoste2a,dtttcoste2b,dtttcoste3,dtttcoste4
dtkdcoste1a,dtkdcoste1b,dtkdcoste1c,dtkdcoste2a,dtkdcoste2b,dtkdcoste3,dtkdcoste4
dttdcoste1a,dttdcoste1b,dttdcoste1c,dttdcoste2a,dttdcoste2b,dttdcoste3,dttdcoste4
dspcoste1a,dspcoste1b,dspcoste1c,dspcoste2a,dspcoste2b,dspcoste3,dspcoste4
dpecoste1a,dpecoste1b,dpecoste1c,dpecoste1d,dpecoste1e,dpecoste1f,dpecoste1g,dpecoste2a,dpecoste2b,dpecoste3,dpecoste4
dpedcoste1a,dpedcoste1b,dpedcoste1c,dpedcoste1d,dpedcoste1e,dpedcoste1f,dpedcoste1g,dpedcoste2a,dpedcoste2b,dpedcoste3,dpedcoste4

obje1,obje1a,obje2,obje2a
*obje2b
/
;
H2SC.optfile=1;
H2SC.holdfixed=1;

*TCO2.up=0;
Solve H2SC using mip minimizing TC;
*Solve H2SC using mip minimizing TCO2;

$ontext
set
pt pareto/1*8/ ;

parameter ptgreen(pt),ptblue(pt),ptgreent(pt,t),ptbluet(pt,t),pttc(pt),pttco2(pt),pttc2(pt),ptup(pt);

loop(pt$(ord(pt)<card(pt)),
         TCO2.up=4467355.58914592+(268248989.621504-4467355.589145929)/card(pt)*ord(pt);
         ptup(pt)=TCO2.up;
         Solve H2SC using mip minimizing TC;
         pttc(pt)=TC.l;
         pttco2(pt)=TCO2.l;
         pttc2(pt)=TC2.l;
         ptgreent(pt,t)=sum((p,e,i),PRT.l('AU1',p,e,i,t))/sum((g,p,e,i),PRT.l(g,p,e,i,t));
         ptbluet(pt,t)=sum((p,e,i),PRT.l('MY1',p,e,i,t))/sum((g,p,e,i),PRT.l(g,p,e,i,t));
         ptgreen(pt)=sum((p,e,i,t),PRT.l('AU1',p,e,i,t))/sum((g,p,e,i,t),PRT.l(g,p,e,i,t));
         ptblue(pt)=sum((p,e,i,t),PRT.l('MY1',p,e,i,t))/sum((g,p,e,i,t),PRT.l(g,p,e,i,t));
);

Display ptup,pttc,pttco2,pttc2,ptgreen,ptblue,ptgreent,ptbluet;
$offtext

Display
PRN.l,PRA.l,PRT.l,PNN.l,CDR.l
TRN1.l,TRA1.l,TRT1.l,TNN1.l
TRN2.l,TRA2.l,TRT2.l,TNN2.l
TRN3.l,TRA3.l,TRT3.l,TNN3.l
DR.l,DTT.l,DTD.l,BDR.l
SRN.l,SRA.l,SRT.l,SNN.l
RSN.l,RST.l

CAPEXP.l,ACCAPEXP.l,FXOPEXP.l,VAOPEXP.l,CO2P.l,VAOPEXP2.l,CO2P2.l
CAPEXS.l,ACCAPEXS.l,FXOPEXS.l,VAOPEXS.l,CO2S.l
CAPEXRS.l,ACCAPEXRS.l,FXOPEXRS.l,VAOPEXRS.l,CO2RS.l
CAPEXRSP.l,ACCAPEXRSP.l,FXOPEXRSP.l,VAOPEXRSP.l,CO2RSP.l

CAPEXT1.l,ACCAPEXT1.l,FXOPEXT1.l,VAOPEXT1.l,CO2T1.l
CAPEXT2.l,ACCAPEXT2.l,FXOPEXT2.l,VAOPEXT2.l,CO2T2.l
CAPEXT3.l,ACCAPEXT3.l,FXOPEXT3.l,VAOPEXT3.l,CO2T3.l

TKT.l,TKN.l,TTT.l,TTN.l
TKTT.l,TKTN.l,TTTT.l,TTTN.l
TKDT.l,TKDN.l,TTDT.l,TTDN.l 
SPT.l,SPN.l
PETN.l,PETA.l,PETT.l,PEDN.l,PEDA.l,PEDT.l

CAPEXTK.l,ACCAPEXTK.l,FXOPEXTK.l,VAOPEXTK.l,CO2TK.l
CAPEXTT.l,ACCAPEXTT.l,FXOPEXTT.l,VAOPEXTT.l,CO2TT.l

CAPEXTKT.l,ACCAPEXTKT.l,FXOPEXTKT.l,VAOPEXTKT.l,CO2TKT.l
CAPEXTTT.l,ACCAPEXTTT.l,FXOPEXTTT.l,VAOPEXTTT.l,CO2TTT.l
CAPEXTKD.l,ACCAPEXTKD.l,FXOPEXTKD.l,VAOPEXTKD.l,CO2TKD.l
CAPEXTTD.l,ACCAPEXTTD.l,FXOPEXTTD.l,VAOPEXTTD.l,CO2TTD.l

CAPEXSP.l,ACCAPEXSP.l,FXOPEXSP.l,VAOPEXSP.l,CO2SP.l
CAPEXPET.l,ACCAPEXPET.l,FXOPEXPET.l,VAOPEXPET.l,CO2PET.l
CAPEXPED.l,ACCAPEXPED.l,FXOPEXPED.l,VAOPEXPED.l,CO2PED.l

TC.l
TC2.l
TCO2.l
TCO2T.l
;

Parameters
costp(g,p,e,i,t),costt1(g,i,ii,t),costt2(g,i,ii,t),costt3(g,i,ii,t),costs(g,i,t),
costrs(g,d,i,t),costrsp(g,d,i,t),
costtk(g,i,t),costtt(g,i,t),
costtkt(g,gg,i,t),costttt(g,gg,i,t),costtkd(g,gg,d,i,t),costttd(g,gg,d,i,t),
costsp(g,gg,i,t),costpet(g,gg,i,t),costped(g,d,i,t)
;
*                                                                                                                         +VAOPEXP2.l(g,p,e,i,t)
costp(g,p,e,i,t)$(PRT.l(g,p,e,i,t)<>0)=(ACCAPEXP.l(g,p,e,i,t)+FXOPEXP.l(g,p,e,i,t)+VAOPEXP.l(g,p,e,i,t))/(PRT.l(g,p,e,i,t)*1000*365)*1e6;
costt1(g,i,ii,t)$(TRT1.l(g,i,ii,t)<>0)=(ACCAPEXT1.l(g,i,ii,t)+FXOPEXT1.l(g,i,ii,t)+VAOPEXT1.l(g,i,ii,t))/(TRT1.l(g,i,ii,t)*(1-losst1(g,i,ii))*1000*365)*1e6;
costt2(g,i,ii,t)$(TRT2.l(g,i,ii,t)<>0)=(ACCAPEXT2.l(g,i,ii,t)+FXOPEXT2.l(g,i,ii,t)+VAOPEXT2.l(g,i,ii,t))/(TRT2.l(g,i,ii,t)*(1-losst2(g,i,ii))*1000*365)*1e6;
costt3(g,i,ii,t)$(TRT3.l(g,i,ii,t)<>0)=(ACCAPEXT3.l(g,i,ii,t)+FXOPEXT3.l(g,i,ii,t)+VAOPEXT3.l(g,i,ii,t))/(TRT3.l(g,i,ii,t)*(1-losst3(g,i,ii))*1000*365)*1e6;
costs(g,i,t)$(SRT.l(g,i,t)<>0)=(ACCAPEXS.l(g,i,t)+FXOPEXS.l(g,i,t)+VAOPEXS.l(g,i,t))/(SRT.l(g,i,t)/stt(g,i)*1000*365)*1e6;

costrs(g,d,i,t)$(dtype(d)=1 and sum((gg)$(hgg(gg,g)),DTD.l(gg,g,d,i,t))<>0)=(ACCAPEXRS.l(g,d,i,t)+FXOPEXRS.l(g,d,i,t)+VAOPEXRS.l(g,d,i,t))/(sum((gg)$(hgg(gg,g)),DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000))*(1-lossrs(g,d,i)))*1000*365)*1e6;
costrs(g,d,i,t)$(dtype(d)=1 and feedrs(g,d,i)<>0 and RST.l(g,d,i,t)<>0)=(ACCAPEXRS.l(g,d,i,t)+FXOPEXRS.l(g,d,i,t)+VAOPEXRS.l(g,d,i,t))/(RST.l(g,d,i,t)*avecfrs(d,t)*feedrs(g,d,i)*(1-lossrs(g,d,i))*1000*365)*1e6;
costrsp(g,d,i,t)$(dtype(d)=1 and feedrs(g,d,i)<>0 and RST.l(g,d,i,t)<>0)=(ACCAPEXRSP.l(g,d,i,t)+FXOPEXRSP.l(g,d,i,t)+VAOPEXRSP.l(g,d,i,t))/(RST.l(g,d,i,t)*avecfrs(d,t)*feedrs(g,d,i)*(1-lossrs(g,d,i))*1000*365)*1e6;

costtk(g,i,t)$(tki(i) and sum(gg,DR.l(g,gg,i,t))<>0)=(ACCAPEXTK.l(g,i,t)+FXOPEXTK.l(g,i,t)+VAOPEXTK.l(g,i,t))/(sum(gg,DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))+sum(d$(hdi(gg,d,i)),DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))))*1000*365)*1e6;
costtt(g,i,t)$(tki(i) and sum(gg,DR.l(g,gg,i,t))<>0)=(ACCAPEXTT.l(g,i,t)+FXOPEXTT.l(g,i,t)+VAOPEXTT.l(g,i,t))/(sum(gg,DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))+sum(d$(hdi(gg,d,i)),DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))))*1000*365)*1e6;

costtkt(g,gg,i,t)$(tki(i) and DTT.l(g,gg,i,t)<>0)=(ACCAPEXTKT.l(g,gg,i,t)+FXOPEXTKT.l(g,gg,i,t)+VAOPEXTKT.l(g,gg,i,t))/((DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000)))*1000*365)*1e6;
costttt(g,gg,i,t)$(tki(i) and DTT.l(g,gg,i,t)<>0)=(ACCAPEXTTT.l(g,gg,i,t)+FXOPEXTTT.l(g,gg,i,t)+VAOPEXTTT.l(g,gg,i,t))/((DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000)))*1000*365)*1e6;
costtkd(g,gg,d,i,t)$(tki(i) and DTD.l(g,gg,d,i,t)<>0)=(ACCAPEXTKD.l(g,gg,d,i,t)+FXOPEXTKD.l(g,gg,d,i,t)+VAOPEXTKD.l(g,gg,d,i,t))/((DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000)))*1000*365)*1e6;
costttd(g,gg,d,i,t)$(tki(i) and DTD.l(g,gg,d,i,t)<>0)=(ACCAPEXTTD.l(g,gg,d,i,t)+FXOPEXTTD.l(g,gg,d,i,t)+VAOPEXTTD.l(g,gg,d,i,t))/((DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000)))*1000*365)*1e6;

costsp(g,gg,i,t)$(spi(i) and DTT.l(g,gg,i,t)<>0)=(ACCAPEXSP.l(g,gg,i,t)+FXOPEXSP.l(g,gg,i,t)+VAOPEXSP.l(g,gg,i,t))/(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*1000*365)*1e6;
costpet(g,gg,i,t)$(pei(i) and ord(g)<>ord(gg) and DR.l(g,gg,i,t)<>0)=(ACCAPEXPET.l(g,gg,i,t)+FXOPEXPET.l(g,gg,i,t)+VAOPEXPET.l(g,gg,i,t))/(DR.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*1000*365)*1e6;
costped(g,d,i,t)$(pei(i) and hdi(g,d,i) and sum(gg,DTD.l(gg,g,d,i,t))<>0)=(ACCAPEXPED.l(g,d,i,t)+FXOPEXPED.l(g,d,i,t)+VAOPEXPED.l(g,d,i,t))/(sum(gg,DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)))*1000*365)*1e6;

Display costp,costt1,costt2,costt3,costs,costrs,costrsp,costtk,costtt,costtkt,costttt,costtkd,costttd,costsp,costpet,costped;

Parameters
c2p(g,p,e,i,t),c2t1(g,i,ii,t),c2t2(g,i,ii,t),c2t3(g,i,ii,t),c2s(g,i,t),
c2rs(g,d,i,t),c2rsp(g,d,i,t),
c2tk(g,i,t),c2tt(g,i,t),
c2tkt(g,gg,i,t),c2ttt(g,gg,i,t),c2tkd(g,gg,d,i,t),c2ttd(g,gg,d,i,t),
c2sp(g,gg,i,t),c2pet(g,gg,i,t),c2ped(g,d,i,t)
;
                                                                              
c2p(g,p,e,i,t)$(PRT.l(g,p,e,i,t)<>0)=CO2P.l(g,p,e,i,t)/(PRT.l(g,p,e,i,t)*365);
*+CO2P2.l(g,p,e,i,t)
c2t1(g,i,ii,t)$(TRT1.l(g,i,ii,t)<>0)=(CO2T1.l(g,i,ii,t))/(TRT1.l(g,i,ii,t)*(1-losst1(g,i,ii))*365);
c2t2(g,i,ii,t)$(TRT2.l(g,i,ii,t)<>0)=(CO2T2.l(g,i,ii,t))/(TRT2.l(g,i,ii,t)*(1-losst2(g,i,ii))*365);
c2t3(g,i,ii,t)$(TRT3.l(g,i,ii,t)<>0)=(CO2T3.l(g,i,ii,t))/(TRT3.l(g,i,ii,t)*(1-losst3(g,i,ii))*365);
c2s(g,i,t)$(SRT.l(g,i,t)<>0)=(CO2S.l(g,i,t))/(SRT.l(g,i,t)/stt(g,i)*1000*365)*1e6;

c2rs(g,d,i,t)$(dtype(d)=1 and sum((gg)$(hgg(gg,g)),DTD.l(gg,g,d,i,t))<>0)=(CO2RS.l(g,d,i,t))/(sum((gg)$(hgg(gg,g)),DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000))*(1-lossrs(g,d,i)))*365);
c2rs(g,d,i,t)$(dtype(d)=1 and feedrs(g,d,i)<>0 and RST.l(g,d,i,t)<>0)=(CO2RS.l(g,d,i,t))/(RST.l(g,d,i,t)*avecfrs(d,t)*feedrs(g,d,i)*(1-lossrs(g,d,i))*365);
c2rsp(g,d,i,t)$(dtype(d)=1 and feedrs(g,d,i)<>0 and RST.l(g,d,i,t)<>0)=(CO2RSP.l(g,d,i,t))/(RST.l(g,d,i,t)*avecfrs(d,t)*feedrs(g,d,i)*(1-lossrs(g,d,i))*365);

c2tk(g,i,t)$(tki(i) and sum(gg,DR.l(g,gg,i,t))<>0)=(CO2TK.l(g,i,t))/(sum(gg,DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))+sum(d$(hdi(gg,d,i)),DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))))*365);
c2tt(g,i,t)$(tki(i) and sum(gg,DR.l(g,gg,i,t))<>0)=(CO2TT.l(g,i,t))/(sum(gg,DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))+sum(d$(hdi(gg,d,i)),DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))))*365);

c2tkt(g,gg,i,t)$(tki(i) and DTT.l(g,gg,i,t)<>0)=(CO2TKT.l(g,gg,i,t))/(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);
c2ttt(g,gg,i,t)$(tki(i) and DTT.l(g,gg,i,t)<>0)=(CO2TTT.l(g,gg,i,t))/(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);

c2tkd(g,gg,d,i,t)$(tki(i) and DTD.l(g,gg,d,i,t)<>0)=(CO2TKD.l(g,gg,d,i,t))/(DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*365);
c2ttd(g,gg,d,i,t)$(tki(i) and DTD.l(g,gg,d,i,t)<>0)=(CO2TTD.l(g,gg,d,i,t))/(DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*365);

c2sp(g,gg,i,t)$(spi(i) and DTT.l(g,gg,i,t)<>0)=(CO2SP.l(g,gg,i,t))/(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);
c2pet(g,gg,i,t)$(pei(i) and ord(g)<>ord(gg) and DR.l(g,gg,i,t)<>0)=(CO2PET.l(g,gg,i,t))/(DR.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);
c2ped(g,d,i,t)$(pei(i) and hdi(g,d,i) and sum(gg,DTD.l(gg,g,d,i,t))<>0)=(CO2PED.l(g,d,i,t))/(sum(gg,DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)))*365);

Display c2p,c2t1,c2t2,c2t3,c2s,c2rs,c2rsp,c2tk,c2tt,c2tkt,c2ttt,c2tkd,c2ttd,c2sp,c2pet,c2ped;


*$ontext
Parameter
cgp(g,i,t)          h2 cost out of plant gate
cgta(g,i,t)         h2 cost at the plant gate of terminal
cgt1(g,i,t)         h2 cost after first process in terminal
cgs(g,i,t)          h2 cost after storage
cgtb(g,i,t)         h2 cost out of terminal gate
cgdt(g,gg,i,t)      h2 cost being delivered to the terminal gata
cgdd(g,gg,d,i,t)    h2 cost being delivered to the demand site
cgrs(g,d,i,t)       h2 cost being delivered to the demand site refueling station
bgt(g,i,t)          whether receive H2 from other terminal

indicator
;
cgp(g,i,t)$(PR.l(g,i,t)=0)=0;
cgta(g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))=0)=0;
cgt1(g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))=0)=0;
cgs(g,i,t)$(SRT.l(g,i,t)=0)=0;
cgtb(g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))=0)=0;
cgdt(g,gg,i,t)$(DTT.l(g,gg,i,t)=0)=0;
cgdd(g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)=0)=0;
cgrs(g,d,i,t)$(dtype(d)<>1 or hdi(g,d,i)<>1 or sum(gg,DTD.l(gg,g,d,i,t))=0)=0;
*cgp(g,i,t)=0;
*cgta(g,i,t)=0;
*cgt1(g,i,t)=0;
*cgs(g,i,t)=0;
*cgtb(g,i,t)=0;
*cgdt(g,gg,i,t)=0;
*cgdd(g,gg,d,i,t)=0;
*cgrs(g,d,i,t)=0;

bgt(g,i,t)$(sum(gg,DTT.l(gg,g,i,t))=0)=0;
bgt(g,i,t)$(sum(gg,DTT.l(gg,g,i,t))<>0)=1;

indicator=0
*smin((g,i,t)$(PR.l(g,i,t)<>0),cgp(g,i,t))*
*smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),cgta(g,i,t))*
*smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),cgt1(g,i,t))*
*smin((g,i,t)$(SRT.l(g,i,t)<>0),cgs(g,i,t))*smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),cgtb(g,i,t))*
*smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),cgdt(g,gg,i,t))*smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),cgdd(g,gg,d,i,t))*
*smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),cgrs(g,d,i,t))
;
Display indicator;

while(indicator=0,
*h2 cost out of plant gate
loop((g,i,t)$(PR.l(g,i,t)<>0 and cgp(g,i,t)=0),
    cgp(g,i,t)=sum((p,e)$(gpp(g,p,e,i)),ACCAPEXP.l(g,p,e,i,t)+FXOPEXP.l(g,p,e,i,t)+VAOPEXP.l(g,p,e,i,t))/(PR.l(g,i,t)*1000*365)*1e6;
    );
*h2 cost at the plant gate of terminal
loop((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0 and cgta(g,i,t)=0),
    if(bgt(g,i,t)=0,
      if(cgp(g,i,t)<>0,
        cgta(g,i,t)=(PR.l(g,i,t)*cgp(g,i,t)*1000*365*1e-6)/(PR.l(g,i,t)*1000*365)*1e6;
        );
      );
    if(bgt(g,i,t)<>0,
      if((smin(gg$(DTT.l(gg,g,i,t)<>0),cgdt(gg,g,i,t))<>0),
        cgta(g,i,t)=(sum(gg$(DTT.l(gg,g,i,t)<>0),DTT.l(gg,g,i,t)*(1-lossd(i)-bogd(i)*dgg(gg,g,i)/1000)*cgdt(gg,g,i,t)*1000*365*1e-6)+PR.l(g,i,t)*cgp(g,i,t)*1000*365*1e-6)/((sum(gg,DTT.l(gg,g,i,t)*(1-lossd(i)-bogd(i)*dgg(gg,g,i)/1000))+PR.l(g,i,t))*1000*365)*1e6;
        );
      );
    );
*h2 cost after first process in terminal
loop((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0 and cgt1(g,i,t)=0),
    if(smin(ii$(TRT1.l(g,ii,i,t)<>0),cgta(g,ii,t))<>0,
      cgt1(g,i,t)=sum(ii$(TRT1.l(g,ii,i,t)<>0),cgta(g,ii,t)*TRT1.l(g,ii,i,t)*1000*365*1e-6+(ACCAPEXT1.l(g,ii,i,t)+FXOPEXT1.l(g,ii,i,t)+VAOPEXT1.l(g,ii,i,t)))
                 /sum(ii$(TRT1.l(g,ii,i,t)<>0),TRT1.l(g,ii,i,t)*(1-losst1(g,ii,i))*1000*365)*1e6;
      );
    );
*h2 cost after storage
loop((g,i,t)$(SRT.l(g,i,t)<>0 and cgs(g,i,t)=0),
    if(cgt1(g,i,t)<>0,
       cgs(g,i,t)=(cgt1(g,i,t)*SRT.l(g,i,t)/stt(g,i)*1000*365*1e-6+(ACCAPEXS.l(g,i,t)+FXOPEXS.l(g,i,t)+VAOPEXS.l(g,i,t)))/(SRT.l(g,i,t)/stt(g,i)*1000*365)*1e6;
      );
    );
*h2 cost out of terminal gate
loop((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0 and cgtb(g,i,t)=0),
    if(smin(ii$(TRT2.l(g,ii,i,t)<>0),cgs(g,ii,t))<>0 and smin(ii$(TRT3.l(g,ii,i,t)<>0),cgta(g,ii,t))<>0,
      cgtb(g,i,t)=(sum(ii$(TRT2.l(g,ii,i,t)<>0),cgs(g,ii,t)*TRT2.l(g,ii,i,t)*1000*365*1e-6+(ACCAPEXT2.l(g,ii,i,t)+FXOPEXT2.l(g,ii,i,t)+VAOPEXT2.l(g,ii,i,t)))
                  +sum(ii$(TRT3.l(g,ii,i,t)<>0),cgta(g,ii,t)*TRT3.l(g,ii,i,t)*1000*365*1e-6+(ACCAPEXT3.l(g,ii,i,t)+FXOPEXT3.l(g,ii,i,t)+VAOPEXT3.l(g,ii,i,t))))
                 /(sum(ii$(TRT2.l(g,ii,i,t)<>0),TRT2.l(g,ii,i,t)*(1-losst2(g,ii,i))*1000*365)+sum(ii$(TRT3.l(g,ii,i,t)<>0),TRT3.l(g,ii,i,t)*(1-losst3(g,ii,i))*1000*365))*1e6;
      );
    );
*h2 cost being delivered to the terminal gata
loop((g,gg,i,t)$(tki(i) and DTT.l(g,gg,i,t)<>0 and cgdt(g,gg,i,t)=0),
    if(cgtb(g,i,t)<>0,
       cgdt(g,gg,i,t)=(cgtb(g,i,t)*DTT.l(g,gg,i,t)*1000*365*1e-6
                   +(ACCAPEXTKT.l(g,gg,i,t)+FXOPEXTKT.l(g,gg,i,t)+VAOPEXTKT.l(g,gg,i,t)+ACCAPEXTTT.l(g,gg,i,t)+FXOPEXTTT.l(g,gg,i,t)+VAOPEXTTT.l(g,gg,i,t)))
                  /(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*1000*365)*1e6;
      );
    );
loop((g,gg,i,t)$(spi(i) and DTT.l(g,gg,i,t)<>0 and cgdt(g,gg,i,t)=0),
    if(cgtb(g,i,t)<>0,
       cgdt(g,gg,i,t)=(cgtb(g,i,t)*DTT.l(g,gg,i,t)*1000*365*1e-6
                   +(ACCAPEXSP.l(g,gg,i,t)+FXOPEXSP.l(g,gg,i,t)+VAOPEXSP.l(g,gg,i,t)))
                  /(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*1000*365)*1e6;
      );
    );
loop((g,gg,i,t)$(pei(i) and DTT.l(g,gg,i,t)<>0 and cgdt(g,gg,i,t)=0),
    if(cgtb(g,i,t)<>0,
       cgdt(g,gg,i,t)=(cgtb(g,i,t)*DR.l(g,gg,i,t)*1000*365*1e-6
                   +(ACCAPEXPET.l(g,gg,i,t)+FXOPEXPET.l(g,gg,i,t)+VAOPEXPET.l(g,gg,i,t)))
                  /(DR.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*1000*365)*1e6;
      );
    );    
*h2 cost being delivered to the demand site
loop((g,gg,d,i,t)$(tki(i) and DTD.l(g,gg,d,i,t)<>0 and cgdd(g,gg,d,i,t)=0),
    if(cgtb(g,i,t)<>0,
       cgdd(g,gg,d,i,t)=(cgtb(g,i,t)*DTD.l(g,gg,d,i,t)*1000*365*1e-6
                   +(ACCAPEXTKD.l(g,gg,d,i,t)+FXOPEXTKD.l(g,gg,d,i,t)+VAOPEXTKD.l(g,gg,d,i,t)+ACCAPEXTTD.l(g,gg,d,i,t)+FXOPEXTTD.l(g,gg,d,i,t)+VAOPEXTTD.l(g,gg,d,i,t)))
                  /(DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*1000*365)*1e6;
      );
    );
loop((g,gg,d,i,t)$(pei(i) and DTD.l(g,gg,d,i,t)<>0 and cgdd(g,gg,d,i,t)=0),
    if(cgtb(g,i,t)<>0,
       cgdd(g,gg,d,i,t)=(cgtb(g,i,t)*DTD.l(g,gg,d,i,t)*1000*365*1e-6
                   +(ACCAPEXPED.l(gg,d,i,t)+FXOPEXPED.l(gg,d,i,t)+VAOPEXPED.l(gg,d,i,t))*(DTD.l(g,gg,d,i,t)/(sum(ggg,DTD.l(ggg,gg,d,i,t))))
                   +(ACCAPEXPET.l(g,gg,i,t)+FXOPEXPET.l(g,gg,i,t)+VAOPEXPET.l(g,gg,i,t))*(DTD.l(g,gg,d,i,t)/DR.l(g,gg,i,t)))
                  /(DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*1000*365)*1e6;
      );
    );
*h2 cost at demand site refueling station
loop((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0 and cgrs(g,d,i,t)=0),
    if(smin(gg$(DTD.l(gg,g,d,i,t)<>0),cgdd(gg,g,d,i,t))<>0,
       cgrs(g,d,i,t)=(sum(gg$(hgg(gg,g)),cgdd(gg,g,d,i,t)*DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)))*1000*365*1e-6
                   +(ACCAPEXRS.l(g,d,i,t)+FXOPEXRS.l(g,d,i,t)+VAOPEXRS.l(g,d,i,t)))
                  /(sum((gg)$(hgg(gg,g)),DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000))*(1-lossrs(g,d,i)))*1000*365)*1e6;
      );
    );

*cgta(g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0)=1;
*cgt1(g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0)=1;
*cgs(g,i,t)$(SRT.l(g,i,t)<>0)=1;
*cgtb(g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0)=1;
*cgdt(g,gg,i,t)$(DTT.l(g,gg,i,t)<>0)=1;
*cgdd(g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0)=1;
*cgrs(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0)=1;

*indicator=smin((g,i,t)$(PR.l(g,i,t)<>0),cgp(g,i,t))*
*smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),cgta(g,i,t))*
*smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),cgt1(g,i,t))*
*smin((g,i,t)$(SRT.l(g,i,t)<>0),cgs(g,i,t))*
*smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),cgtb(g,i,t))*
*smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),cgdt(g,gg,i,t))*
*smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),cgdd(g,gg,d,i,t))*
*smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),cgrs(g,d,i,t));

if(smin((g,i,t)$(PR.l(g,i,t)<>0),cgp(g,i,t))<>INF,
indicator=smin((g,i,t)$(PR.l(g,i,t)<>0),cgp(g,i,t));
);
if(smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),cgta(g,i,t))<>INF,
indicator=indicator*smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),cgta(g,i,t));
);
if(smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),cgt1(g,i,t))<>INF,
indicator=indicator*smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),cgt1(g,i,t));
);
if(smin((g,i,t)$(SRT.l(g,i,t)<>0),cgs(g,i,t))<>INF,
indicator=indicator*smin((g,i,t)$(SRT.l(g,i,t)<>0),cgs(g,i,t));
);
if(smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),cgtb(g,i,t))<>INF,
indicator=indicator*smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),cgtb(g,i,t));
);
if(smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),cgdt(g,gg,i,t))<>INF,
indicator=indicator*smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),cgdt(g,gg,i,t));
);
if(smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),cgdd(g,gg,d,i,t))<>INF,
indicator=indicator*smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),cgdd(g,gg,d,i,t));
);
if(smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),cgrs(g,d,i,t))<>INF,
indicator=indicator*smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),cgrs(g,d,i,t));
);

);

Display indicator;
Display cgp,cgta,cgt1,cgs,cgtb,cgdt,cgdd,cgrs;
*$offtext

*$ontext
Parameter
c2gp(g,i,t)          co2 emission of h2 out of plant gate
c2gta(g,i,t)         co2 emission of h2 at the plant gate of terminal
c2gt1(g,i,t)         co2 emission of h2 after first process in terminal
c2gs(g,i,t)          co2 emission of h2 after storage
c2gtb(g,i,t)         co2 emission of h2 out of terminal gate
c2gdt(g,gg,i,t)      co2 emission of h2 being delivered to the terminal gata
c2gdd(g,gg,d,i,t)    co2 emission of h2 being delivered to the demand site
c2grs(g,d,i,t)       co2 emission of h2 being delivered to the demand site refueling station

bc2gp(g,i,t)          co2 emission of h2 out of plant gate
bc2gta(g,i,t)         co2 emission of h2 at the plant gate of terminal
bc2gt1(g,i,t)         co2 emission of h2 after first process in terminal
bc2gs(g,i,t)          co2 emission of h2 after storage
bc2gtb(g,i,t)         co2 emission of h2 out of terminal gate
bc2gdt(g,gg,i,t)      co2 emission of h2 being delivered to the terminal gata
bc2gdd(g,gg,d,i,t)    co2 emission of h2 being delivered to the demand site
bc2grs(g,d,i,t)       co2 emission of h2 being delivered to the demand site refueling station

indicator2
;
c2gp(g,i,t)$(PR.l(g,i,t)=0)=0;
c2gta(g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))=0)=0;
c2gt1(g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))=0)=0;
c2gs(g,i,t)$(SRT.l(g,i,t)=0)=0;
c2gtb(g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))=0)=0;
c2gdt(g,gg,i,t)$(DTT.l(g,gg,i,t)=0)=0;
c2gdd(g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)=0)=0;
c2grs(g,d,i,t)$(dtype(d)<>1 or hdi(g,d,i)<>1 or sum(gg,DTD.l(gg,g,d,i,t))=0)=0;

bc2gp(g,i,t)$(PR.l(g,i,t)=0)=0;
bc2gta(g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))=0)=0;
bc2gt1(g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))=0)=0;
bc2gs(g,i,t)$(SRT.l(g,i,t)=0)=0;
bc2gtb(g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))=0)=0;
bc2gdt(g,gg,i,t)$(DTT.l(g,gg,i,t)=0)=0;
bc2gdd(g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)=0)=0;
bc2grs(g,d,i,t)$(dtype(d)<>1 or hdi(g,d,i)<>1 or sum(gg,DTD.l(gg,g,d,i,t))=0)=0;

indicator2=0
*smin((g,i,t)$(PR.l(g,i,t)<>0),bc2gp(g,i,t))*smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),bc2gta(g,i,t))*smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),bc2gt1(g,i,t))*
*smin((g,i,t)$(SRT.l(g,i,t)<>0),bc2gs(g,i,t))*smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),bc2gtb(g,i,t))*
*smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),bc2gdt(g,gg,i,t))*smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),bc2gdd(g,gg,d,i,t))*
*smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),bc2grs(g,d,i,t))
;
Display indicator2;


while(indicator2=0,

*co2 emission of h2 out of plant gate
loop((g,i,t)$(PR.l(g,i,t)<>0 and bc2gp(g,i,t)=0),
    c2gp(g,i,t)=sum((p,e)$(gpp(g,p,e,i)),CO2P.l(g,p,e,i,t))/(PR.l(g,i,t)*365);
*+CO2P2.l(g,p,e,i,t)
    bc2gp(g,i,t)=1;
    );
*co2 emission of h2 at the plant gate of terminal
loop((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0 and bc2gta(g,i,t)=0),
    if(bgt(g,i,t)=0,
      if(bc2gp(g,i,t)<>0,
        c2gta(g,i,t)=(PR.l(g,i,t)*c2gp(g,i,t)*365)/(PR.l(g,i,t)*365);
        bc2gta(g,i,t)=1;
        );
      );
    if(bgt(g,i,t)=1,
      if((smin(gg$(DTT.l(gg,g,i,t)<>0),bc2gdt(gg,g,i,t))<>0),
        c2gta(g,i,t)=(sum(gg$(DTT.l(gg,g,i,t)<>0),DTT.l(gg,g,i,t)*(1-lossd(i)-bogd(i)*dgg(gg,g,i)/1000)*c2gdt(gg,g,i,t)*365)+PR.l(g,i,t)*c2gp(g,i,t)*365)/((sum(gg,DTT.l(gg,g,i,t)*(1-lossd(i)-bogd(i)*dgg(gg,g,i)/1000))+PR.l(g,i,t))*365);
        bc2gta(g,i,t)=1;
        );
      );
    );
*co2 emission of h2 after first process in terminal
loop((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0 and bc2gt1(g,i,t)=0),
    if(smin(ii$(TRT1.l(g,ii,i,t)<>0),bc2gta(g,ii,t))<>0,
      c2gt1(g,i,t)=sum(ii$(TRT1.l(g,ii,i,t)<>0),c2gta(g,ii,t)*TRT1.l(g,ii,i,t)*365+(CO2T1.l(g,ii,i,t)))
                 /sum(ii$(TRT1.l(g,ii,i,t)<>0),TRT1.l(g,ii,i,t)*(1-losst1(g,ii,i))*365);
      bc2gt1(g,i,t)=1;
      );
    );
*co2 emission of h2 after storage
loop((g,i,t)$(SRT.l(g,i,t)<>0 and bc2gs(g,i,t)=0),
    if(bc2gt1(g,i,t)<>0,
       c2gs(g,i,t)=(c2gt1(g,i,t)*SRT.l(g,i,t)/stt(g,i)*365+(CO2S.l(g,i,t)))/(SRT.l(g,i,t)/stt(g,i)*365);
       bc2gs(g,i,t)=1;
      );
    );
*co2 emission of h2 out of terminal gate
loop((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0 and bc2gtb(g,i,t)=0),
    if(smin(ii$(TRT2.l(g,ii,i,t)<>0),bc2gs(g,ii,t))<>0 and smin(ii$(TRT3.l(g,ii,i,t)<>0),bc2gta(g,ii,t))<>0,
      c2gtb(g,i,t)=(sum(ii$(TRT2.l(g,ii,i,t)<>0),c2gs(g,ii,t)*TRT2.l(g,ii,i,t)*365+(CO2T2.l(g,ii,i,t)))
                  +sum(ii$(TRT3.l(g,ii,i,t)<>0),c2gta(g,ii,t)*TRT3.l(g,ii,i,t)*365+(CO2T3.l(g,ii,i,t))))
                 /(sum(ii$(TRT2.l(g,ii,i,t)<>0),TRT2.l(g,ii,i,t)*(1-losst2(g,ii,i))*365)+sum(ii$(TRT3.l(g,ii,i,t)<>0),TRT3.l(g,ii,i,t)*(1-losst3(g,ii,i))*365));
      bc2gtb(g,i,t)=1;
      );
    );
*co2 emission of h2 being delivered to the terminal gata
loop((g,gg,i,t)$(tki(i) and DTT.l(g,gg,i,t)<>0 and bc2gdt(g,gg,i,t)=0),
    if(bc2gtb(g,i,t)<>0,
       c2gdt(g,gg,i,t)=(c2gtb(g,i,t)*DTT.l(g,gg,i,t)*365+(CO2TKT.l(g,gg,i,t)+CO2TTT.l(g,gg,i,t)))
                  /(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);
       bc2gdt(g,gg,i,t)=1;
      );
    );
loop((g,gg,i,t)$(spi(i) and DTT.l(g,gg,i,t)<>0 and bc2gdt(g,gg,i,t)=0),
    if(bc2gtb(g,i,t)<>0,
       c2gdt(g,gg,i,t)=(c2gtb(g,i,t)*DTT.l(g,gg,i,t)*365+(CO2SP.l(g,gg,i,t)))
                  /(DTT.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);
       bc2gdt(g,gg,i,t)=1;
      );
    );
loop((g,gg,i,t)$(pei(i) and DTT.l(g,gg,i,t)<>0 and bc2gdt(g,gg,i,t)=0),
    if(bc2gtb(g,i,t)<>0,
       c2gdt(g,gg,i,t)=(c2gtb(g,i,t)*DR.l(g,gg,i,t)*365+(CO2PET.l(g,gg,i,t)))
                  /(DR.l(g,gg,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000))*365);
       bc2gdt(g,gg,i,t)=1;
      );
    ); 
*co2 emission of h2 being delivered to the demand site
loop((g,gg,d,i,t)$(tki(i) and DTD.l(g,gg,d,i,t)<>0 and bc2gdd(g,gg,d,i,t)=0),
    if(bc2gtb(g,i,t)<>0,
       c2gdd(g,gg,d,i,t)=(c2gtb(g,i,t)*DTD.l(g,gg,d,i,t)*365
                  +(CO2TKD.l(g,gg,d,i,t)+CO2TTD.l(g,gg,d,i,t)))
                  /(DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*365);
       bc2gdd(g,gg,d,i,t)=1;
      );
    );
loop((g,gg,d,i,t)$(pei(i) and DTD.l(g,gg,d,i,t)<>0 and bc2gdd(g,gg,d,i,t)=0),
    if(bc2gtb(g,i,t)<>0,
       c2gdd(g,gg,d,i,t)=(c2gtb(g,i,t)*DTD.l(g,gg,d,i,t)*365
                   +(CO2PED.l(gg,d,i,t))*(DTD.l(g,gg,d,i,t)/(sum(ggg,DTD.l(ggg,gg,d,i,t))))
                   +(CO2PET.l(g,gg,i,t))*(DTD.l(g,gg,d,i,t)/DR.l(g,gg,i,t)))
                  /(DTD.l(g,gg,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(g,gg,i)/1000+bogd(i)*dgdi(gg,d,i)/1000))*365);
       bc2gdd(g,gg,d,i,t)=1;
      );
    );
*co2 emission of h2 at demand site refueling station
loop((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0 and bc2grs(g,d,i,t)=0),
    if(smin(gg$(DTD.l(gg,g,d,i,t)<>0),bc2gdd(gg,g,d,i,t))<>0,
       c2grs(g,d,i,t)=(sum(gg$(hgg(gg,g)),c2gdd(gg,g,d,i,t)*DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000)))*365+(CO2RS.l(g,d,i,t)))
                  /(sum((gg)$(hgg(gg,g)),DTD.l(gg,g,d,i,t)*(1-lossd(i)-(bogd(i)*dgg(gg,g,i)/1000+bogd(i)*dgdi(g,d,i)/1000))*(1-lossrs(g,d,i)))*365);
       bc2grs(g,d,i,t)=1;
      );
    );
*bc2gta(g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0)=1;
*bc2gt1(g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0)=1;
*bc2gs(g,i,t)$(SRT.l(g,i,t)<>0)=1;
*bc2gtb(g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0)=1;
*bc2gdt(g,gg,i,t)$(DTT.l(g,gg,i,t)<>0)=1;
*bc2gdd(g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0)=1;
*bc2grs(g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0)=1;

*indicator2=smin((g,i,t)$(PR.l(g,i,t)<>0),bc2gp(g,i,t))*
*smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),bc2gta(g,i,t))*
*smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),bc2gt1(g,i,t))*
*smin((g,i,t)$(SRT.l(g,i,t)<>0),bc2gs(g,i,t))*
*smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),bc2gtb(g,i,t))*
*smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),bc2gdt(g,gg,i,t))*
*smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),bc2gdd(g,gg,d,i,t))*
*smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),bc2grs(g,d,i,t));

if(smin((g,i,t)$(PR.l(g,i,t)<>0),bc2gp(g,i,t))<>INF,
indicator2=smin((g,i,t)$(PR.l(g,i,t)<>0),bc2gp(g,i,t));
);
if(smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),bc2gta(g,i,t))<>INF,
indicator2=indicator2*smin((g,i,t)$((sum(ii,TRT1.l(g,i,ii,t))+sum(ii,TRT3.l(g,i,ii,t)))<>0),bc2gta(g,i,t));
);
if(smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),bc2gt1(g,i,t))<>INF,
indicator2=indicator2*smin((g,i,t)$(sum(ii,TRT1.l(g,ii,i,t))<>0),bc2gt1(g,i,t));
);
if(smin((g,i,t)$(SRT.l(g,i,t)<>0),bc2gs(g,i,t))<>INF,
indicator2=indicator2*smin((g,i,t)$(SRT.l(g,i,t)<>0),bc2gs(g,i,t));
);
if(smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),bc2gtb(g,i,t))<>INF,
indicator2=indicator2*smin((g,i,t)$((sum(ii,TRT2.l(g,ii,i,t))+sum(ii,TRT3.l(g,ii,i,t)))<>0),bc2gtb(g,i,t));
);
if(smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),bc2gdt(g,gg,i,t))<>INF,
indicator2=indicator2*smin((g,gg,i,t)$(DTT.l(g,gg,i,t)<>0),bc2gdt(g,gg,i,t));
);
if(smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),bc2gdd(g,gg,d,i,t))<>INF,
indicator2=indicator2*smin((g,gg,d,i,t)$(DTD.l(g,gg,d,i,t)<>0),bc2gdd(g,gg,d,i,t));
);
if(smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),bc2grs(g,d,i,t))<>INF,
indicator2=indicator2*smin((g,d,i,t)$(dtype(d)=1 and hdi(g,d,i)=1 and sum(gg,DTD.l(gg,g,d,i,t))<>0),bc2grs(g,d,i,t));
);

);

Display indicator2;
Display c2gp,c2gta,c2gt1,c2gs,c2gtb,c2gdt,c2gdd,c2grs,bc2gp,bc2gta,bc2gt1,bc2gs,bc2gtb,bc2gdt,bc2gdd,bc2grs;
*$offtext

parameters
nzprn(g,p,e,i,t),nzprt(g,p,e,i,t),nztrt1(g,i,ii,t),nztrt2(g,i,ii,t),nztrt3(g,i,ii,t),nzsrt(g,i,t),
nzdtd(gg,g,d,i,t),nzdtt(g,gg,i,t),nzcdr(g,gg,t)
;
nzprn(g,p,e,i,t)$(PRN.l(g,p,e,i,t)<>0)=PRN.l(g,p,e,i,t);
nzprt(g,p,e,i,t)$(PRT.l(g,p,e,i,t)<>0)=PRT.l(g,p,e,i,t);
nztrt1(g,i,ii,t)$(TRT1.l(g,i,ii,t)<>0)=TRT1.l(g,i,ii,t);
nztrt2(g,i,ii,t)$(TRT2.l(g,i,ii,t)<>0)=TRT2.l(g,i,ii,t);
nztrt3(g,i,ii,t)$(TRT3.l(g,i,ii,t)<>0)=TRT3.l(g,i,ii,t);
nzsrt(g,i,t)$(SRT.l(g,i,t)<>0)=SRT.l(g,i,t);
nzdtd(gg,g,d,i,t)$(DTD.l(gg,g,d,i,t)<>0)=DTD.l(gg,g,d,i,t);
nzdtt(g,gg,i,t)$(DTT.l(g,gg,i,t)<>0)=DTT.l(g,gg,i,t);
nzcdr(g,gg,t)$(CDR.l(g,gg,t)<>0)=CDR.l(g,gg,t);

Display nzprn,nzprt,nztrt1,nztrt2,nztrt3,nzsrt,nzdtd,nzdtt,nzcdr;

Parameters
nzco2p(g,p,e,i,t),nzco2t1(g,i,ii,t),nzco2t2(g,i,ii,t),nzco2t3(g,i,ii,t),nzco2s(g,i,t),nzco2rs(g,d,i,t),nzco2rsp(g,d,i,t),
nzco2tk(g,i,t),nzco2tt(g,i,t),nzco2tkt(g,gg,i,t),nzco2ttt(g,gg,i,t),nzco2tkd(g,gg,d,i,t),nzco2ttd(g,gg,d,i,t),nzco2sp(g,gg,i,t),nzco2pet(g,gg,i,t),nzco2ped(g,d,i,t);

nzco2p(g,p,e,i,t)$(CO2P.l(g,p,e,i,t)<>0)=CO2P.l(g,p,e,i,t);
nzco2t1(g,i,ii,t)$(CO2T1.l(g,i,ii,t)<>0)=CO2T1.l(g,i,ii,t);
nzco2t2(g,i,ii,t)$(CO2T2.l(g,i,ii,t)<>0)=CO2T2.l(g,i,ii,t);
nzco2t3(g,i,ii,t)$(CO2T3.l(g,i,ii,t)<>0)=CO2T3.l(g,i,ii,t);
nzco2s(g,i,t)$(CO2S.l(g,i,t)<>0)=CO2S.l(g,i,t);
nzco2rs(g,d,i,t)$(CO2RS.l(g,d,i,t)<>0)=CO2RS.l(g,d,i,t);
nzco2rsp(g,d,i,t)$(CO2RSP.l(g,d,i,t)<>0)=CO2RSP.l(g,d,i,t);
nzco2tk(g,i,t)$(CO2TK.l(g,i,t)<>0)=CO2TK.l(g,i,t);
nzco2tt(g,i,t)$(CO2TT.l(g,i,t)<>0)=CO2TT.l(g,i,t);
nzco2tkt(g,gg,i,t)$(CO2TKT.l(g,gg,i,t)<>0)=CO2TKT.l(g,gg,i,t);
nzco2ttt(g,gg,i,t)$(CO2TTT.l(g,gg,i,t)<>0)=CO2TTT.l(g,gg,i,t);
nzco2tkd(g,gg,d,i,t)$(CO2TKD.l(g,gg,d,i,t)<>0)=CO2TKD.l(g,gg,d,i,t);
nzco2ttd(g,gg,d,i,t)$(CO2TTD.l(g,gg,d,i,t)<>0)=CO2TTD.l(g,gg,d,i,t);

nzco2sp(g,gg,i,t)$(CO2SP.l(g,gg,i,t)<>0)=CO2SP.l(g,gg,i,t);
nzco2pet(g,gg,i,t)$(CO2PET.l(g,gg,i,t)<>0)=CO2PET.l(g,gg,i,t);
nzco2ped(g,d,i,t)$(CO2PED.l(g,d,i,t)<>0)=CO2PED.l(g,d,i,t);

Display nzco2p,nzco2t1,nzco2t2,nzco2t3,nzco2s,nzco2rs,nzco2rsp,nzco2tk,nzco2tt,nzco2tkt,nzco2ttt,nzco2tkd,nzco2ttd,nzco2sp,nzco2pet,nzco2ped;

Parameters
costt(t)
co2(t)
;

costt(t)=
(
sum((g,p,e,i)$(gpp(g,p,e,i)),ACCAPEXP.l(g,p,e,i,t)+FXOPEXP.l(g,p,e,i,t)+VAOPEXP.l(g,p,e,i,t))
*+VAOPEXP2.l(g,p,e,i,t)
+sum((g,i,ii)$(gtii1(g,i,ii)),ACCAPEXT1.l(g,i,ii,t)+FXOPEXT1.l(g,i,ii,t)+VAOPEXT1.l(g,i,ii,t))
+sum((g,i,ii)$(gtii2(g,i,ii)),ACCAPEXT2.l(g,i,ii,t)+FXOPEXT2.l(g,i,ii,t)+VAOPEXT2.l(g,i,ii,t))
+sum((g,i,ii)$(gtii3(g,i,ii)),ACCAPEXT3.l(g,i,ii,t)+FXOPEXT3.l(g,i,ii,t)+VAOPEXT3.l(g,i,ii,t))
+sum((g,i),ACCAPEXS.l(g,i,t)+FXOPEXS.l(g,i,t)+VAOPEXS.l(g,i,t))
+sum((g,d,i),ACCAPEXRS.l(g,d,i,t)+FXOPEXRS.l(g,d,i,t)+VAOPEXRS.l(g,d,i,t))
+sum((g,d,i),ACCAPEXRSP.l(g,d,i,t)+FXOPEXRSP.l(g,d,i,t)+VAOPEXRSP.l(g,d,i,t))
*+sum((g,i),ACCAPEXTK.l(g,i,t)+FXOPEXTK.l(g,i,t)+VAOPEXTK.l(g,i,t)+ACCAPEXTT.l(g,i,t)+FXOPEXTT.l(g,i,t)+VAOPEXTT.l(g,i,t))
+sum((g,gg,i),ACCAPEXTKT.l(g,gg,i,t)+FXOPEXTKT.l(g,gg,i,t)+VAOPEXTKT.l(g,gg,i,t)+ACCAPEXTTT.l(g,gg,i,t)+FXOPEXTTT.l(g,gg,i,t)+VAOPEXTTT.l(g,gg,i,t))
+sum((g,gg,d,i),ACCAPEXTKD.l(g,gg,d,i,t)+FXOPEXTKD.l(g,gg,d,i,t)+VAOPEXTKD.l(g,gg,d,i,t)+ACCAPEXTTD.l(g,gg,d,i,t)+FXOPEXTTD.l(g,gg,d,i,t)+VAOPEXTTD.l(g,gg,d,i,t))
+sum((g,gg,i),ACCAPEXSP.l(g,gg,i,t)+FXOPEXSP.l(g,gg,i,t)+VAOPEXSP.l(g,gg,i,t))
+sum((g,gg,i),ACCAPEXPET.l(g,gg,i,t)+FXOPEXPET.l(g,gg,i,t)+VAOPEXPET.l(g,gg,i,t))
+sum((g,d,i),ACCAPEXPED.l(g,d,i,t)+FXOPEXPED.l(g,d,i,t)+VAOPEXPED.l(g,d,i,t))
)/(sum((g,d),h2de(g,d,t))*1000*365)*1e6
;

co2(t)=
(
sum((g,p,e,i)$(gpp(g,p,e,i)),CO2P.l(g,p,e,i,t))
*+CO2P2.l(g,p,e,i,t)
+sum((g,i,ii)$(gtii1(g,i,ii)),CO2T1.l(g,i,ii,t))
+sum((g,i,ii)$(gtii2(g,i,ii)),CO2T2.l(g,i,ii,t))
+sum((g,i,ii)$(gtii3(g,i,ii)),CO2T3.l(g,i,ii,t))
+sum((g,i),CO2S.l(g,i,t))
+sum((g,d,i),CO2RS.l(g,d,i,t))
+sum((g,d,i),CO2RSP.l(g,d,i,t))
*+sum((g,i),CO2TK.l(g,i,t)+CO2TT.l(g,i,t))
+sum((g,gg,i),CO2TKT.l(g,gg,i,t)+CO2TTT.l(g,gg,i,t))
+sum((g,gg,d,i),CO2TKD.l(g,gg,d,i,t)+CO2TTD.l(g,gg,d,i,t))
+sum((g,gg,i),CO2SP.l(g,gg,i,t))
+sum((g,gg,i),CO2PET.l(g,gg,i,t))
+sum((g,d,i),CO2PED.l(g,d,i,t))
)/(sum((g,d),h2de(g,d,t))*365)
;
Display costt,co2;

execute_unload "H2SCResult.gdx";
