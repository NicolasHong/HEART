# -*- coding: utf-8 -*-
"""
Plotting for transport cost
"""
# Standard 
import math
import re
import os
import pathlib
import sys
# Third Party
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from brokenaxes import brokenaxes
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib.ticker import MultipleLocator, FormatStrFormatter, FuncFormatter 
from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
from matplotlib import rc, font_manager
import seaborn as sns

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local 
from core import transport 

sns.set_style('whitegrid') 

plt.rcParams['image.interpolation'] = 'nearest' 
plt.rcParams['image.cmap'] = 'gray'
plt.rcParams['savefig.dpi'] = 100 
plt.rcParams['figure.dpi'] = 100 

font1 = {'family' : 'Cambria','weight' : 'bold','size'   : 18,} #18 15  #
font2 = {'family' : 'Cambria','weight' : 'bold','size'   : 15,} #15 12  # title
font3 = {'family' : 'Cambria','weight' : 'bold','size'   : 10,} #10 12  # legend
font4 = {'family' : 'Cambria','weight' : 'bold','size'   : 12,} #10 12  # ticks
font5 = {'family' : 'Cambria','weight' : 'bold','size'   : 8,} #10 12  # ticks
# Calibri
ticks_font = font_manager.FontProperties(family='Cambria', style='normal',size=12, weight='bold', stretch='normal')


n_abc = {'1':'a','2':'b','3':'c','4':'d','5':'e','6':'f','7':'g','8':'h','9':'i'}
# col = {'0':'C0','1':'C1','2':'C2','3':'C3','4':'C4','5':'C5','6':'C6'}
col ={'LH2':'C0','MCH':'C1','CH70':'C2','LNH3':'C3','LNH3(DU)':'C4','None':'C20','CH3OH':'C5',
'BLH2':'C6','BMCH':'C7','BCH70':'C8','BLNH3':'C9','BLNH3(DU)':'C10','BCH3OH':'C11'
}
color=['C0','C1','C2','C3','C4','C5','C6','C7','C8','C9','C10','C11','C12','C13','C14']
marker=['o','v','^','<','>','s','d','1','2','3','4','8','p']

def curve_year(data,xlabel=None,ylabel=None,title=None,xlim=None,ylim=None,ylim_b_t=[0.1,0.1],size=(6.4,4.8),layout_l=None,filename=None
    ,fig_dpi=300,legend_col=1,legend_loc='upper left',legend_anchor=(0, 1),legend_off=False,double_y=False,coe_a=0,coe_b=0,ylabel2=None):
    """
    data: data (given as list) for plottting, if one subplot for one element in the list.
    xlable, ylabel: string, title: given as list, for each subplot
    xlim,ylim: given as list [lower,upper]
    ylim_b_t: given as list, factors to control the empty room above ymax and below ymin
    size: given as tuple
    layout_l : given as list
    filename: given as string
    legend_col: number of columns for legends. 
    """
    number = len(data)
    (m,n)=size
    fig, ax = plt.subplots(nrows=1, ncols=number, figsize=(m*number,n),squeeze=False)
    # convert column from str to int
    for k in range(number):
        data[k] = data[k].fillna(0) # replace nan by 0, dffillna(0) or df.replace(np.nan,0)
        new_df = data[k].rename(columns={i:int(i) for i in data[k].columns.tolist()})
        data[k] = new_df  

    if xlim ==None:
        xmin = min([np.min(data[k].columns) for k in range(number)])
        xmax = max([np.max(data[k].columns) for k in range(number)])  
        xlim = [xmin,xmax]
    if ylim ==None:
        ymin = min([np.min(df.values) for df in data])
        ymax = max([np.max(df.values) for df in data])  
        ymin = math.floor(ymin-ylim_b_t[0]*(ymax-ymin)) if math.ceil(ymin-ylim_b_t[0]*(ymax-ymin)) > ymin else math.ceil(ymin-ylim_b_t[0]*(ymax-ymin))
        ymax = ymax+ ylim_b_t[1]*(ymax-ymin)
        ylim = [ymin,ymax]    
    for k in range(number):     
        df = data[k]
        m = 0
        for i in df.index.tolist():
            # ax[0,k].plot(df.columns.tolist(),df.loc[i],linestyle=,dashes=,color=col, linewidth =3, markersize=5,label=)
            ax[0,k].plot(df.columns.tolist(),df.loc[i],linewidth =3, marker=marker[m],markersize=5,label=i)#,label='_nolegend_'
            m=m+1
        ax[0,k].set(xlim=xlim,ylim=ylim)#

        ax[0,k].set_xlabel(label_replace(xlabel),**font2)
        ax[0,k].set_ylabel(label_replace(ylabel),**font2)
        if legend_off ==False:
            ax[0,k].legend(prop=font3,ncol=legend_col,loc=legend_loc,bbox_to_anchor=legend_anchor,
            labelspacing=0.5,columnspacing=0.5,handlelength=1.8,handletextpad=0.5)
        
        if title != None:
            ax[0,k].set_title(label_replace(title[k]),**font2)

        for label in ax[0,k].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[0,k].get_yticklabels():
            label.set_fontproperties(ticks_font)
        
        if double_y == True:
            ax_t =ax[0,k].twinx()
            temp = [coe_a*i+coe_b for i in ylim]
            ylim_t = temp
            ax_t.set(xlim=xlim,ylim=ylim_t)
            ax_t.set_ylabel(label_replace(ylabel2),**font2)
            ax_t.yaxis.grid(False)
            for label in ax_t.get_yticklabels():
                label.set_fontproperties(ticks_font)

    if layout_l == None:
        fig.tight_layout()
    else:
        le,ri,bo,to,hs,ws = layout_l  #[0.15,0.95,0.06,0.90,0.4,0.2]
        plt.subplots_adjust(left=le,bottom=bo,top=to,right=ri,hspace=hs,wspace=ws)  
    
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})

    return fig

def break_down_bar(data,xlabel=None,ylabel=None,title=None,xlim=None,ylim=None,ylim_b_t=[0,0.1],size=(8,4),
    layout_l=None,filename=None,fig_dpi=300,legend_col=2,legend_loc='best',legend_anchor=(0, 1),legend_off=False):   

    number = len(data)
    (m,n)=size
    fig, ax = plt.subplots(nrows=number, ncols=1, figsize=(m,n*number),squeeze=False)

    if ylim ==None:
        ymax = max([np.max(df.values.sum(axis=1)) for df in data])  
        ymax = ymax+ ylim_b_t[1]*(ymax-0)
        ylim = [0,ymax]    

    for k in range(number):     
        df = data[k]
        item = df.index.tolist()
        column = df.columns.tolist()
        x = range(len(item))
        a=[0 for i in range(len(item))]
        b_list=[] 
        for (index,val) in enumerate(column):
            if index < len(column):
                val_list = df[val].tolist()
                if index == 0:
                    ax[k,0].bar(item, val_list, label=val,width=0.4,color=color[index])
                else:
                    ax[k,0].bar(item, val_list, bottom = a,label=val,width=0.4,color=color[index])
                b_list = [val_list[j]+a[j] for j in range(len(val_list))]   
            a = b_list
            b_list=[]

        for tick in ax[k,0].get_xticklabels():
            tick.set_rotation(90)

        xmajorLocator   = MultipleLocator(1) 
        xmajorFormatter = FormatStrFormatter('%.0f') 
        xminorLocator   = MultipleLocator(1) 
        ax[k,0].xaxis.set_major_locator(xmajorLocator)
        ax[k,0].xaxis.set_major_formatter(xmajorFormatter)
        ax[k,0].xaxis.set_minor_locator(xminorLocator)   
        lower=min(item)
        upper=max(item)
        ax[k,0].set_xlim(lower-0.5,upper+0.5)  
        ax[k,0].set_xticklabels(range(lower-1,upper+1,1))    
        
        # cost = df.values.sum(axis=1)
        # ymax = np.max(cost)
        # ax[k,0].set_ylim(0,ymax*1.2) 
        ax[k,0].set(ylim=ylim)#

        if legend_off ==False:
            ax[k,0].legend(prop=font3,ncol=legend_col,loc=legend_loc,
            labelspacing=0.5,columnspacing=0.5,handlelength=1.8,handletextpad=0.5) #bbox_to_anchor=legend_anchor,

        if title != None:
            ax[k,0].set_title(label_replace(title[k]),**font2)

        ax[k,0].set_xlabel(label_replace(xlabel),**font2)#    
        ax[k,0].set_ylabel(label_replace(ylabel),**font2)#

        for label in ax[k,0].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[k,0].get_yticklabels():
            label.set_fontproperties(ticks_font)

    if layout_l == None:
        fig.tight_layout()
    else:
        le,ri,bo,to,hs,ws = layout_l  #[0.15,0.95,0.06,0.90,0.4,0.2]
        plt.subplots_adjust(left=le,bottom=bo,top=to,right=ri,hspace=hs,wspace=ws)  
        
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})

    return fig
    
def label_replace(label):
    if label ==None:
        pass
        return
    str_list = label.split(' ')
    result = ''
    for i in str_list:
        if i != 'CH20P':
            i = i.replace('$','\$')
            i = i.replace('CO2','$\mathregular{CO_2}$')
            i = i.replace('H2','$\mathregular{H_2}$')
        result = result + i + ' '
    return result

def max_dict(any_dict):
    t = []
    for key in any_dict:
        if any_dict[key] != []:
            t.append(np.max(any_dict[key]))
    return max(t)

def min_dict(any_dict):
    t = []
    for key in any_dict:
        if any_dict[key] != []:
            t.append(np.min(any_dict[key]))
    return min(t)

def list_mean(any_list):
    s=0
    for i in range(len(any_list)):
        s = s+any_list[i]
    ave = s/len(any_list)
    return ave

def min_max_list(any_list):
    non_e_list = []
    for l in any_list:
        if l !=[]:
            non_e_list.extend(l)
    vmin,vmax = min(non_e_list),max(non_e_list)
    return vmin,vmax


