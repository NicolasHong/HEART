# -*- coding: utf-8 -*-
"""
Analysis of H2 transport cost
"""
# Standard
import math
import re
import os
import pathlib
import sys
# Third part 
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib.ticker import MultipleLocator, FormatStrFormatter, FuncFormatter 
from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
from matplotlib import rc, font_manager
import seaborn as sns

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import miscellaneous as misc

sns.set_style('whitegrid') 
plt.rcParams['image.interpolation'] = 'nearest' 
plt.rcParams['image.cmap'] = 'gray'
plt.rcParams['savefig.dpi'] = 100 
plt.rcParams['figure.dpi'] = 100 
font1 = {'family' : 'Calibri','weight' : 'bold','size'   : 15,}
font2 = {'family' : 'Calibri','weight' : 'bold','size'   : 12,}
font3 = {'family' : 'Calibri','weight' : 'bold','size'   : 12,}
ticks_font = font_manager.FontProperties(family='Cambria', style='normal',size=12, weight='bold', stretch='normal')

docs_dir = BASE_DIR/"docs"
docs_dir_default = docs_dir/"default"  
docs_dir_default_transport = docs_dir_default/"h2_transport"  
 
def af(lt,rate=0.08):
    af = (rate*(1+rate)**lt)/((1+rate)**lt-1)
    return af

'''
demand: TPD H2 in demand side
i_u: CH20/LNH3 for power/industry, CH700 for refueling stations
i_t/i_d: hydrogen form, transmission/distribution
dt/dd: distance of transmission/distribtuion, as km
lfs/lfd: location factor of supply/demand side
ufs/ufd: average utilization factor of facility of supply/demand side 
sps/spd: storage period of supply/demand side, as days
drs/drd: discount rate of supply/demand side
eps/epd: grid electricity price of supply/demand side, as $/MWh
gefs/gefd: grid emissions factor of supply/demand side, as kg/kWh 
effps/effpd: electricity generation efficiency
h2p: h2 price at the gate of export terminal, as $/kg
hef: hydrogen emissions factor, as kg/kg
cts/ctd: carbon tax, as $/kg 
fpt/fps: fuel price of trucking and shipping, as 
rand: random numbers for capital cost of all process
'''
def mass_flow(i_t_d_u,demand,dt,dd,sps,spd,user_data=None):
    if user_data == None:
        delivery= misc.read_csv(docs_dir_default_transport / 'DefaultDelivery.csv')
        path = misc.read_csv(docs_dir_default_transport / 'DefaultPath.csv')
        end=misc.read_csv(docs_dir_default_transport / 'DefaultH2E_TEDE.csv') 
        terminal=misc.read_csv(docs_dir_default_transport / 'DefaultH2T_TEDT.csv')
        storage=misc.read_csv(docs_dir_default_transport / 'DefaultH2S_TEDS.csv')
        user_data = (path,end,delivery,terminal,storage)

    i_t,i_d,i_u = i_t_d_u
    (path,_,_,_,_) = user_data
    i_ii_iii = i_t + '_' + i_d + '_' + i_u 
    [et1,ets,et2,et3],_,[it1,its,it2,it3],_,_ = get_pathways(path,i_ii_iii)# t = i_t, d = i_d, u = i_u
    x3,xisa,xisb,x4,x5 = h2_d_f(it1,its,it2,it3,i_d,i_u,demand,spd,dd,user_data) 
    x1,xesa,xesb,x2 = h2_s_f(et1,ets,et2,et3,i_t,x3,sps,dt,user_data) 
    return x1,(xesa,xesb,x2,x3,xisa,xisb,x4,x5)
    
# cfdiesel = 0.32 # kg/kWh
# cfhfo = 0.33 # kg/kWh
# cfdiesel = 0.32 # kg/kWh 0.268 without supply chain 
# cfhfo = 0.33 # kg/kWh  cfhfo = 0.28 cfmdo = 0.262
def main_fun(i_t_d_u,demand,dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,hef,cts,ctd,
    cfdiesel=0.32,cfhfo=0.33,fpt=0.115,fps=0.0368,user_data=None,rand = None,localcarbon=False,CAPEX=False):
    if user_data == None:
        delivery= misc.read_csv(docs_dir_default_transport / 'DefaultDelivery.csv')
        path = misc.read_csv(docs_dir_default_transport / 'DefaultPath.csv')
        end=misc.read_csv(docs_dir_default_transport / 'DefaultH2E_TEDE.csv') 
        terminal=misc.read_csv(docs_dir_default_transport / 'DefaultH2T_TEDT.csv')
        storage=misc.read_csv(docs_dir_default_transport / 'DefaultH2S_TEDS.csv')
        user_data = (path,end,delivery,terminal,storage)
    
    if rand ==None:
        rn_et1,rn_ets,rn_et2,rn_et3 = 1,1,1,1
        rn_it1,rn_its,rn_it2,rn_it3 = 1,1,1,1
        rn_t = 1
        rn_d = 1
        rn_u = 1
    else:
        (rn_et1,rn_ets,rn_et2,rn_et3,rn_it1,rn_its,rn_it2,rn_it3,rn_t,rn_d,rn_u) = rand

    (path,end,delivery,terminal,storage)= user_data

    i_t,i_d,i_u = i_t_d_u
    i_ii_iii = i_t + '_' + i_d + '_' + i_u 
    [et1,ets,et2,et3],_,[it1,its,it2,it3],_,_ = get_pathways(path,i_ii_iii)# t = i_t, d = i_d, u = i_u
    x3,xisa,xisb,x4,x5 = h2_d_f(it1,its,it2,it3,i_d,i_u,demand,spd,dd,user_data) 
    x1,xesa,xesb,x2 = h2_s_f(et1,ets,et2,et3,i_t,x3,sps,dt,user_data) 
    # print(x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5)

    et1_p,ets_p,et2_p,et3_p = get_tp_p(terminal,et1),get_s_p(storage,ets,sps),get_tp_p(terminal,et2),get_tp_p(terminal,et3)
    t_fc = get_t_fc(delivery,i_t,dt)
    t_pc = get_t_pc(delivery,i_t,dt)
    it1_p,its_p,it2_p,it3_p = get_tp_p(terminal,it1),get_s_p(storage,its,spd),get_tp_p(terminal,it2),get_tp_p(terminal,it3)
    d_fc,u_p = get_d_fc(delivery,i_d,dd),get_u_p(end,i_u,i_d)

    eff=get_eff(i_u,demand,dt,dd,effps,effpd,
    x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,t_pc,it1_p,its_p,it2_p,it3_p,d_fc,u_p)
    carbon,carbon_s,carbon_t,carbon_d = get_carbon(i_u,demand,dt,dd,gefs,gefd,hef,cfdiesel,cfhfo,
    x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,t_pc,it1_p,its_p,it2_p,it3_p,d_fc,u_p)

    if isinstance(ufs,list):
        ufs1,ufs2=ufs[0],ufs[1]
    else:
        ufs1,ufs2=ufs,ufs

    if isinstance(ufd,list):
        ufd1,ufd2=ufd[0],ufd[1]
    else:
        ufd1,ufd2=ufd,ufd
    et1_c,et1_CAPEX,_,_,_ = get_tp_cdata(terminal,et1,x1,lfs,drs,ufs1,eps,rn=rn_et1)
    ets_c,ets_CAPEX,_,_,_ = get_s_cdata(storage,ets,xesa,lfs,drs,ufs2,eps,sps,rn=rn_ets)
    et2_c,et2_CAPEX,_,_,_ = get_tp_cdata(terminal,et2,xesb,lfs,drs,ufs2,eps,rn=rn_et2)
    et3_c,et3_CAPEX,_,_,_ = get_tp_cdata(terminal,et3,x1,lfs,drs,ufs1,eps,rn=rn_et3)
    t_c = get_t_cdata(delivery,i_t,dt,fps,eps,ufs2,rn=rn_t)
    it1_c,it1_CAPEX,_,_,_ = get_tp_cdata(terminal,it1,x3,lfd,drd,ufd1,epd,rn=rn_it1)
    its_c,its_CAPEX,_,_,_ = get_s_cdata(storage,its,xisa,lfd,drd,ufd2,epd,spd,rn=rn_its)
    it2_c,it2_CAPEX,_,_,_ = get_tp_cdata(terminal,it2,xisb,lfd,drd,ufd2,epd,rn=rn_it2)
    it3_c,it3_CAPEX,_,_,_ = get_tp_cdata(terminal,it3,x3,lfd,drd,ufd1,epd,rn=rn_it3)
    d_c = get_d_cdata(delivery,i_d,dd,fpt,ufd2,rn=rn_d)
    u_c = get_u_cdata(end,i_u,i_d,lfd,epd,rn=rn_u)
    
    Total_CAPEX_1 = et1_CAPEX + ets_CAPEX + et2_CAPEX + et3_CAPEX 
    Total_CAPEX_2 = it1_CAPEX + its_CAPEX + it2_CAPEX + it3_CAPEX
    # print(et1_CAPEX,ets_CAPEX,et2_CAPEX,et3_CAPEX,it1_CAPEX,its_CAPEX,it2_CAPEX,it3_CAPEX)
    cost,b_cost_1,b_cost_2 = get_cost(i_u,demand,dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,hef,cts,ctd,fpt,fps,cfdiesel,cfhfo,
    et1_c,ets_c,et2_c,et3_c,t_c,it1_c,its_c,it2_c,it3_c,d_c,u_c,carbon_s,carbon_t,carbon_d,
    x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,t_pc,it1_p,its_p,it2_p,it3_p,d_fc,u_p)
    
    if CAPEX == True:
        return cost,[Total_CAPEX_1,Total_CAPEX_2],[et1_CAPEX,ets_CAPEX,et2_CAPEX,et3_CAPEX,it1_CAPEX,its_CAPEX,it2_CAPEX,it3_CAPEX]
    if localcarbon ==False:
        return eff,carbon,cost,b_cost_1,b_cost_2
    if localcarbon ==True:
        return eff,carbon_d,cost,b_cost_1,b_cost_2

def get_pathways(path,i_ii_iii):
    et1,ets,et2,et3 = path.loc[i_ii_iii][0:4]
    t = path.loc[i_ii_iii][4]
    it1,its,it2,it3 = path.loc[i_ii_iii][5:9]
    d = path.loc[i_ii_iii][9]
    u = path.loc[i_ii_iii][10]
    return [et1,ets,et2,et3],t,[it1,its,it2,it3],d,u
    
def get_tp_loss(terminal,i_ii):    
    try:
        return terminal.loc[i_ii,'loss']
    except KeyError:
        pass
def get_tp_p(terminal,i_ii):    
    try:
        return terminal.loc[i_ii,'power']
    except KeyError:
        return 0
def get_tp_cdata(terminal,i_ii,tpd,lf,dr,uf,ep,rn=1):
    if i_ii != "None":
        h2t = terminal.loc[i_ii,'ref']
        capext = terminal.loc[i_ii,'capex']
        sf = terminal.loc[i_ii,'sf']
        b = terminal.loc[i_ii,'b']
        fxopext = terminal.loc[i_ii,'fxopex']
        powert = terminal.loc[i_ii,'power']
        # losst = terminal.loc[i_ii,'loss']
        # minc = terminal.loc[i_ii,'minc']
        maxc = terminal.loc[i_ii,'maxc']
        lt = terminal.loc[i_ii,'lt']
        co2 = terminal.loc[i_ii,'cco2']
        design_tpd = tpd/uf
        unit = np.ceil(design_tpd/maxc)
        s_tpd = design_tpd/unit
        CAPEX = (lf*unit*capext*(s_tpd/h2t)**sf+b)*rn
        ACAPEX = af(lt,dr)*CAPEX 
        FXOPEX = CAPEX * fxopext
        VAOPEX = (powert*ep/1000+co2)*tpd*365*1000/10**6
        cost = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000) #*(1-losst)
        return cost,CAPEX,ACAPEX,FXOPEX,VAOPEX
    else:
        return 0,0,0,0,0
        
def get_s_loss(storage,i,sp):
    try:
        return storage.loc[i,'loss']*sp
    except KeyError:
        return 0
def get_s_p(storage,i,sp):
    try:
        return storage.loc[i,'power']*sp
    except KeyError:
        return 0
def get_s_cdata(storage,i,tpd,lf,dr,uf,ep,sp,rn=1):
    if i != "None":
        h2s = storage.loc[i,'ref']
        capexs = storage.loc[i,'capex']
        sf = storage.loc[i,'sf']
        b = storage.loc[i,'b']
        fxopexs = storage.loc[i,'fxopex']
        powers = storage.loc[i,'power']*sp
        # losss = storage.loc[i,'loss']*sp
        # minc = storage.loc[i,'minc']
        maxc = storage.loc[i,'maxc']
        lt = storage.loc[i,'lt']
        design_tpd = tpd*sp/uf
        unit = np.ceil(design_tpd/maxc)
        s_tpd = design_tpd/unit
        CAPEX = (lf*unit*capexs*(s_tpd/h2s)**sf+b)*rn
        ACAPEX = af(lt,dr)*CAPEX 
        FXOPEX = CAPEX * fxopexs
        VAOPEX = powers*tpd*365*1000*ep/1000/10**6
        cost = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000) #*(1-losss)
        return cost,CAPEX,ACAPEX,FXOPEX,VAOPEX
    else:
        return 0,0,0,0,0
        
def get_t_loss(delivery,i_t,dt):
    bog=delivery.loc[i_t,'bog']*dt/1000
    ul=delivery.loc[i_t,'loss']
    return bog,ul
def get_t_fc(delivery,i_t,dt):
    return delivery.loc[i_t,'fuel']
def get_t_pc(delivery,i_t,dt):
    t_pc  = delivery.loc[i_t,'power']
    if i_t =='CH70P': 
        a = ((dt//160-1) * delivery.loc[i_t,'power'])
        b = (dt//160 * delivery.loc[i_t,'power'])
        t_pc = np.where(dt%160 > 0, b, a)
    return t_pc 

def get_t_cdata(delivery,i_t,dt,fps,eps,ufs,rn=1):
    if i_t != 'CH70P':
        sfc = (delivery.loc[i_t,'sfc'])*rn   
        t_fc = delivery.loc[i_t,'fuel']
        speed,unloadt,loadt = delivery.loc[i_t,'speed'],delivery.loc[i_t,'unloadt'],delivery.loc[i_t,'loadt']
        t_c = (t_fc*dt/1000*2*fps+sfc/1000*(2*dt/speed+unloadt+loadt)) 
    elif i_t =='CH70P':
        # t_c = (0.5564 *(dt/1000)**1.2005 /ufs)*rn
        t_pc = get_t_pc(delivery,i_t,dt)
        t_c = (0.396 *(dt/1000)**1.0768 /ufs)*rn + t_pc*eps/1000
    return t_c

def get_d_loss(delivery,i_d,dd):
    bog=delivery.loc[i_d,'bog']*dd/1000
    ul=delivery.loc[i_d,'loss']
    return bog,ul
def get_d_fc(delivery,i_d,dd):
    return delivery.loc[i_d,'fuel']
def get_d_cdata(delivery,i_d,dd,fpt,ufd,rn=1):
    if i_d != 'CH40P' and i_d !='LNH3P':
        sfc = (delivery.loc[i_d,'sfc'])*rn   
        d_fc = delivery.loc[i_d,'fuel']
        speed,unloadt,loadt = delivery.loc[i_d,'speed'],delivery.loc[i_d,'unloadt'],delivery.loc[i_d,'loadt']
        d_c = (d_fc*dd/1000*2*fpt+sfc/1000*(2*dd/speed+unloadt+loadt)) 

    elif i_d == 'CH40P':
        d_c = (0.0002 * ((dd)**1.1609) / ufd)*rn 
    elif i_d == 'LNH3P':
        sfc = (delivery.loc[i_d,'sfc'])*rn   
        d_c = (sfc/1000*dd) 
    return d_c

def get_u_loss(end,i_u,i_d):
    i_ii = i_d + '_' + i_u
    if i_u =='CH700':
        return end.loc[i_ii,'loss']
    else:
        return 0

def get_u_p(end,i_u,i_d):
    i_ii = i_d + '_' + i_u
    if i_u =='CH700':
        return end.loc[i_ii,'power']
    else:
        return 0
def get_u_cdata(end,i_u,i_d,lf,ep,rn=1):
    i_ii = i_d + '_' + i_u
    if i_u =='CH700':
        powerrs = end.loc[i_ii,'power']
        # loss = end.loc[i_ii,'loss']
        sfc = (end.loc[i_ii,'sfc'])*rn        
        u_c = (powerrs*ep/1000+lf*sfc) #/(1-loss)     
        return u_c
    else: 
        return 0

def h2_d_f(it1,its,it2,it3,i_d,i_u,demand,spd,dd,user_data):
    (_,end,delivery,terminal,storage)= user_data
    u_loss = get_u_loss(end,i_u,i_d)
    x5 =  demand/(1-u_loss)
    d_bog,d_ul = get_d_loss(delivery,i_d,dd)
    x4 = x5/(1-d_bog-d_ul)
    if get_tp_loss(terminal,it3) == None:
        it2_loss= get_tp_loss(terminal,it2)
        xisb = x4/(1-it2_loss)
        s_loss = get_s_loss(storage,its,spd)*spd
        xisa = xisb/(1-s_loss)
        it1_loss = get_tp_loss(terminal,it1)
        x3 = xisa/(1-it1_loss)
    else:
        it3_loss = get_tp_loss(terminal,it3)
        x3 = x4/(1-it3_loss)
        xisa=x3
        xisb=x3
    return x3,xisa,xisb,x4,x5

def h2_s_f(et1,ets,et2,et3,i_t,x3,sps,dt,user_data):
    (_,_,delivery,terminal,storage)= user_data
    t_bog,t_ul = get_t_loss(delivery,i_t,dt)
    x2 = x3/(1-t_bog-t_ul)
    if get_tp_loss(terminal,et3) == None:
        et2_loss= get_tp_loss(terminal,et2)
        xesb = x2/(1-et2_loss)
        s_loss = get_s_loss(storage,ets,sps)*sps
        xesa = xesb/(1-s_loss)
        et1_loss = get_tp_loss(terminal,et1)
        x1 = xesa/(1-et1_loss)
    else:
        et3_loss = get_tp_loss(terminal,et3)
        x1 = x2/(1-et3_loss)
        xesa=x1
        xesb=x1

    return x1,xesa,xesb,x2

def get_eff(i_u,demand,dt,dd,effps,effpd,
x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,t_pc,it1_p,its_p,it2_p,it3_p,d_fc,u_p):   
    LHV=33.3
    eff = demand*LHV/(x1*LHV+(x1*et1_p+xesa*ets_p+xesb*et2_p  +x1*et3_p)/effps+x2*t_fc*dt/1000*2 + x2*t_pc/effps    +(x3*it1_p+xisa*its_p+xisb*it2_p + x3*it3_p +x5*u_p)/effpd+x4*d_fc*dd/1000*2)
    if i_u == 'LNH3':
        eff = eff *29.66/33.3
    return eff*100

def get_carbon(i_u,demand,dt,dd,gefs,gefd,hef,cfdiesel,cfhfo,
x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,t_pc,it1_p,its_p,it2_p,it3_p,d_fc,u_p):   

    carbon = (x1*hef+(x1*et1_p+xesa*ets_p+xesb*et2_p  +x1*et3_p)*gefs+x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs +(x3*it1_p+xisa*its_p+xisb*it2_p  +x3*it3_p  +x5*u_p)*gefd+x4*d_fc*dd/1000*2*cfdiesel)/demand
    carbon_s = (x1*hef+(x1*et1_p+xesa*ets_p+xesb*et2_p  +x1*et3_p)*gefs)/demand
    carbon_t = (x2*t_fc*dt/1000*2*cfhfo +x2*t_pc*gefs )/demand
    carbon_d = ((x3*it1_p+xisa*its_p+xisb*it2_p  +x3*it3_p  +x5*u_p)*gefd+x4*d_fc*dd/1000*2*cfdiesel)/demand
    if i_u == 'LNH3':
        carbon = carbon/29.66*33.3 
        carbon_s = carbon_s/29.66*33.3 
        carbon_t = carbon_t/29.66*33.3 
        carbon_d = carbon_d/29.66*33.3 
  
    return carbon,carbon_s,carbon_t,carbon_d

def get_cost(i_u,demand,dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,hef,cts,ctd,fpt,fps,cfdiesel,cfhfo,
et1_c,ets_c,et2_c,et3_c,t_c,it1_c,its_c,it2_c,it3_c,d_c,u_c,carbon_s,carbon_t,carbon_d,
x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,t_pc,it1_p,its_p,it2_p,it3_p,d_fc,u_p):   

    cost = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts + x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+(x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs)*(cts+ctd)/2\
        +x3*it1_c+x3*it1_p*gefd*ctd   +xisa*its_c+xisa*its_p*gefd*ctd   +xisb*it2_c+xisb*it2_p*gefd*ctd    +x3*it3_c+x3*it3_p*gefd*ctd\
        +x4*d_c+x4*d_fc*dd/1000*2*cfdiesel*ctd   +x5*u_c+x5*u_p*gefd*ctd)/demand 
    
    # b_cost_1 = [h2p,et1_c,ets_c,et2_c,t_c,it1_c,its_c,it2_c,d_c,u_c]  
    # b_cost_2 = [x1*h2p/demand,x1*et1_c/demand,xesa*ets_c/demand,xesb*et2_c/demand,x2*t_c/demand,x3*it1_c/demand,xisa*its_c/demand,xisb*it2_c/demand,x4*d_c/demand,x5*u_c/demand]  
    
    cost_x1 = (x1*h2p+x1*hef*cts)/x1 
    cost_xesa = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts)/xesa
    cost_xesb = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts)/xesb
    cost_x2 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts)/x2  
    # print(':::',(x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts)/x1-cost_x1)
    # print(':::',(x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts)/x1-cost_x1)
    # print(x1,x2)
    cost_x3 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts  +x2*t_c+(x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs)*(cts+ctd)/2)/x3 
    cost_xisa = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+(x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs)*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd )/xisa 
    cost_xisb = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+(x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs)*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd  +xisa*its_c+xisa*its_p*gefd*ctd)/xisb 
    cost_x4 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+(x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs)*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd  +xisa*its_c+xisa*its_p*gefd*ctd +xisb*it2_c+xisb*it2_p*gefd*ctd  +x3*it3_c+x3*it3_p*gefd*ctd)/x4 
    cost_x5 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+(x2*t_fc*dt/1000*2*cfhfo+x2*t_pc*gefs)*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd  +xisa*its_c+xisa*its_p*gefd*ctd +xisb*it2_c+xisb*it2_p*gefd*ctd  +x3*it3_c+x3*it3_p*gefd*ctd+x4*d_c+x4*d_fc*dd/1000*2*cfdiesel*ctd)/x5
    cost_x6 = cost

    b_cost_1 = [cost_x1,cost_x2-cost_x1,cost_x3-cost_x2,cost_x4-cost_x3,cost_x5-cost_x4,cost_x6-cost_x5]
    b_cost_2 = [cost_x1,cost_xesa-cost_x1,cost_xesb-cost_xesa,cost_x2-cost_xesb,cost_x3-cost_x2,cost_xisa-cost_x3,cost_xisb-cost_xisa,cost_x4-cost_xisb,cost_x5-cost_x4,cost_x6-cost_x5]
    if i_u == 'LNH3':
        cost = cost/29.66*33.3
        b_cost_1 = [kk/29.66*33.3 for kk in b_cost_1]
        b_cost_2 = [kk/29.66*33.3 for kk in b_cost_2]

    return cost,b_cost_1,b_cost_2   


"""
New version to calculate cost, carbon, etc. 
"""    
'''
demand: TPD H2 in demand side
i_u: CH20/LNH3 for power/industry, CH700 for refueling stations
i_t/i_d: hydrogen form, transmission/distribution
dt/dd: distance of transmission/distribtuion, as km
lfs/lfd: location factor of supply/demand side
ufs/ufd: average utilization factor of facility of supply/demand side 
sps/spd: storage period of supply/demand side, as days
drs/drd: discount rate of supply/demand side
eps/epd: grid electricity price of supply/demand side, as $/MWh
gefs/gefd: grid emissions factor of supply/demand side, as kg/kWh 
effps/effpd: electricity generation efficiency
h2p: h2 price at the gate of export terminal, as $/kg
hef: hydrogen emissions factor, as kg/kg
cts/ctd: carbon tax, as $/t
fpt/fps: fuel price of trucking/shipping, as $/kWh
eftf/efsf: emission factor of trucking/shipping fuel, as kg CO2 
rand: random numbers for capital cost of all process
''' 
def hsc_m(i_t_d_u):
    # length = len(i_t_d_u)
    # t_d_e_list = []
    # for i in range(length):
    #     if i < len(i_t_d_u) - 1 :
    #         i_ii = [i_t_d_u[i],i_t_d_u[i+1]]
    #         t_d_e_list.append(i_ii)
    #     if i>0 and i < len(i_t_d_u) - 1:
    #         t_d_e_list.append(i_t_d_u[i])     
    return 

def hsc_metrics(i_t_d_u,demand,dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,hef,cts,ctd,
    cfdiesel=0.32,cfhfo=0.33,fpt=0.115,fps=0.0368,user_data=None,rand = None,localcarbon=False):

    if user_data == None:
        delivery= misc.read_csv(docs_dir_default_transport / 'DefaultDelivery.csv')
        terminal_path = misc.read_csv(docs_dir_default_transport / 'DefaultTerminalPath.csv')
        end=misc.read_csv(docs_dir_default_transport / 'DefaultH2E_TEDE.csv') 
        terminal=misc.read_csv(docs_dir_default_transport / 'DefaultH2T_TEDT.csv')
        storage=misc.read_csv(docs_dir_default_transport / 'DefaultH2S_TEDS.csv')
    else:
        (terminal_path,end,delivery,terminal,storage) = user_data 
    
    if rand ==None:
        rn_et1,rn_ets,rn_et2,rn_et3 = 1,1,1,1
        rn_it1,rn_its,rn_it2,rn_it3 = 1,1,1,1
        rn_t = 1
        rn_d = 1
        rn_e = 1
    else:
        (rn_et1,rn_ets,rn_et2,rn_et3,rn_it1,rn_its,rn_it2,rn_it3,rn_t,rn_d,rn_e) = rand
    i_t,i_d,i_u = i_t_d_u
    
    [e_in,e_out],[penalty_e,_] = end_metrics(ted_end=end,g='',i_in=i_d,i_out=i_u,x_in='',x_out=demand,effp=effpd)
    [dist_in,dist_out],[penalty_dist,_]= delivery_metrics(ted_delivery=delivery,g='',i=i_d,x_in='',x_out=e_in,distance=dd,effp=effpd)
    [it_in,_,_,_,it_out],[penalty_it,_] = terminal_metrics(ted_terminal=terminal,ted_t_storage=storage,terminal_path=terminal_path,
        g='',i_in=i_t,i_out=i_d,x_in='',x_out=dist_in,sp=spd,effp=effpd)
    [tran_in,tran_out],[penalty_tran,_]= delivery_metrics(ted_delivery=delivery,g='',i=i_t,x_in='',x_out=it_in,distance=dt,effp=effps)
    [et_in,_,_,_,et_out],[penalty_et,_]= terminal_metrics(ted_terminal=terminal,ted_t_storage=storage,terminal_path=terminal_path,
        g='',i_in='CH20P',i_out=i_t,x_in='',x_out=tran_in,sp=sps,effp=effps)
    
    x_list = [et_in,tran_in,it_in,dist_in,e_in,e_out]
    
    penalty = (penalty_e*e_out + penalty_dist*dist_out + penalty_it*it_out + penalty_tran*tran_out + penalty_et*et_out)/e_out*100
    eff = e_out/(e_out + penalty_e*e_out + penalty_dist*dist_out + penalty_it*it_out + penalty_tran*tran_out + penalty_et*et_out)*100
    if i_u == 'LNH3':
        penalty = ((33.3-29.66)/33.3*e_out + penalty_e*e_out + penalty_dist*dist_out + penalty_it*it_out + penalty_tran*tran_out + penalty_et*et_out)/(e_out*29.66/33.3)*100
        eff = eff * 29.66/33.3

    cost_p = h2p 
    ef_p = hef
    _,_,[ef_et],[cost_et,_] = terminal_metrics(ted_terminal=terminal,ted_t_storage=storage,terminal_path=terminal_path,
        g='',i_in='CH20P',i_out=i_t,x_in=et_in,x_out='',sp=sps,effp=effps,
        ef_in=ef_p,c_in=cost_p,lf=lfs,uf=ufs,dr=drs,ep=eps,gef=gefs,ct=cts,rand=[rn_et1,rn_ets,rn_et2,rn_et3])
    _,_,[ef_tran],[cost_tran,_] = delivery_metrics(ted_delivery=delivery,g='',i=i_t,x_in=tran_in,x_out='',distance=dt,effp=effps,
        ef_in=ef_et,c_in=cost_et,uf=ufs,dr=drs,ep=eps,gef=gefs,ct=cts,fp=fps,ef=cfhfo,rand=rn_t)
    _,_,[ef_it],[cost_it,_] = terminal_metrics(ted_terminal=terminal,ted_t_storage=storage,terminal_path=terminal_path,
        g='',i_in=i_t,i_out=i_d,x_in=it_in,x_out='',sp=spd,effp=effpd,
        ef_in=ef_tran,c_in=cost_tran,lf=lfd,uf=ufd,dr=drd,ep=epd,gef=gefd,ct=ctd,rand=[rn_it1,rn_its,rn_it2,rn_it3])
    _,_,[ef_dist],[cost_dist,_] = delivery_metrics(ted_delivery=delivery,g='',i=i_d,x_in=dist_in,x_out='',distance=dd,effp=effpd,
        ef_in=ef_it,c_in=cost_it,uf=ufd,dr=drd,ep=epd,gef=gefd,ct=ctd,fp=fpt,ef=cfdiesel,rand=rn_d)
    _,_,[ef_end],[cost_end,_] = end_metrics(ted_end=end,g='',i_in=i_d,i_out=i_u,x_in=e_in,x_out='',effp=effpd,
        ef_in=ef_dist,c_in=cost_dist,lf=lfd,uf=ufd,dr=drd,ep=epd,gef=gefd,ct=ctd,rand=rn_e)
    
    # b_cost_2 = [cost_p,cost_et,cost_tran,cost_it,cost_dist,cost_end]
    b_cost_1 = [cost_p,cost_et-cost_p,cost_tran-cost_et,cost_it-cost_tran,cost_dist-cost_it,cost_end-cost_dist]
    # b_carbon_2 = [ef_p,ef_et,ef_tran,ef_it,ef_dist,ef_end]
    b_carbon_1 = [ef_p,ef_et-ef_p,ef_tran-ef_et,ef_it-ef_tran,ef_dist-ef_it,ef_end-ef_dist]

    cost = cost_end
    carbon = ef_end
    if i_u == 'LNH3':
        cost = cost/29.66*33.3
        b_cost_1 = [i/29.66*33.3 for i in b_cost_1] 
        # b_cost_2 = [i/29.66*33.3 for i in b_cost_2] 
        carbon = carbon/29.66*33.3
        b_carbon_1 = [i/29.66*33.3 for i in b_carbon_1] 
        # b_carbon_2 = [i/29.66*33.3 for i in b_carbon_2] 

    if localcarbon ==False:
        return eff,carbon,cost,b_cost_1,x_list
    if localcarbon ==True:
        return eff,carbon,cost,b_cost_1,x_list

def delivery_metrics(ted_delivery,g,i,x_in,x_out,distance,effp=0.45,**kwargs):
    """
    If x_in is given, then start with x_in
    """
    
    LHV = 33.3

    def get_d_loss(ted_delivery,i,distance):
        bog=ted_delivery.loc[i,'bog']*distance/1000
        loss=ted_delivery.loc[i,'loss']
        return bog,loss
    bog,loss = get_d_loss(ted_delivery,i,distance)
    if x_in != '':
        x_out = x_in * (1-bog-loss)
    else:
        x_in = x_out / (1-bog-loss)
  
    d_power = get_d_power(ted_delivery,i,distance)
    fuel = ted_delivery.loc[i,'fuel']*distance/1000*2 
    # energy penalty   
    penalty = ((x_in*d_power)/effp + x_in*fuel + (x_in-x_out)*LHV)/(x_out*LHV)
    penalty_2 = ((x_in*d_power)/effp + x_in*fuel)/(x_out*LHV)    # power and fuel energy penalty 
      
    if kwargs == {}:
        return [x_in,x_out],[penalty,penalty_2]
    else:    
        ef_in = kwargs['ef_in']
        c_in = kwargs['c_in']
        uf,dr,ep,gef = kwargs['uf'],kwargs['dr'],kwargs['ep'],kwargs['gef']
        ct,fp,ef= kwargs['ct'],kwargs['fp'],kwargs['ef']
        try:
            rand =kwargs['rand']
        except KeyError:
            rand = 1
        # carbon footprint kg CO2/kg H2 output
        # cost as $/kg H2 output
        carbon =(x_in * ef_in + (x_in*d_power)*gef + x_in*fuel*ef)/x_out
        cost_d = get_d_cost(ted_delivery,i,distance,fp,ep,uf,rn=rand) + ct/1000*(d_power*gef + fuel*ef)
        cost = (c_in*x_in + cost_d*x_in)/x_out #Base on output
        cost_2 = (c_in*x_in + cost_d*x_in)/x_in # Base on input
        return [x_in,x_out],[penalty,penalty_2],[carbon],[cost,cost_2]

def get_d_cost(ted_delivery,i,distance,fp,ep,uf,rn=1):
    if uf == '':
        uf =0.9 #ted_delivery.loc[i,'maxcf']
    if i != 'CH70P' and i != 'CH40P' and i !='LNH3P' and i!='MCHP':
        sfc = (ted_delivery.loc[i,'sfc'])*rn   
        fuel = ted_delivery.loc[i,'fuel']
        speed,unloadt,loadt = ted_delivery.loc[i,'speed'],ted_delivery.loc[i,'unloadt'],ted_delivery.loc[i,'loadt']
        cost = (fuel*distance/1000*2*fp+sfc/1000*(2*distance/speed+unloadt+loadt)) 
    elif i =='CH70P':
        # cost = (0.5564 *(distance/1000)**1.2005 /ufs)*rn
        t_pc = get_d_power(ted_delivery,i,distance)
        cost = (0.396 *(distance/1000)**1.0768/uf)*rn + t_pc*ep/1000
    elif i == 'CH40P':
        cost = (0.0002 * ((distance)**1.1609) /uf)*rn 
    elif i == 'LNH3P':
        sfc = (ted_delivery.loc[i,'sfc'])*rn   
        cost = (sfc/1000*distance) 
    elif i == 'MCHP':
        sfc = (ted_delivery.loc[i,'sfc'])*rn   
        cost = (sfc/1000*distance) 
    else:
        cost = 0
    return cost

def get_d_power(ted_delivery,i,distance):
    power  = ted_delivery.loc[i,'power']
    if i =='CH70P': 
        a = ((distance//160-1) * ted_delivery.loc[i,'power'])
        b = (distance//160 * ted_delivery.loc[i,'power'])
        power = np.where(distance%160 > 0, b, a)
    return power   

def end_metrics(ted_end,g,i_in,i_out,x_in,x_out,effp=0.45,**kwargs):
    """
    If x_in is given, then start with x_in
    """
    LHV = 33.3
    i_ii = i_in + '_' + i_out 
    if g != '':
        i_ii = g + '_' + i_ii
    e_loss = ted_end.loc[i_ii,'loss']
    if x_in != '':
        x_out = x_in * (1-e_loss)
    else:
        x_in = x_out / (1-e_loss)
    
    e_power = ted_end.loc[i_ii,'power']

    # energy penalty 
    penalty = ((x_in*e_power)/effp + (x_in-x_out)*LHV)/(x_out*LHV)
    penalty_2 = ((x_in*e_power)/effp)/(x_out*LHV)    # power energy penalty 
      
    # carbon footprint kg CO2/kg H2 output
    if kwargs =={}:
        return [x_in,x_out],[penalty,penalty_2]
    else:
        ef_in = kwargs['ef_in']
        c_in = kwargs['c_in']
        lf,uf,dr,ep,gef,ct = kwargs['lf'],kwargs['uf'],kwargs['dr'],kwargs['ep'],kwargs['gef'],kwargs['ct']
        try:
            rand =kwargs['rand']
        except KeyError:
            rand = 1

        carbon = (x_in * ef_in + (x_in*e_power)*gef)/x_out 
        # cost as $/kg H2 output
        cost_e = get_e_cost(ted_end,i_ii,x_in,lf,dr,uf,ep,rn=rand)[0] + ct/1000*e_power*gef
        cost = (c_in*x_in + cost_e*x_in)/x_out #Base on output
        cost_2 = (c_in*x_in + cost_e*x_in)/x_in # Base on input

        return [x_in,x_out],[penalty,penalty_2],[carbon],[cost,cost_2]
    

def terminal_metrics(ted_terminal,ted_t_storage,terminal_path,g,i_in,i_out,x_in,x_out,sp='',effp=0.45,**kwargs):
    """
    If x_in is given, then start with t1, else start from t3.
    x_1 is the output flowrate of terminal process 1
    x_s is the output flowrate of storage
    x_2 is the output flowrate of terminal process 2

    """
    LHV = 33.3
    i_ii = i_in + '_' + i_out 
    t1,t2,t3,ts = terminal_path.loc[i_ii,'t1'],terminal_path.loc[i_ii,'t2'],terminal_path.loc[i_ii,'t3'],terminal_path.loc[i_ii,'s']
    if g != '':
        t1,t2,t3,ts = g + '_' + str(t1), g + '_' + str(t2), g + '_' + str(t3), g + '_' + str(ts), 
    t1_loss,ts_loss,t2_loss,t3_loss = 0,0,0,0
    t1_power,ts_power,t2_power,t3_power = 0,0,0,0
    def get_loss(df,_t): # df is the dataframe, _t is the process or storage
        try:
            return df.loc[_t,'loss']
        except KeyError:
            return 0
    t1_loss = get_loss(ted_terminal,t1)
    t2_loss = get_loss(ted_terminal,t2)
    t3_loss = get_loss(ted_terminal,t3)   
    if sp == '':
        try:
            sp = ted_t_storage.loc[ts,'stt']
        except KeyError:
            sp = 0
    ts_loss = get_loss(ted_t_storage,ts)*sp
    
    # Mass balance to get input and output of each process and storage. 
    if x_in != '':
        x_1 = x_in * (1-t1_loss)
        x_s = x_1 *(1-ts_loss)
        x_2 = x_s * (1-t2_loss)
        x_out = x_2 * (1-t3_loss)
    else:
        x_2 =x_out / (1-t3_loss)
        x_s = x_2 / (1-t2_loss)
        x_1 = x_s /(1-ts_loss)
        x_in = x_1 / (1-t1_loss)
    
    def get_power(df,_t):
        try:
            return df.loc[_t,'power']
        except KeyError:
            return 0
    
    t1_power = get_power(ted_terminal,t1)
    t2_power = get_power(ted_terminal,t2)
    t3_power = get_power(ted_terminal,t3) 
    ts_power = get_power(ted_t_storage,ts)*sp
    #energy penalty
    penalty = ((x_in*t1_power + x_1*ts_power + x_s*t2_power + x_2*t3_power)/effp + (x_in-x_out)*LHV)/(x_out*LHV)
    penalty_2 = ((x_in*t1_power + x_1*ts_power + x_s*t2_power + x_2*t3_power)/effp)/(x_out*LHV)    # power energy penalty 


    if kwargs =={}:
        return [x_in,x_1,x_s,x_2,x_out],[penalty,penalty_2]
    else:
        ef_in = kwargs['ef_in']
        c_in = kwargs['c_in']
        lf,uf,dr,ep,gef,ct = kwargs['lf'],kwargs['uf'],kwargs['dr'],kwargs['ep'],kwargs['gef'],kwargs['ct']
        try:
            rand =kwargs['rand']
        except KeyError:
            rand = [1,1,1,1]
        # carbon footprint kg CO2/kg H2 output
        carbon = (x_in*ef_in + (x_in*t1_power + x_1*ts_power + x_s*t2_power + x_2*t3_power)*gef)/x_out 
        cost_t1 = get_t_cost(ted_terminal,t1,x_in,lf,dr,uf,ep,rn=rand[0])[0] + ct/1000*t1_power*gef
        cost_ts = get_s_cost(ted_t_storage,ts,x_1,lf,dr,uf,ep,sp,rn=rand[1])[0] + ct/1000*ts_power*gef   
        cost_t2 = get_t_cost(ted_terminal,t2,x_s,lf,dr,uf,ep,rn=rand[2])[0] + ct/1000*t2_power*gef
        cost_t3 = get_t_cost(ted_terminal,t3,x_2,lf,dr,uf,ep,rn=rand[3])[0] + ct/1000*t3_power*gef
        # cost as $/kg H2 output
        # print(cost_t1,cost_t2,cost_t3,cost_ts)
        cost = (c_in*x_in + cost_t1*x_in + cost_ts*x_1 + cost_t2*x_s + cost_t3*x_2)/x_out #Base on output
        cost_2 = (c_in*x_in + cost_t1*x_in + cost_ts*x_1 + cost_t2*x_s + cost_t3*x_2)/x_in # Base on input

        return [x_in,x_1,x_s,x_2,x_out],[penalty,penalty_2],[carbon],[cost,cost_2]
    
def get_t_cost(df,t,tpd,lf,dr,uf,ep,rn=1):
    # return unit cost as $/kg H2 input
    if "None" not in t: # when t = nan, np.nan != np.nan   nan is a inf
        ref = df.loc[t,'ref']
        capex = df.loc[t,'capex']
        sf = df.loc[t,'sf']
        b = df.loc[t,'b']
        fxopex = df.loc[t,'fxopex']
        power = df.loc[t,'power']
        loss = df.loc[t,'loss']
        # minc = df.loc[t,'minc']
        maxc = df.loc[t,'maxc']
        lt = df.loc[t,'lt']
        if uf == '':
            uf = df.loc[t,'maxcf']
        co2 = df.loc[t,'cco2']
        design_tpd = tpd/uf
        unit = np.ceil(design_tpd/maxc)
        single_tpd = design_tpd/unit
        CAPEX = (lf*unit*capex*(single_tpd/ref)**sf+b)*rn
        ACAPEX = af(lt,dr)*CAPEX 
        FXOPEX = CAPEX * fxopex
        VAOPEX = (power*ep/1000+co2)*tpd*365*1000/10**6
        cost = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000) 
        cost_output = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000*(1-loss)) 
        return cost,cost_output,CAPEX,ACAPEX,FXOPEX,VAOPEX
    else:
        return 0,0,0,0,0,0

def get_s_cost(df,s,tpd,lf,dr,uf,ep,sp,rn=1):
    # return unit cost as $/kg H2 input
    if 'None' not in s: # s != "None"and s == swhen t = nan, np.nan != np.nan   nan is a inf
        ref = df.loc[s,'ref']
        capex = df.loc[s,'capex']
        sf = df.loc[s,'sf']
        b = df.loc[s,'b']
        fxopex = df.loc[s,'fxopex']
        rent = df.loc[s,'rent']
        if sp == '':
            sp = df.loc[s,'stt']
        power = df.loc[s,'power']*sp
        loss = df.loc[s,'loss']*sp
        # minc = df.loc[s,'minc']
        maxc = df.loc[s,'maxc']
        lt = df.loc[s,'lt']
        if uf == '':
            uf = df.loc[s,'maxcf']
        design_tpd = tpd*sp/uf
        unit = np.ceil(design_tpd/maxc)
        single_tpd = design_tpd/unit
        CAPEX = (lf*unit*capex*(single_tpd/ref)**sf+b)*rn
        ACAPEX = af(lt,dr)*CAPEX 
        FXOPEX = CAPEX * fxopex
        VAOPEX = power*tpd*365*1000*ep/1000/10**6 + design_tpd * rent 
        if rent > 0:
            CAPEX,ACAPEX,FXOPEX = 0,0,0
        cost = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000) 
        cost_output = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000*(1-loss)) 
        return cost,cost_output,CAPEX,ACAPEX,FXOPEX,VAOPEX


    else:
        return 0,0,0,0,0,0

def get_e_cost(df,i_ii,tpd,lf,dr,uf,ep,rn=1): 
    if "None" not in i_ii:
        ref = df.loc[i_ii,'ref']
        capex = df.loc[i_ii,'capex']
        sf = df.loc[i_ii,'sf']
        b = df.loc[i_ii,'b']
        fxopex = df.loc[i_ii,'fxopex']
        power = df.loc[i_ii,'power']
        loss = df.loc[i_ii,'loss']
        # minc = df.loc[i_ii,'minc']
        maxc = df.loc[i_ii,'maxc']
        lt = df.loc[i_ii,'lt']
        if uf == '':
            uf = df.loc[i_ii,'maxcf']
        co2 = df.loc[i_ii,'cco2']
        sfc = (df.loc[i_ii,'sfc']) 
        
        if capex != 0 and sfc ==0: # if capex is given and sfc is not given
            design_tpd = tpd/uf
            unit = np.ceil(design_tpd/maxc)
            single_tpd = design_tpd/unit
            CAPEX = (lf*unit*capex*(single_tpd/ref)**sf+b)*rn
            ACAPEX = af(lt,dr)*CAPEX 
            FXOPEX = CAPEX * fxopex
            VAOPEX = (power*ep/1000+co2)*tpd*365*1000/10**6
            cost = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000) 
            cost_output = (ACAPEX + FXOPEX + VAOPEX)*10**6/(tpd*365*1000*(1-loss))             
        else:
            cost = (power*ep/1000+lf*sfc*rn) 
            cost_output = (power*ep/1000+lf*sfc*rn)/(1-loss)    
            CAPEX, ACAPEX, FXOPEX, VAOPEX=0,0,0,0

        return cost,cost_output,CAPEX,ACAPEX,FXOPEX,VAOPEX
    else:
        return 0,0,0,0,0,0

# literature
# user_data=(path,end,delivery,terminal,storage)
# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='LH2S',i_d='CH40P',demand=380,dt=23407,dd=0,lfs=1.3,lfd=1.23,ufs=0.90,ufd=0.90,sps=35,spd=66,drs=0.075,drd=0.075,eps=46,epd=160,gefs=0.016,gefd=0.367,effps=0.45,effpd=0.45,h2p=2,hef=0.5,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0527,user_data=user_data)#12*1.1*1.11/(1000000/3600)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='LNH3S',i_d='CH40P',demand=360,dt=23407,dd=0,lfs=1.3,lfd=1.23,ufs=0.90,ufd=0.90,sps=36,spd=53,drs=0.075,drd=0.075,eps=46,epd=160,gefs=0.016,gefd=0.3672,effps=0.45,effpd=0.45,h2p=2,hef=0.5,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0527,user_data=user_data)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)



