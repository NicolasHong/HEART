# -*- coding: utf-8 -*-
"""
Costing and plotting functions for Water Electrolysis
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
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
from core import tree
from core import miscellaneous as misc

def we_proj(all_years,*args):
    ref_year,ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,elec,eic_a,eic_b,eff_a,eff_b,sl_a,sl_b,rate,method = args

    eic_t = we_project_eic(ref_eic,ref_year,all_years,eic_a,eic_b,method)
    eff_t = we_project_eff(ref_eff,ref_year,all_years,eff_a,eff_b,method)
    sl_t = we_project_sl(ref_sl,ref_year,all_years,sl_a,sl_b,method)

    power_t=we_power(eff_t,bop)
    # print('eic_t',eic_t,'eff_t',eff_t,'sl_t',sl_t)
    _,_,capex_t=we_capex(eic_t,eff_t,bop,sl_t,uf,rc,pl,ref_cap,A,B,C,D,land,rate)
    cost_t =we_cost(capex_t,fxopex,ref_cap,uf,power_t,elec,pl,rate)   

    return eic_t,eff_t,sl_t,power_t,capex_t,cost_t

def we_all(*args):
    ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,elec,rate = args
    l,x,capex = we_capex(ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,A,B,C,D,land,rate)
    power = we_power(ref_eff,bop)
    cost = we_cost(capex,fxopex,ref_cap,uf,power,elec,pl,rate)
    return l,x,capex,power,cost

def we_capex(ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,A,B,C,D,land,rate):
    #l: year of replacement
    #x: number of replacement
    #drc: discounted replacement cost
        
    l=ref_sl/(24*365*uf)
    x=pl//l    
    try:
        x=x.astype(int)
    except AttributeError:
        x=int(x)       
    drc=0
    maxx = np.max(x)
    x_r = x
    for i in range(maxx):   
        drc+=rc/(1+rate)**(x_r*l)*return_zero(x_r)
        x_r = x_r - 1 

    capex0=ref_eic*(33.4/ref_eff*1+bop)*ref_cap*1000/24/1000000
    capex=(1+drc+A+B+C+D+land)*capex0

    l=np.around(l,decimals=1)
    capex=np.around(capex,decimals=1)        
    
    return l,x,capex

def return_zero(x_r):
    try:
        zero = np.zeros((x_r.shape))
        comp = x_r > zero
        comp = comp + 0
        return comp
    except AttributeError:
        return 1

def we_power(ref_eff,bop):
    #l: year of replacement
    #x: number of replacement
    #drc: discounted replacement cost
    #af: annual factor
     
    power=(33.4/ref_eff*1+bop)
    power= np.around(power,decimals=1)

    return power
def we_cost(capex,fxopex,ref_cap,uf,power,elec,pl,rate):
    #af: annual factor
    af=rate*(1+rate)**pl/((1+rate)**pl-1) 
    cost=power*elec/1000+capex*1000000*af/(ref_cap*1000*365*uf)+capex*1000000*fxopex/(ref_cap*1000*365*uf)
    cost=np.around(cost,decimals=1)
    return cost    

def we_project_eic(ref_eic,ref_year,all_years,eic_a,eic_b,method):
    if method==1:        
        eic = ref_eic * (eic_a + eic_b*(all_years - ref_year))
    elif method==2:
        eic= ref_eic * eic_a * np.exp(eic_b*(all_years - ref_year))
    else:
        eic= ref_eic * (1 + 0*(all_years - ref_year))
    return eic

def we_project_eff(ref_eff,ref_year,all_years,eff_a,eff_b,method):
    if method == 1:
        eff=ref_eff * (eff_a + eff_b*(all_years - ref_year)) 
    elif method == 2:
        eff=ref_eff * eff_a * np.exp(eff_b*(all_years - ref_year))
    else:
        eff=ref_eff * (1 + 0*(all_years - ref_year))           
    return eff
   
def we_project_sl(ref_sl,ref_year,all_years,sl_a,sl_b,method):    
    if method == 1:
        sl=ref_sl * (sl_a + sl_b*(all_years - ref_year))
    elif method == 2:
        sl=ref_sl * sl_a * np.exp(sl_b*(all_years - ref_year))
    else:
        sl=ref_sl * (1 + 0*(all_years - ref_year))
    try:
        sl= sl.astype(int)  
    except AttributeError:
        sl=int(sl)          
    return sl
    
def we_fig(x,y,title,width,height,ax1):
    ax1.plot(x,y,'r--')
    ax1.set_ylabel(title)
    ax1.set_xlabel('Years')

    return ax1
    
if __name__ == "__main__":   
    messagebox.showinfo('Warning','For import')