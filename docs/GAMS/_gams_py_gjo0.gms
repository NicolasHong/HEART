
  Sets
       c   country
       g   location
       t   time
       p   production
       e   energy
       d   demand
       i   h2form

  Parameters
       gridp(g,t) distance in thousands of miles
       gridef(g,t) distance in thousands of miles
       energyp(g,e,t) energy price

$if not set gdxincname $abort 'no include file name for data file provided'
$gdxin %gdxincname%
$load c,g,t,p,e,d,i,gridp,gridef,energyp
$gdxin  
  