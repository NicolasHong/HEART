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
from numpy.lib.function_base import bartlett
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from gams import *
from scipy.optimize import curve_fit

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import tree
from core import miscellaneous as misc

def we_proj(all_years,*args):
    ref_year,ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,ref_lcoe,t_uf,ref_bc,eic_a,eic_b,eff_a,eff_b,sl_a,sl_b,lcoe_a,lcoe_b,bc_a,bc_b,rate = args

    eic_t = we_project_eic_eff_sl(ref_eic,ref_year,all_years,eic_a,eic_b)
    
    eff_t = we_project_eic_eff_sl(ref_eff,ref_year,all_years,eff_a,eff_b)
    sl_t = we_project_eic_eff_sl(ref_sl,ref_year,all_years,sl_a,sl_b)
    lcoe_t = we_project_eic_eff_sl(ref_lcoe,ref_year,all_years,lcoe_a,lcoe_b)
    bc_t = we_project_eic_eff_sl(ref_bc,ref_year,all_years,bc_a,bc_b)
    try:
        sl_t = sl_t.astype(int)  
    except AttributeError:
        sl_t =int(sl_t)          

    power_t=we_power(eff_t,bop)

    _,_,capex_t,m_capex_t,b_capex_t=we_capex(eic_t,eff_t,bop,sl_t,uf,rc,pl,ref_cap,A,B,C,D,land,t_uf,ref_bc,rate)
    cost_t =we_cost(capex_t,fxopex,ref_cap,t_uf,power_t,lcoe_t,pl,rate)   

    return eic_t,eff_t,sl_t,lcoe_t,bc_t,power_t,capex_t,m_capex_t,b_capex_t,cost_t

def we_all(*args): # get cost for single point?
    ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,ref_lcoe,t_uf,ref_bc,rate = args
    l,x,capex,_,_ = we_capex(ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,A,B,C,D,land,t_uf,ref_bc,rate)
    power = we_power(ref_eff,bop)
    cost = we_cost(capex,fxopex,ref_cap,t_uf,power,ref_lcoe,pl,rate)
    return l,x,capex,power,cost

def we_capex(ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,A,B,C,D,land,t_uf,ref_bc,rate):
    #l: year of replacement
    #x: number of replacement
    #drc: discounted replacement cost
        
    l=ref_sl/(24*365*t_uf)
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
    
    # ref_cap as tonne H2/day into kW
    # Note that ref_eff is the nominal capacity!!!!!!!
    # ref_eic, as $/kWh
    # ref_eff, lhv efficiency; bop is blance of power Thus, 33.3/ref_eff + bop is kWh/kg
    
    ref_cap_kw = (33.3/ref_eff*1+bop)*ref_cap*1000/24
    battery_cap = ref_cap_kw * 24 * (t_uf-uf)

    main_capex=(1+drc+A+B+C+D+land)*ref_eic*ref_cap_kw/1000000 
    battery_capex = battery_cap*ref_bc/1000000

    capex= main_capex + battery_capex

    l=np.around(l,decimals=1)
    capex=np.around(capex,decimals=1)        
    
    return l,x,capex,main_capex,battery_capex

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
     
    power=(33.3/ref_eff*1+bop)
    power= np.around(power,decimals=1)

    return power
def we_cost(capex,fxopex,ref_cap,uf,power,ref_lcoe,pl,rate): # uf should be t_uf
    #af: annual factor
    af=rate*(1+rate)**pl/((1+rate)**pl-1) 
    cost=power*ref_lcoe/1000+capex*1000000*af/(ref_cap*1000*365*uf)+capex*1000000*fxopex/(ref_cap*1000*365*uf)
    cost=np.around(cost,decimals=1)
    
    return cost    


def we_project_eic_eff_sl(base,ref_year,all_years,a,b):

    proj = a *(all_years - ref_year) + base * np.power((1+b),(all_years - ref_year))
    
    return proj
    
def we_fig(x,y,ylabel,ax1,a=None,b=None):
    ax1.plot(x,y,'r--')

    x0= x[0]
    base = y[0]
    if a ==None and b==None:
        b = annual_fitting(x,y)
        a = 0
        def funcb(x, b):
            return base*(1+b)**(x-x0)  

        ax1.plot(x,funcb(x,b),'g--')

    if b != 0:
        equation = '{base}*(1+{b})^(x-{x0})'.format(base='%.1f' % base,b='%.4f' % b,x0='%.0f' % x0)
    if a != 0:
        equation = '{base}+{a}*(x-{x0})'.format(base='%.1f' % base,a='%.4f' % a,x0='%.0f' % x0)
   
    (m,)=x.shape
    ax1.text(x[m//2],y[m//2],equation,va="top",ha="right")

    ax1.set_ylabel(ylabel)
    ax1.set_xlabel('Years')

    return ax1

def annual_fitting(xdata,ydata):
    x0 = xdata[0]
    base = ydata[0]
    def func(x, b):
        return base*(1+b)**(x-x0)  

    popt, pcov = curve_fit(func, xdata, ydata)
    (b) = popt 
    return b
    
def linear_fitting(xdata,ydata,xnew,*args):
    x0 = xdata[0]
    base = ydata[0]
    def func(x, a):
        return base+a*(x-x0)  

    popt, pcov = curve_fit(func, xdata, ydata)
    (a) = popt 


if __name__ == "__main__":   
    messagebox.showinfo('Warning','For import')