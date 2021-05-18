# -*- coding: utf-8 -*-
"""
Costing and plotting function for H2 production
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
import re
import math
import os
import pathlib
import sys
# Third party
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib.ticker import MultipleLocator, FormatStrFormatter
from matplotlib import rc, font_manager
import seaborn as sns
from gams import *

sns.set_style('whitegrid') 

plt.rcParams['image.interpolation'] = 'nearest' 
plt.rcParams['image.cmap'] = 'gray'
plt.rcParams['savefig.dpi'] = 100 
plt.rcParams['figure.dpi'] = 100 

font1 = {'family' : 'Calibri','weight' : 'bold','size'   : 15,}
font2 = {'family' : 'Calibri','weight' : 'bold','size'   : 12,}
font3 = {'family' : 'Calibri','weight' : 'bold','size'   : 12,}

ticks_font = font_manager.FontProperties(family='Cambria', style='normal',size=12, weight='bold', stretch='normal')

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))

def break_down_bar(df,df2,year_1,year_2):   
    fig, ax = plt.subplots(nrows=1, ncols=1,figsize=(12,8))#,        
    ax.set_title("Production Cost Breakdown",**font2)

    item = df.index.tolist()
    column = df.columns.tolist()
    # if len(item)<=20:
    #     k = 20 - len(item)
    #     b_l = [0]*len(column)
    #     dic = dict(zip(column,b_l))
        
    #     for i in range(k):
    #         b_s = pd.Series(dic,name='blank_'+ str(i))
    #         df = df.append(b_s)
    # item = df.index.tolist()
    color=['C0','C1','C2','C3','C4','C5','C6','C7']
    x = range(len(item))
    a=[0 for i in range(len(item))]
    b_list=[] 
    for (index,val) in enumerate(column):
        if index < len(column):
            val_list = df[val].tolist()
            if index == 0:
                ax.bar([i-0.2 for i in x], val_list, label=val + '_' + year_1,width=0.4,color=color[index])
            else:
                ax.bar([i-0.2 for i in x], val_list, bottom = a,label=val + '_' + year_1,width=0.4,color=color[index])
            b_list = [val_list[j]+a[j] for j in range(len(val_list))]   
        a = b_list
        b_list=[]

    a=[0 for i in range(len(item))]
    b_list=[] 
    for (index,val) in enumerate(column):
        if index < len(column):
            val_list = df2[val].tolist()
            if index == 0:
                ax.bar([i+0.2 for i in x], val_list, label=val + '_' + year_2,width=0.4,color=color[index],hatch='xxx')
            else:
                ax.bar([i+0.2 for i in x], val_list, bottom = a,label=val + '_' + year_2, width=0.4,color=color[index],hatch='xxx')
            b_list = [val_list[j]+a[j] for j in range(len(val_list))]   
        a = b_list
        b_list=[]

    for tick in ax.get_xticklabels():
        tick.set_rotation(90)
        
    plt.legend(loc='best',ncol=2,prop=font3)

    cost1 = df.values.sum(axis=1)
    cost2 = df2.values.sum(axis=1)
    ymax1 = np.max(cost1)
    ymax2 = np.max(cost2)
    ymax = max(ymax1,ymax2)
    if len(item)<=20:
        ax.set_xlim(-0.5,19.5) 
    else:
        ax.set_xlim(-0.5,len(item)-0.5) 

    plt.xticks(x,item)

    ax.set_ylim(0,ymax*1.2) 

    ax.set_ylabel('\$/kg $\mathregular{H_2}$',**font2)#

    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)

    fig.tight_layout()
    plt.subplots_adjust(left=0.1,bottom=0.25,top=0.90,right=0.95,hspace=0.35,wspace=0.2)    
    return fig


def production_cost(energyp,electricity,ct,co2d,cr,ef,rate,tpd,energyghg,coef):
    (ref,capex,fxopex,elhv,power,eco2p,cco2p,minc,maxc,lt,sf,mincf,maxcf) = tuple(coef)
    
    design_tpd = tpd/maxcf
    unit = np.ceil(design_tpd/maxc)
    single_tpd = design_tpd/unit
    CAPEX = cr * unit*capex*(single_tpd/ref)**sf
    af=rate*(1+rate)**lt/((1+rate)**lt-1) 
    ACAPEX = af*CAPEX
    FXOPEX = fxopex * CAPEX
    VAOPEX = 33.3/(ef * elhv)*tpd*1000*365*energyp/1000 /1000000 + power*tpd*1000*365* electricity/1000 /1000000
    CARBONT = (max(eco2p,0)+energyghg*33.3/(ef * elhv))*tpd*1000*365* ct/1000/1000000
    CARBOND = cco2p*tpd*1000*365* co2d/1000 /1000000
    H2P = design_tpd 
    h2_cost = round((ACAPEX + FXOPEX + VAOPEX + CARBONT + CARBOND)*1000000/(tpd*1000*365), 2)
    break_c = round((ACAPEX)*1000000/(tpd*1000*365), 2)
    break_f = round((FXOPEX)*1000000/(tpd*1000*365), 2)
    break_v = round((VAOPEX)*1000000/(tpd*1000*365), 2)
    break_ct = round((CARBONT)*1000000/(tpd*1000*365), 2)
    break_cd = round((CARBOND)*1000000/(tpd*1000*365), 2)        

    return (break_c,break_f,break_v,break_ct,break_cd,h2_cost),(CAPEX,ACAPEX,FXOPEX,VAOPEX,CARBONT,CARBOND,H2P)

#if __name__ == "__main__":  

