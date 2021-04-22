# -*- coding: utf-8 -*-
"""
Projecting and plotting functions for H2 demand
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
import math
import re
import time
import datetime
import os
import pathlib
import sys
# Third party
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib import rc, font_manager
import seaborn as sns
from sklearn import linear_model
from scipy.optimize import curve_fit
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

def sector_proj(name,b_y,e_y,his_energy,method,base_year,base,rate,dt,tm,K,ratio):
    years = np.arange(b_y,e_y+1,1)    
    
    try:
        x= his_energy.columns.astype(int).tolist()
        y = his_energy.iloc[0].values
        years2= np.arange(x[0],e_y+1,1)
    except AttributeError:
        x,y=[],[]
        years2= years

    if method == 1: 
        proj,coef = annual_fitting(x,y,years2,base_year,base,rate)
    elif method == 2:
        proj,coef = linear_fitting(x,y,years2,base_year,base,rate)
    elif method == 3:
        proj,coef = logistic_fitting(x,y,years2)
    else:
        None
     
    proj_slices = proj[(-1+b_y-e_y):]
    item1 = name
    item2 = name 
    penetration = logistic_np(dt,tm,K,b_y,e_y)
    h2_proj = proj_slices*penetration/ratio

    m = proj.shape
    proj = proj.reshape(1,m[0])
    proj_energy_df = pd.DataFrame(proj,index=pd.MultiIndex.from_tuples([item1], 
    names=['country', 'sector']),columns = years2.astype(str))
    m = h2_proj.shape
    h2_proj = h2_proj.reshape(1,m[0])
    h2_proj_df = pd.DataFrame(h2_proj,index=pd.MultiIndex.from_tuples([item2], 
    names=['country', 'sector']),columns = years.astype(str))

    return proj_energy_df,h2_proj_df,coef

def plot_proj(his_energy,proj_energy,h2_proj,title,*args,**kwargs):
    
    fig, ax = plt.subplots(nrows=1, ncols=1,figsize=(4,2))# This code takes around 0.25 s to run!!!!! Shocking!!!!!
    
    ax.plot(proj_energy.columns.astype(int).tolist(),proj_energy.iloc[0],linewidth =3, label='Energy_Projection',color='C1',linestyle = 'solid',zorder=1)#markersize=4,marker='s',
    try:
        ax.scatter(his_energy.columns.astype(int).tolist(),his_energy.iloc[0],label='Historical',color='C0',marker='o',s=5,zorder=2)
    except AttributeError:
        pass # IF his_energy is None
    ax.plot(h2_proj.columns.astype(int).tolist(),h2_proj.iloc[0],linewidth =3, label='H2_Projection',color='C2',linestyle = 'solid',zorder=1)#markersize=4,marker='d',
    # ax.set(xlim=[0,10100],ylim=[40,100])#
    ax.set_title(title,**font1)
    ax.set_xlabel('Years',**font2)#
    ax.set_ylabel('ktoe/y',**font2)#
    ax.legend(prop=font3,ncol=2,loc='best')
    coef = args[0]

    if coef[0] == 1:
        # equation = '%.3f*(1+%.3f)^(x-%.3f)' % tuple(coef[1:])
        equation = '{a}*(1+{b})^(x-{c})'.format(a='%.1f' % coef[1],b='%.3f' % coef[2],c='%.0f' % coef[3])
    elif coef[0] == 2:
        # equation = '%.3f*x + %.3f' % tuple(coef[1:])
        equation = '{b}+{a}*x'.format(a='%.1f' % coef[1],b='%.3f' % coef[2])
    elif coef[0] == 3: 
        # equation = '%5.3f/(1+%5.3f*e^(%5.3f*x-%5.3f+1)' % tuple(coef[1:])
        equation = '{c}/(1+{a}*e^({b}*x-{d}+1)'.format(a='%.1f' % coef[1],b='%.3f' % coef[2],c='%.1f' % coef[3],d='%.0f' % coef[4])
    else:
        None
    a = int(len(proj_energy.columns)/3*2)
    ax.text(int(proj_energy.columns[a]),proj_energy.iat[0,a],equation,va="top",ha="right",**font2)

    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)
    fig.tight_layout()
    plt.subplots_adjust(left=0.15,bottom=0.1,top=0.90,right=0.95,hspace=0.35,wspace=0.2)

    return fig

def plot_h2(data):
    color = ['C0','C1','C2','C3','C4','C5']
    fig, ax = plt.subplots(nrows=1, ncols=1,figsize=(4,2))
    j = 0
    for i in data:
        df = data[i]
        if df.empty == False:
            ax.plot(df.columns.astype(int).tolist(),df.iloc[0]*1000/365*0.349,linewidth =3, label=i,color=color[j],linestyle = 'solid')#markersize=4,,marker='o'
            j = j+1
            
    ax.set_title('H2 Demand Projections',**font1)
    ax.set_xlabel('Years',**font2)#
    ax.set_ylabel('t/d',**font2)#
    ax.legend(prop=font3,ncol=2,loc='best')

    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)

    fig.tight_layout()
    plt.subplots_adjust(left=0.15,bottom=0.1,top=0.90,right=0.95,hspace=0.35,wspace=0.2)   
    return fig

def plot_h2_proj(df):
    fig, ax = plt.subplots(nrows=1, ncols=1,figsize=(4,2))#,
    # ktoe to t H2/day 1 toe energy = 0.349 t H2 
    # kg hydrogen equivalent
    # ammonia 5.25 kWh/kg h2 33.3kWh/kg   6.34 kg ammonia = 1 kg H2  
    df.iloc[::] = df.iloc[::]*1000/365*0.349   
    df = df.T 
    if df.empty ==False:
        df.plot(ax=ax, kind = 'line',linewidth =2, markersize=4)
        # ax.set(xlim=[0,10100],ylim=[40,100])#
        ax.set_title('Selected H2 Demand Comparisons',**font1)
        ax.set_xlabel('Years',**font2)#
        ax.set_ylabel('t/d',**font2)#
        ax.legend(prop=font3,ncol=2,loc='best')

        for label in ax.get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax.get_yticklabels():
            label.set_fontproperties(ticks_font)

    fig.tight_layout()
    plt.subplots_adjust(left=0.15,bottom=0.1,top=0.90,right=0.95,hspace=0.35,wspace=0.2)    
    return fig

def logistic(dt,tm,K,b_y,e_y):    
    years = np.arange(b_y,e_y+1,1)
    t = np.arange(1,e_y - b_y,1)
    penetration = []
    for t in range(e_y - b_y + 1):
        t=t+1
        value = K/(1+math.exp(-math.log(81)/dt*(t-tm)))
        penetration.append(value)

    df = pd.DataFrame({'t':years,'Penetration': penetration})
    df.set_index(["t"], inplace=True)

    return penetration

def logistic_np(dt,tm,K,b_y,e_y):    
    years = np.arange(b_y,e_y+1,1)
    t = np.arange(1,e_y-b_y+1+1,1)
    penetration = K/(1+np.exp(-math.log(81)/dt*(t-tm)))

    return penetration

# non-linear (annual) fitting using Scipy
# Given: xdata, ydata. xnew is the list including projected elements, begin_y is the first element of xdata
# Return: y
def annual_fitting(xdata,ydata,xnew,*args):

    xdata = np.array(xdata)
    ydata = np.array(ydata)

    base_year, base, rate = args
    base_year = float(base_year)
    if base_year > 0 and base > 0:
        y = base*(1+rate)**(xnew-base_year)
        a,b,c = base,rate,base_year
    else:
        (m,) = xdata.shape
        
        x1 = xdata[0]
        yn = ydata[-1]
        def func(x, a, b):
            return a*(1+b)**(x-x1)  

        if m <=1:
            y = yn*(1)**(xnew-x1)
            (a,b,c) = (yn,0,x1)  
        else:
            popt, pcov = curve_fit(func, xdata, ydata)
            y = func(xnew, *popt)
            (a,b) = popt 
            c= x1    
        
    return y,(1,a,b,c)

# linear fitting using Scipy
# Given: xdata, ydata. xnew is the list including projected elements
# Return: y
def linear_fitting(xdata,ydata,xnew,*args):

    xdata = np.array(xdata)
    ydata = np.array(ydata)
    def func(x, a, b):
        return a*x+b
    base_year, base, rate = args
    if base_year > 0 and base > 0:
        y = base*(1+rate*(xnew-base_year))
        (a,b)=(base*rate,base-base*rate*base_year)
    else:
        popt, pcov = curve_fit(func, xdata, ydata)
        y = func(xnew, *popt)
        (a,b) = popt   
    return y,(2,a,b)

# logistic fitting
# The problem is we have to assume a begin year of the logistic fuction, which is not known based on given data set. 
def logistic_fitting(xdata,ydata,xnew):

    xdata = np.array(xdata)
    ydata = np.array(ydata)
    x1 = xdata[0]
    yn = ydata[-1]
    def func(x, a, b, c):
        return c/(1+a*np.exp(b*(x - x1 + 1)))

    popt, pcov = curve_fit(func, xdata, ydata,bounds=[[-np.inf,-np.inf,yn],[np.inf,np.inf,np.inf]])
    y = func(xnew, *popt)
    (a,b,c) = popt 
    d=x1 
    return y,(3,a,b,c,d)

# liear regression using sklearn
def regression(df,x_new):
    df = df.reset_index(drop=False)
    x=df.iloc[:,0].values.reshape(-1,1)
    y=df.iloc[:,1].values.reshape(-1,1)
    r=linear_model.LinearRegression()
    r.fit(x,y)
    [a,b] = [r.intercept_,r.coef_]
    x_new = x_new.reshape(-1,1)   
    y_pred = r.predict(x_new)
    y_pred = y_pred.flatten()
    
    return y_pred


def projection(df,years_s):
    years = [int(i) for i in years_s]
    year0 = df.values[:,1]
    year0.astype(int)
    year0 = year0.reshape((np.shape(year0)[0],1))
    base = df.values[:,2]
    base = base.reshape((np.shape(base)[0],1))
    value = df.values[:,3]
    value = value.reshape((np.shape(value)[0],1))
    percent = df.values[:,4]
    percent = percent.reshape((np.shape(percent)[0],1))

    result1 = value*(years-year0)  # when percent= 0 reuslt2 = base
    result2 = base*np.power((1+percent),(years-year0))
    result = result1 + result2
    result_df = pd.DataFrame(result, index = df.index, columns = years_s,dtype=float)
    return result_df

def projection2(df,years_s):
    years = [int(i) for i in years_s]
    year0 = df.values[:,0]
    year0.astype(int)
    year0 = year0.reshape((np.shape(year0)[0],1))
    value = df.values[:,1]
    value = value.reshape((np.shape(value)[0],1))
    percent = df.values[:,2]
    percent = percent.reshape((np.shape(percent)[0],1))

    result1 = value*(years-year0)  # when percent= 0 reuslt2 = 1
    result2 = 1*np.power((1+percent),(years-year0))
    result = result1 + result2
    result_df = pd.DataFrame(result, index = df.index, columns = years_s,dtype=float)
    return result_df

def projection3(df,years_s):
    years = [int(i) for i in years_s]
    year0 = df.values[:,0]
    year0.astype(int)
    year0 = year0.reshape((np.shape(year0)[0],1))
    low = df.values[:,1]
    low = low.reshape((np.shape(low)[0],1))
    up = df.values[:,2]
    up = up.reshape((np.shape(up)[0],1))
    K = up - low
    e_y = years[-1] 
    b_y = years[0]
    dt = (e_y - b_y)/2
    tm = (e_y - b_y)/2

    result = low + logistic_np(dt,tm,K,b_y,e_y)
    result_df = pd.DataFrame(result, index = df.index, columns = years_s,dtype=float)
    return result_df

