# -*- coding: utf-8 -*-
"""
Piecewise gams model
"""

from __future__ import print_function   
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
import math
import re
import os
import pathlib
import sys
# Third party
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from gams import *

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local 
docs_dir = BASE_DIR/"docs"
docs_dir_gams = docs_dir/"GAMS"

def run_gams(filename,xx,yy,c,s,lo,up,t,de,mi,mk,time):
    #wdir=os.getcwd()
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(docs_dir_gams)
               
    db = ws.add_database() #prepare a gdx database for gams
    #
    # refer to transport4.py about importing data from python data strucuture
    #
    
    set_i_list = range(1,mi+1,1)
    set_i = [str(x) for x in set_i_list]    
    set_k_list = range(1,mk+2,1)
    set_k = [str(x) for x in set_k_list]
    #print(set_i,set_k)    
    i = db.add_set("i", 1, "data points")
    for ii in set_i:
        i.add_record(ii)
    
    k = db.add_set("k", 1, "break points")
    for kk in set_k:
        k.add_record(kk)

    x = db.add_parameter_dc("x", [i], "data point x")
    for index,val in enumerate(xx):
        x.add_record(str(index+1)).value = val

    y = db.add_parameter_dc("y", [i], "data point y")
    for index,val in enumerate(yy):
        y.add_record(str(index+1)).value = val

    coef = db.add_parameter("coef", 0, "coefficient")
    coef.add_record().value = c

    scaling = db.add_parameter("scaling", 0, "scaling factor")
    scaling.add_record().value = s

    train = db.add_parameter("train", 0, "train number")
    train.add_record().value = t

    start = db.add_parameter("start", 0, "lower bound")
    start.add_record().value = lo

    end = db.add_parameter("end", 0, "upper bound")
    end.add_record().value = up
    
    delta = db.add_parameter("delta", 0, "absolute error")
    delta.add_record().value = de
    
    opt = ws.add_options()        
    opt.defines["gdxincname"] = db.name            
    #t1 = ws.add_job_from_file(filename)  # Need to save .gms file in docs_dir
    t1 = ws.add_job_from_string(get_model_text())   # Need to define a get_model_text function
    file = open(os.path.join(ws.working_directory, "cplex.opt"), "w")
    file.write(f"reslim={time}\nthreads=0\noptcr=0")
    file.close()
    file = open(os.path.join(ws.working_directory, "baron.opt"), "w")
    file.write(f"reslim={time}\noptcr=0")
    file.close()    
    opt.optfile = 1    
    t1.run(opt, databases = db,output=sys.stdout) #output=sys.stdout to pirnt log file 
    return t1

def read_gams_result(t1):
    for rec in t1.out_db["numberofk"]:
        number_k = rec.value

    #print(number_k)
    ka = []
    kb = []
    kx = []
    deltak = []
    n = 1
    for rec in t1.out_db["kaa"]:
        if n <= number_k:
            ka.append(rec.value)
        n = n + 1        
    n = 1
    for rec in t1.out_db["kbb"]:
        if n <= number_k:
            kb.append(rec.value)
        n = n + 1
    n = 1
    for rec in t1.out_db["kx"]:
        if n <= number_k+1:
            kx.append(rec.value)
        n = n + 1    
    #print(ka,kb,kx)
    n = 1
    for rec in t1.out_db["deltak"]:
        if n <= number_k:
            deltak.append(rec.value)
        n = n + 1 
    #print(deltak)   
    return ka,kb,kx,deltak    

def get_model_text():
    return '''
Sets
k,i  
;
Parameters
coef,scaling,start,end,delta,x(i),y(i),train;

$if not set gdxincname $abort 'no include file name for data file provided'
$gdxin %gdxincname%
$load k,i,coef,scaling,start,end,delta,x,y,train
$gdxin

alias(i,ii);
Sets
KI(k)   intervals
KIM(k)  intermediate intervals without last one
;
Parameters
xlo(i),xup(i)
aup,alo,bup,blo
yup(i),ylo(i)
yylo(i),yyup(i)
;

KI(k)$(ord(k)<>1)=yes;
KIM(k)$(ord(k)<>1 and ord(k)<>card(k))=yes;
Display KI, KIM;

Display x,y;

xlo(i)=sum(ii$(ord(ii)=card(ii)),x(ii))-x(i);
xup(i)=x(i)-sum(ii$(ord(ii)=1),x(ii));
Display xlo,xup;

aup=smax(i$(ord(i)<>card(i)),(y(i+1)-y(i))/(x(i+1)-x(i)));
alo=smin(i$(ord(i)<>card(i)),(y(i+1)-y(i))/(x(i+1)-x(i)));
bup=sum(i$(ord(i)=card(i)),y(i))-alo*sum(i$(ord(i)=card(i)),x(i));
blo=sum(i$(ord(i)=card(i)),y(i))-aup*sum(i$(ord(i)=card(i)),x(i));
Display aup,alo,bup,blo;

yup(i)=aup*x(i)+bup;
ylo(i)=alo*x(i)+blo;
Display yup,ylo;

yyup(i)=yup(i)-ylo(i);
yylo(i)=ylo(i)-yup(i);
Display yylo,yyup;

Variables
A(k)    slope of segment k
B(k)    intercept of segment k
XB(k)   x-coordinate of break point k
YA(i,k) disaggregated approximation of point i at segment k
;
*bounds
A.lo(k)=alo;
A.up(k)=aup;
B.lo(k)=blo;
B.up(k)=bup;
YA.lo(i,k)=ylo(i);
YA.up(i,k)=yup(i);

*Fixed values
A.fx(k)$(not KI(k))=0;
B.fx(k)$(not KI(k))=0;
YA.fx(i,k)$(not KI(k))=0;

Positive Variables
E(i)    absolute error at point i
P1(i,k) slack variables
P2(i,k) slack variables
Q1(i,k) slack variables
Q2(i,k) slack variables
;

Binary variables
U(i,k)  indicators for P1 and Q1
V(i,k)  indicators for P2 and Q2
W(k)    indicators for segment k
Z(i,k)  indicators for point i in segment k
ZF(i,k) indicators for point i is the first point in segment k
ZL(i,k) indicators for point i is the last point in segment k
;
*Fixed values
U.fx(i,k)$(not KIM(k))=0;
V.fx(i,k)$(not KIM(k))=0;
W.fx(k)$(not KI(k))=0;
Z.fx(i,k)$(not KI(k))=0;
ZF.fx(i,k)$(not KI(k))=0;
ZL.fx(i,k)$(not KI(k))=0;

Parameter
aa,bb
;
Positive Variables
XX;
Variable
obj;

Equations
e2,e3,e4a,e4b,e5,e6,e7,e8
obje1
;

e2(k)$(KI(k))..     XB(k-1)=l=XB(k);
e3(i)..             sum(k$(KI(k)),Z(i,k))=e=1;
e4a(i,k)$(KI(k))..  x(i)=g=XB(k-1)-xlo(i)*(1-Z(i,k));
e4b(i,k)$(KI(k))..  x(i)=l=XB(k)+xup(i)*(1-Z(i,k));
e5(i,k)$(KI(k))..   YA(i,k)=e=x(i)*A(k)+B(k);
*e6(i,k)$(KI(k))..   E(i)=g=YA(i,k)-y(i)-(yup(i)-y(i))*(1-Z(i,k));
*e7(i,k)$(KI(k))..   E(i)=g=y(i)-YA(i,k)-(y(i)-ylo(i))*(1-Z(i,k));
e6(i,k)$(KI(k))..   0=g=YA(i,k)/(y(i)+1e-6)-y(i)/(y(i)+1e-6)-(yup(i)/(y(i)+1e-6)-y(i)/(y(i)+1e-6))*(1-Z(i,k));
e7(i,k)$(KI(k))..   E(i)=g=y(i)/(y(i)+1e-6)-YA(i,k)/(y(i)+1e-6)-(y(i)/(y(i)+1e-6)-ylo(i)/(y(i)+1e-6))*(1-Z(i,k));
e8(k)$(KIM(k))..    XB(k)*A(k+1)+B(k+1)=e=XB(k)*A(k)+B(k);

obje1..             obj=e=sum(i,E(i)*E(i));


Equations
e17,e18,e19,e20,e21,e22,e23
e25,e26,e27,e28,e29,e30,e31
obje2
;

e17(i,k)$(KI(k))..  Z(i,k)=e=Z(i-1,k)+ZF(i,k)-ZL(i-1,k);
e18(k)$(KI(k))..    sum(i,ZF(i,k))=e=1;
e19(k)$(KI(k))..    sum(i,ZL(i,k))=e=1;
e20(i,k)$(KI(k))..  sum(ii$(ord(ii)<=ord(i)),ZF(ii,k))=g=sum(ii$(ord(ii)<=ord(i)),ZF(ii,k+1));
e21(i,k)$(KI(k))..  sum(ii$(ord(ii)<=ord(i)),ZL(ii,k))=g=sum(ii$(ord(ii)<=ord(i)),ZL(ii,k+1));
e22(i,k)$(KI(k))..  ZF(i,k)=l=Z(i,k);
e23(i,k)$(KI(k))..  ZL(i,k)=l=Z(i,k);

e25(i,k)$(KIM(k))..                      (x(i)*A(k+1)+B(k+1))-(x(i)*A(k)+B(k))=e=P1(i,k)-P2(i,k);
e26(i,k)$(KIM(k) and ord(i)<>card(i))..  (x(i+1)*A(k)+B(k))-(x(i+1)*A(k+1)+B(k+1))=e=Q1(i+1,k+1)-Q2(i+1,k+1);
e27(i,k)$(KIM(k))..                      P1(i,k)=l=(yyup(i))*(1-U(i,k));
e28(i,k)$(KIM(k) and ord(i)<>card(i))..  Q1(i+1,k+1)=l=(yyup(i+1))*(1-U(i,k));
e29(i,k)$(KIM(k))..                      P2(i,k)=l=(yyup(i))*(1-V(i,k));
e30(i,k)$(KIM(k) and ord(i)<>card(i))..  Q2(i+1,k+1)=l=(yyup(i+1))*(1-V(i,k));
e31(i,k)$(KIM(k))..                      U(i,k)+V(i,k)=e=ZL(i,k);

obje2..                                  obj=e=sum(i,E(i)*E(i));

Equations
e32,e33,e34,e35
obje3
;

e32(i)..                                 E(i)=l=delta;
e33(k)$(KI(k))..                         sum(i,ZF(i,k))=e=W(k);
e34(k)$(KI(k))..                         sum(i,ZL(i,k))=e=W(k);
e35(k)$(KI(k) and ord(k)<>card(k))..     W(k+1)=l=W(k);

obje3..                                  obj=e=sum(k$(KI(k)),ord(k)*W(k));

Equations
e38,e39,e40,e41
;
e38(i,k)$(KIM(k))..                      P1(i,k)=l=(yyup(i))*(1-U(i,k));
e39(i,k)$(KIM(k) and ord(i)<>card(i))..  Q1(i+1,k+1)=l=(yyup(i+1))*(1-V(i,k));
e40(i,k)$(KIM(k))..                      P2(i,k)=l=(yyup(i))*(1-U(i,k));
e41(i,k)$(KIM(k) and ord(i)<>card(i))..  Q2(i+1,k+1)=l=(yyup(i+1))*(1-V(i,k));

Equations
obje4;
*obje4.. obj=e=abs(coef*(XX**scaling)-(aa*XX+bb));
obje4.. obj=e=(train*coef*((XX/train)**scaling)-(aa*XX+bb))/(train*coef*((XX/train)**scaling)+1e-6);

model M0
/
e2,e3,e4a,e4b,e5,e6,e7,e8
obje1
/;
*
model M1
/
e3,e5,e6,e7
e17,e18,e19,e20,e21,e22,e23
e25,e26,e27,e28,e29,e30,e31
obje2
/;
*
model M2
/
e3,e5,e6,e7
e17,e20,e21,e22,e23
e25,e26,e27,e28,e29,e30,e31
e32,e33,e34,e35
obje3
/;
*
model M3
/
e3,e5,e6,e7
e17,e20,e21,e22,e23
e25,e26,e31
e38,e39,e40,e41
e32,e33,e34,e35
obje3
/;
*
Model M4
/
obje4
/

*******************
*******************
option mip=cplex;
option nlp=baron;
option minlp=baron;
option miqcp=cplex;
option dnlp=baron;
*option minlp=antigone;
*option rminlp=antigone;
*******************
*option reslim=36000;
option decimals=3;
option iterlim=2e9;
option limrow=0;
option limcol=0;
option solprint=off;
*******************
*******************
;

M3.optfile=1;
M3.holdfixed=1;
M4.optfile=1;
M4.holdfixed=1;

solve M3 minimizing obj using MIP;
Display
OBJ.l,W.l
E.l
A.l,B.l
Z.l,ZF.l,ZL.l
P1.l,P2.l,Q1.l,Q2.l
U.l,V.l;

Parameters
numberofk;
Sets
KA activated k
;
Parameters
kxlo(k),kxup(k),deltak;

numberofk=sum(k$(KI(k)),W.l(k));
Display numberofk;

KA(k)$(ord(k)<=numberofk+1)=yes;
KI(k)=no;
KIM(k)=no;
KI(k)$(ord(k)<>1 and ord(k)<=numberofk+1)=yes;
KIM(k)$(ord(k)<>1 and ord(k)<numberofk+1)=yes;

Display KA,KI,KIM;

kxlo(k)$(KI(k))=sum(i,ZF.l(i,k)*x(i));
kxup(k)$(KI(k))=sum(i,ZL.l(i,k)*x(i));

Display kxlo,kxup;

Parameters
kx(k),kaa(k),kbb(k);
kx(k)$(ord(k)=1)=start;
kx(k)$(ord(k)>1 and ord(k)<numberofk+1)=sum(i,U.l(i,k)*x(i)+V.l(i,k)*x(i+1)) ;
kx(k)$(ord(k)=numberofk+1)=end;
Display kx;

loop(k$(KI(k)),
    aa=A.l(k);
    bb=B.l(k);
    XX.lo=kx(k-1);
    XX.up=kx(k);
    solve M4 maximizing obj using DNLP;
    deltak(k)=obj.l;
    kaa(k)=aa;
    kbb(k)=bb;
    );

Display deltak;

  '''  

def fitting_piecewise(c,s,lo,up,t,delta,delta_2,point,max_segment,max_interation,time,fig,ax):
    x=np.linspace(lo,up,point)
    #x=np.logspace(math.log(lo,10),math.log(up,10),point)
    y=t*c*(x/t)**s
    indicator = delta_2 * 1.1
    for i in range(max_interation):
        if indicator > delta_2:
            t1=run_gams("M3M4.gms",x,y,c,s,lo,up,t,delta,point,max_segment,time)   
            ka,kb,kx,deltak = read_gams_result(t1)        
            #print(ka,kb,kx,deltak)
            indicator = max(deltak)
            for ind,val in enumerate(deltak):
                if val>=delta_2:
                    new_x = np.linspace(kx[ind],kx[ind+1],point)
                    #new_x = np.logspace(math.log(kx[ind],10),math.log(kx[ind+1],10),point)
                    nnew_x = np.delete(new_x,[0,point-1])
                    #print(nnew_x)
                    x = np.insert(x,[0],nnew_x)
                    x.sort()
                    y=t*c*(x/t)**s
                    point = point + point - 2
                    #print(x)
        else:            
            break    

    fitting_x = []
    fitting_y = []
    for n in range(len(kx)):
        fitting_x.append(kx[n])
        if n < len(kx) - 1:
            fitting_y.append(ka[n]*kx[n]+kb[n])
        else:
            fitting_y.append(ka[n-1]*kx[n]+kb[n-1])
    #print(fitting_x,fitting_y)
    if fig == '':
        fig= plt.figure()
    if ax == '':
        ax=fig.add_subplot() #1,1,1
    fig =fitting_plot(x,y,fitting_x,fitting_y,fig,ax,c,s) 
    return x,y,fitting_x,fitting_y,ka,kb,kx,deltak,i,fig

def fitting_plot(x,y,fitting_x,fitting_y,fig,ax,c,s):
    ax.plot(x,y,color='red',linewidth=1.0,linestyle='--')#,label="Real"
    ax.plot(fitting_x,fitting_y,color='black',linewidth=1.0,linestyle='--')#,label="Fitting"
    title = str(c) + '*x^' + str(s) 
    ax.set_title(title,fontsize=12,color='black')
    #plt.xlim(lo,up)
    plt.xlabel('x')
    plt.ylabel('y')
    #plt.legend(loc='best')
    return fig

if __name__ == '__main__':
    c = 17.485
    s = 0.5592
    lo = 1200
    up = 2400 
    t = 2
    delta = 0.01
    delta_2 = 0.015    
    point = 51
    max_segment = 20
    max_interation = 3
    time = 3600
    x,y,fitting_x,fitting_y,ka,kb,kx,deltak,i,fig = fitting_piecewise(c,s,lo,up,t,delta,delta_2,point,max_segment,max_interation,time,'','')
    plt.show()



