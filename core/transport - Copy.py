# -*- coding: utf-8 -*-
"""
Analysis of H2 transport cost
"""

import numpy as np
import pandas as pd
import math
import win32api,win32con
import re

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib.ticker import MultipleLocator, FormatStrFormatter, FuncFormatter 
from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
from matplotlib import rc, font_manager
import seaborn as sns

import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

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

docs_dir = os.path.join(BASE_DIR,"doc")
docs_dir_default = os.path.join(docs_dir,"default")  
docs_dir_default_transport = os.path.join(docs_dir_default,"h2_transport")   
 
def af(lt,rate=0.08):
    af = (rate*(1+rate)**lt)/((1+rate)**lt-1)
    return af
def read_default_path():
    default_path=pd.read_csv(docs_dir_default_transport + 'DefaultPath.csv') 
    default_path = default_path.set_index('i_ii_iii',drop=True)
    return default_path
def read_default_end():
    default_end=pd.read_csv(docs_dir_default_transport + 'DefaultEnd.csv')    
    default_end = default_end.set_index('i_ii',drop=True)
    return default_end
def read_default_dist():
    default_dist=pd.read_csv(docs_dir_default_transport + 'DefaultDistribution.csv')    
    default_dist = default_dist.set_index('i',drop=True)
    return default_dist
def read_default_trans():
    default_trans=pd.read_csv(docs_dir_default_transport + 'DefaultTransmission.csv')    
    default_trans = default_trans.set_index('i',drop=True)
    return default_trans
def read_default_terminal():
    default_terminal=pd.read_csv(docs_dir_default_transport + 'DefaultTerminal.csv')    
    default_terminal = default_terminal.set_index('i_ii',drop=True)
    return default_terminal
def read_default_storage():
    default_storage=pd.read_csv(docs_dir_default_transport + 'DefaultStorage.csv')    
    default_storage = default_storage.set_index('i',drop=True)
    return default_storage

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
        path=read_default_path()
        end=read_default_end() 
        dist=read_default_dist()
        trans=read_default_trans()
        terminal=read_default_terminal()
        storage=read_default_storage()
        user_data=(path,end,dist,trans,terminal,storage)

    i_t,i_d,i_u = i_t_d_u
    (path,_,_,_,_,_) = user_data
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
    cfdiesel=0.32,cfhfo=0.33,fpt=0.115,fps=0.0368,user_data=None,rand = None,localcarbon=False):
    if user_data == None:
        trans = misc.read_csv(docs_dir_default_transport + 'DefaultTransmission.csv')
        dist = misc.read_csv(docs_dir_default_transport + 'DefaultDistribution.csv')
        path = misc.read_csv(docs_dir_default_transport + 'DefaultPath.csv')
        end=misc.read_csv(docs_dir_default_transport + 'DefaultEnd.csv') 
        terminal=misc.read_csv(docs_dir_default_transport + 'DefaultTerminal.csv')
        storage=misc.read_csv(docs_dir_default_transport + 'DefaultStorage.csv')
        user_data = (path,end,dist,trans,terminal,storage)
    
    if rand ==None:
        rn_et1,rn_ets,rn_et2,rn_et3 = 1,1,1,1
        rn_it1,rn_its,rn_it2,rn_it3 = 1,1,1,1
        rn_t = 1
        rn_d = 1
        rn_u = 1
    else:
        (rn_et1,rn_ets,rn_et2,rn_et3,rn_it1,rn_its,rn_it2,rn_it3,rn_t,rn_d,rn_u) = rand

    (path,end,dist,trans,terminal,storage)= user_data

    i_t,i_d,i_u = i_t_d_u
    i_ii_iii = i_t + '_' + i_d + '_' + i_u 
    [et1,ets,et2,et3],_,[it1,its,it2,it3],_,_ = get_pathways(path,i_ii_iii)# t = i_t, d = i_d, u = i_u
    x3,xisa,xisb,x4,x5 = h2_d_f(it1,its,it2,it3,i_d,i_u,demand,spd,dd,user_data) 
    x1,xesa,xesb,x2 = h2_s_f(et1,ets,et2,et3,i_t,x3,sps,dt,user_data) 
    # print(x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5)
    # print(x1,x2,x3,x4,x5)
    et1_p,ets_p,et2_p,et3_p = get_tp_p(terminal,et1),get_s_p(storage,ets,sps),get_tp_p(terminal,et2),get_tp_p(terminal,et3)
    t_fc = get_t_fc(trans,i_t,dt)
    t_pc = get_t_pc(trans,i_t,dt)
    it1_p,its_p,it2_p,it3_p = get_tp_p(terminal,it1),get_s_p(storage,its,spd),get_tp_p(terminal,it2),get_tp_p(terminal,it3)
    d_fc,u_p = get_d_fc(dist,i_d,dd),get_u_p(end,i_u,i_d)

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
    et1_c,_,_,_,_ = get_tp_cdata(terminal,et1,x1,lfs,drs,ufs1,eps,rn=rn_et1)
    ets_c,_,_,_,_ = get_s_cdata(storage,ets,xesa,lfs,drs,ufs2,eps,sps,rn=rn_ets)
    et2_c,_,_,_,_ = get_tp_cdata(terminal,et2,xesb,lfs,drs,ufs2,eps,rn=rn_et2)
    et3_c,_,_,_,_ = get_tp_cdata(terminal,et3,x1,lfs,drs,ufs1,eps,rn=rn_et3)
    t_c = get_t_cdata(trans,i_t,dt,fps,eps,ufs2,rn=rn_t)
    it1_c,_,_,_,_ = get_tp_cdata(terminal,it1,x3,lfd,drd,ufd1,epd,rn=rn_it1)
    its_c,_,_,_,_ = get_s_cdata(storage,its,xisa,lfd,drd,ufd2,epd,spd,rn=rn_its)
    it2_c,_,_,_,_ = get_tp_cdata(terminal,it2,xisb,lfd,drd,ufd2,epd,rn=rn_it2)
    it3_c,_,_,_,_ = get_tp_cdata(terminal,it3,x3,lfd,drd,ufd1,epd,rn=rn_it3)
    d_c = get_d_cdata(dist,i_d,dd,fpt,ufd2,rn=rn_d)
    u_c = get_u_cdata(end,i_u,i_d,lfd,epd,rn=rn_u)

    cost,b_cost_1,b_cost_2 = get_cost(i_u,demand,dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,hef,cts,ctd,fpt,fps,cfdiesel,cfhfo,
    et1_c,ets_c,et2_c,et3_c,t_c,it1_c,its_c,it2_c,it3_c,d_c,u_c,carbon_s,carbon_t,carbon_d,
    x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,it1_p,its_p,it2_p,it3_p,d_fc,u_p)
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
        co2 = terminal.loc[i_ii,'co2']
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
        
def get_t_loss(trans,i_t,dt):
    bog=trans.loc[i_t,'bog']*dt/1000
    ul=trans.loc[i_t,'ul']
    return bog,ul
def get_t_fc(trans,i_t,dt):
    return trans.loc[i_t,'fuel']
def get_t_pc(trans,i_t,dt):
    t_pc  = trans.loc[i_t,'power']
    if i_t =='CH70P': 
        a = ((dt//160-1) * trans.loc[i_t,'power'])
        b = (dt//160 * trans.loc[i_t,'power'])
        t_pc = np.where(dt%160 > 0, b, a)
    return t_pc 

def get_t_cdata(trans,i_t,dt,fps,eps,ufs,rn=1):
    if i_t != 'CH70P':
        sfc = (trans.loc[i_t,'sfc'])*rn   
        t_fc = trans.loc[i_t,'fuel']
        speed,unloadt,loadt = trans.loc[i_t,'speed'],trans.loc[i_t,'unloadt'],trans.loc[i_t,'loadt']
        t_c = (t_fc*dt/1000*2*fps+sfc/1000*(2*dt/speed+unloadt+loadt)) 
    elif i_t =='CH70P':
        # t_c = (0.5564 *(dt/1000)**1.2005 /ufs)*rn
        t_pc = get_t_pc(trans,i_t,dt)
        t_c = (0.396 *(dt/1000)**1.0768 /ufs)*rn + t_pc*eps/1000
    return t_c

def get_d_loss(dist,i_d,dd):
    bog=dist.loc[i_d,'bog']*dd/1000
    ul=dist.loc[i_d,'ul']
    return bog,ul
def get_d_fc(dist,i_d,dd):
    return dist.loc[i_d,'fuel']
def get_d_cdata(dist,i_d,dd,fpt,ufd,rn=1):
    if i_d != 'CH40P' and i_d !='LNH3P':
        sfc = (dist.loc[i_d,'sfc'])*rn   
        d_fc = dist.loc[i_d,'fuel']
        speed,unloadt,loadt = dist.loc[i_d,'speed'],dist.loc[i_d,'unloadt'],dist.loc[i_d,'loadt']
        d_c = (d_fc*dd/1000*2*fpt+sfc/1000*(2*dd/speed+unloadt+loadt)) 

    elif i_d == 'CH40P':
        d_c = (0.0002 * ((dd)**1.1609) / ufd)*rn 
    elif i_d == 'LNH3P':
        sfc = (dist.loc[i_d,'sfc'])*rn   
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
    (_,end,dist,_,terminal,storage)= user_data
    u_loss = get_u_loss(end,i_u,i_d)
    x5 =  demand/(1-u_loss)
    d_bog,d_ul = get_d_loss(dist,i_d,dd)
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
        xisa=0
        xisb=0
    return x3,xisa,xisb,x4,x5

def h2_s_f(et1,ets,et2,et3,i_t,x3,sps,dt,user_data):
    (_,_,_,trans,terminal,storage)= user_data
    t_bog,t_ul = get_t_loss(trans,i_t,dt)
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
        xesa=0
        xesb=0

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

    # carbon = (x1*hef+(x1*et3_p)*gefs+x2*t_fc*dt/1000*2*cfhfo+(x3*it3_p+x5*u_p)*gefd+x4*d_fc*dd/1000*2*cfdiesel)/demand     
    # carbon_s = (x1*hef+(x1*et3_p)*gefs)/demand
    # carbon_t = (x2*t_fc*dt/1000*2*cfhfo)/demand
    # carbon_d = ((x3*it3_p+x5*u_p)*gefd+x4*d_fc*dd/1000*2*cfdiesel)/demand          
    return carbon,carbon_s,carbon_t,carbon_d

def get_cost(i_u,demand,dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,hef,cts,ctd,fpt,fps,cfdiesel,cfhfo,
et1_c,ets_c,et2_c,et3_c,t_c,it1_c,its_c,it2_c,it3_c,d_c,u_c,carbon_s,carbon_t,carbon_d,
x1,xesa,xesb,x2,x3,xisa,xisb,x4,x5,et1_p,ets_p,et2_p,et3_p,t_fc,it1_p,its_p,it2_p,it3_p,d_fc,u_p):   

    # x1*h2p+(x1*et1_p+xesa*ets_p+xesb*et2_p)*eps/1000+x2*t_fc*dt/1000*2*fps+(x3*it1_p+xisa*its_p+xisb*it2_p+x5*u_p)*epd/1000+x4*d_fc*dd*2*fpt
    # cost = (x1*h2p+x1*et1_c+xesa*ets_c+xesb*et2_c+x2*t_c+x3*it1_c+xisa*its_c+xisb*it2_c+x4*d_c+x5*u_c)/demand \
    # +carbon_s*cts + carbon_t*(cts+ctd)/2 + carbon_d *ctd 
    
    cost = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts + x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2\
        +x3*it1_c+x3*it1_p*gefd*ctd   +xisa*its_c+xisa*its_p*gefd*ctd   +xisb*it2_c+xisb*it2_p*gefd*ctd    +x3*it3_c+x3*it3_p*gefd*ctd\
        +x4*d_c+x4*d_fc*dd/1000*2*cfdiesel*ctd   +x5*u_c+x5*u_p*gefd*ctd)/demand 
    
    # b_cost_1 = [h2p,et1_c,ets_c,et2_c,t_c,it1_c,its_c,it2_c,d_c,u_c]
    # b_cost_1 = [h2p,et1_c+ets_c+et2_c,t_c,it1_c+its_c+it2_c,d_c,u_c]       
    # b_cost_2 = [x1*h2p/demand,x1*et1_c/demand,xesa*ets_c/demand,xesb*et2_c/demand,x2*t_c/demand,x3*it1_c/demand,xisa*its_c/demand,xisb*it2_c/demand,x4*d_c/demand,x5*u_c/demand]  
    # b_cost_2 = [x1*h2p/demand,x1*et1_c/demand+xesa*ets_c/demand+xesb*et2_c/demand,x2*t_c/demand,x3*it1_c/demand+xisa*its_c/demand+xisb*it2_c/demand,x4*d_c/demand,x5*u_c/demand]  

    cost_x1 = (x1*h2p+x1*hef*cts)/x1 

    # cost_xesa = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts)/xesa
    # cost_xesb = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts)/xesb 
    cost_x2 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts)/x2  - cost_x1
    # print(':::',(x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts)/x1-cost_x1)
    # print(x1,x2)
    cost_x3 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts  +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2)/x3  - cost_x2 -cost_x1
    # cost_xisa = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts\
        # +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd )/xisa 
    # cost_xisb = (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts\
        # +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd  +xisa*its_c+xisa*its_p*gefd*ctd)/xisb 
    cost_x4 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd  +xisa*its_c+xisa*its_p*gefd*ctd +xisb*it2_c+xisb*it2_p*gefd*ctd  +x3*it3_c+x3*it3_p*gefd*ctd)/x4 -cost_x3 -cost_x2 -cost_x1
    cost_x5 =   (x1*h2p+x1*hef*cts   + x1*et1_c+x1*et1_p*gefs*cts   +xesa*ets_c+xesa*ets_p*gefs*cts +xesb*et2_c+xesb*et2_p*gefs*cts  +x1*et3_c+x1*et3_p*gefs*cts\
        +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2   +x3*it1_c+x3*it1_p*gefd*ctd  +xisa*its_c+xisa*its_p*gefd*ctd +xisb*it2_c+xisb*it2_p*gefd*ctd  +x3*it3_c+x3*it3_p*gefd*ctd+x4*d_c+x4*d_fc*dd/1000*2*cfdiesel*ctd)/x5  -cost_x4 -cost_x3 -cost_x2 -cost_x1
    cost_x6 = cost - cost_x5 - cost_x4 -cost_x3 -cost_x2 -cost_x1


    b_cost_1 = [cost_x1,cost_x2,cost_x3,cost_x4,cost_x5,cost_x6]
    b_cost_2 = [0,0,0,0,0,0]
    if i_u == 'LNH3':
        cost = cost/29.66*33.3
        b_cost_1 = [cost_x1/29.66*33.3,cost_x2/29.66*33.3,cost_x3/29.66*33.3,cost_x4/29.66*33.3,cost_x5/29.66*33.3,cost_x6/29.66*33.3]


    # # cost = (x1*h2p+x1*et3_c+x2*t_c+x3*it3_c+x4*d_c+x5*u_c)/demand \
    # # +carbon_s*cts + carbon_t*(cts+ctd)/2 + carbon_d *ctd

    # cost = (x1*h2p+x1*hef*cts   + x1*et3_c+x1*et3_p*gefs*cts \
    #     +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2\
    #     +x3*it3_c+x3*it3_p*gefd*ctd   +x4*d_c+x4*d_fc*dd/1000*2*cfdiesel*ctd   +x5*u_c+x5*u_p*gefd*ctd)/demand 
    
    # # b_cost_1 = h2p,et3_c,t_c,it3_c,d_c,u_c
    # # b_cost_2 = x1*h2p/demand,x1*et3_c/demand,x2*t_c/demand,x3*it3_c/demand,x4*d_c/demand,x5*u_c/demand


    # cost_x1 = (x1*h2p+x1*hef*cts)/x1 

    # cost_x2 =   (x1*h2p+x1*hef*cts   + x1*et3_c+x1*et3_p*gefs*cts  )/x2  - cost_x1
    # cost_x3 =   (x1*h2p+x1*hef*cts   + x1*et3_c+x1*et3_p*gefs*cts   +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2)/x3  -cost_x2 -cost_x1
    # cost_x4 =   (x1*h2p+x1*hef*cts   + x1*et3_c+x1*et3_p*gefs*cts   +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2   +x3*it3_c+x3*it3_p*gefd*ctd)/x4 -cost_x3 -cost_x2 -cost_x1
    # cost_x5 =   (x1*h2p+x1*hef*cts   + x1*et3_c+x1*et3_p*gefs*cts   +x2*t_c+x2*t_fc*dt/1000*2*cfhfo*(cts+ctd)/2   +x3*it3_c+x3*it3_p*gefd*ctd  +x4*d_c+x4*d_fc*dd/1000*2*cfdiesel*ctd)/x5  -cost_x4 -cost_x3 -cost_x2 -cost_x1
    # cost_x6 = cost - cost_x5 - cost_x4 -cost_x3 -cost_x2 -cost_x1
    # b_cost_1 = [cost_x1,cost_x2,cost_x3,cost_x4,cost_x5,cost_x6]
    # b_cost_2 = [0,0,0,0,0,0]

    return cost,b_cost_1,b_cost_2   













# print(get_tp_cdata(terminal,'CH20P_LH2',200,0.08,0.9,100))
# print(get_s_cdata(storage,'LH2',200,0.08,0.9,100,14))

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='LH2S',i_d='CH40P',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='MCHS',i_d='CH40P',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='CH70P',i_d='CH40P',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='LNH3S',i_d='CH40P',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='LNH3',i_t='LNH3S',i_d='LNH3P',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH700',i_t='LH2S',i_d='LH2T',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH700',i_t='MCHS',i_d='CH540T',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH700',i_t='CH70P',i_d='CH40P',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# eff,carbon,cost,b_cost_1,b_cost_2 = main_fun(i_u='CH700',i_t='LNH3S',i_d='CH540T',demand=1000,dt=10000,dd=20,lfs=1,lfd=1,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=0.08,drd=0.08,eps=100,epd=140,gefs=0.42,gefd=0.42,effps=0.45,effpd=0.45,h2p=2,hef=0,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0306)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)




# literature
# path=read_default_path()
# end=read_default_end() 
# dist=read_default_dist()
# trans=read_default_trans()
# terminal=read_default_terminal()
# storage=read_default_storage()
# user_data=(path,end,dist,trans,terminal,storage)
# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='LH2S',i_d='CH40P',demand=380,dt=23407,dd=0,lfs=1.3,lfd=1.23,ufs=0.90,ufd=0.90,sps=35,spd=66,drs=0.075,drd=0.075,eps=46,epd=160,gefs=0.016,gefd=0.367,effps=0.45,effpd=0.45,h2p=2,hef=0.5,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0527,user_data=user_data)#12*1.1*1.11/(1000000/3600)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)

# eff,carbon,cost,b_cost_1,b_cost_2 =main_fun(i_u='CH20',i_t='LNH3S',i_d='CH40P',demand=360,dt=23407,dd=0,lfs=1.3,lfd=1.23,ufs=0.90,ufd=0.90,sps=36,spd=53,drs=0.075,drd=0.075,eps=46,epd=160,gefs=0.016,gefd=0.3672,effps=0.45,effpd=0.45,h2p=2,hef=0.5,cts=0.0,ctd=0.0,fpt=0.115,fps=0.0527,user_data=user_data)
# print('Efficiency:',eff,'Carbon:',carbon,'Cost:',cost)
# print('Breakdown by processes:',b_cost_1)
# print('Breakdown by entities:',b_cost_2)



