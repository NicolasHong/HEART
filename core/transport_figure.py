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
# Third party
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

# label_name ={'LH2S_CH40P_CH20':'LH2 via Ship','MCHS_CH40P_CH20':'MCH via Ship','CH70P_CH40P_CH20':'CH2 via Pipeline',
# 'LNH3S_CH40P_CH20':'LNH3 via Ship','LNH3S_LNH3P_LNH3':'LNH3(DU) via Ship',
# 'LH2S_LH2T_CH700':'LH2 via Ship','MCHS_CH540T_CH700':'MCH via Ship','CH70P_CH40P_CH700':'CH2 via Pipeline','LNH3S_CH540T_CH700':'LNH3 via Ship'
# }
# label_name ={'LH2S_CH40P_CH20':'LH2-SC1','MCHS_CH40P_CH20':'MCH-SC1','CH70P_CH40P_CH20':'CH2-SC1',
# 'LNH3S_CH40P_CH20':'LNH3-SC1','LNH3S_LNH3P_LNH3':'LNH3(DU)-SC1',
# 'LH2S_LH2T_CH700':'LH2-SC2','MCHS_CH540T_CH700':'MCH-SC2','CH70P_CH40P_CH700':'CH2-SC2','LNH3S_CH540T_CH700':'LNH3-SC2'
# }
# label_name ={'LH2S_CH40P_CH20':'LH2-1','MCHS_CH40P_CH20':'MCH-1','CH70P_CH40P_CH20':'CH2-1',
# 'LNH3S_CH40P_CH20':'LNH3-1','LNH3S_LNH3P_LNH3':'LNH3(DU)-1',
# 'LH2S_LH2T_CH700':'LH2-2','MCHS_CH540T_CH700':'MCH-2','CH70P_CH40P_CH700':'CH2-2','LNH3S_CH540T_CH700':'LNH3-2'
# }
label_name ={'LH2S_CH40P_CH20':'SC20-LH2S','MCHS_CH40P_CH20':'SC20-MCHS','CH70P_CH40P_CH20':'SC20-CH70P',
'LNH3S_CH40P_CH20':'SC20-LNH3S','LNH3S_LNH3P_LNH3':'SCNH3-LNH3S','CH3OHS_CH40P_CH20':'SC20-CH3OHS',
'LH2S_CH40P_CH20_2':'BSC20-LH2S','MCHS_CH40P_CH20_2':'BSC20-MCHS','CH70P_CH40P_CH20_2':'BSC20-CH70P',
'LNH3S_CH40P_CH20_2':'BSC20-LNH3S','LNH3S_LNH3P_LNH3_2':'BSCNH3-LNH3S','CH3OHS_CH40P_CH20_2':'BSC20-CH3OHS',
'LH2S_LH2T_CH700':'SC700-LH2S','MCHS_CH540T_CH700':'SC700-MCHS','CH70P_CH40P_CH700':'SC700-CH70P','LNH3S_CH540T_CH700':'SC700-LNH3S','CH3OHS_CH540T_CH700':'SC700-CH3OHS',
'LH2S_LH2T_CH700_2':'BSC700-LH2S','MCHS_CH540T_CH700_2':'BSC700-MCHS','CH70P_CH40P_CH700_2':'BSC700-CH70P','LNH3S_CH540T_CH700_2':'BSC700-LNH3S','CH3OHS_CH540T_CH700_2':'BSC700-CH3OHS',
'None':'None'}

label_short_name ={'LH2S_CH40P_CH20':'LH2','MCHS_CH40P_CH20':'MCH','CH70P_CH40P_CH20':'CH70',
'LNH3S_CH40P_CH20':'LNH3','LNH3S_LNH3P_LNH3':'LNH3(DU)','CH3OHS_CH40P_CH20':'CH3OH',
'LH2S_CH40P_CH20_2':'BLH2','MCHS_CH40P_CH20_2':'BMCH','CH70P_CH40P_CH20_2':'BCH70',
'LNH3S_CH40P_CH20_2':'BLNH3','LNH3S_LNH3P_LNH3_2':'BLNH3(DU)','CH3OHS_CH40P_CH20_2':'BCH3OH',
'LH2S_LH2T_CH700':'LH2','MCHS_CH540T_CH700':'MCH','CH70P_CH40P_CH700':'CH70','LNH3S_CH540T_CH700':'LNH3','CH3OHS_CH540T_CH700':'CH3OH',
'LH2S_LH2T_CH700_2':'BLH2','MCHS_CH540T_CH700_2':'BMCH','CH70P_CH40P_CH700_2':'BCH70','LNH3S_CH540T_CH700_2':'BLNH3','CH3OHS_CH540T_CH700_2':'BCH3OH',
'None':'None'
}
label_name_c ={'LH2S_CH40P_CH20':'LH2S','MCHS_CH40P_CH20':'MCHS','CH70P_CH40P_CH20':'CH70P',
'LNH3S_CH40P_CH20':'LNH3S','LNH3S_LNH3P_LNH3':'LNH3S','CH3OHS_CH40P_CH20':'CH3OHS',
'LH2S_LH2T_CH700':'LH2S','MCHS_CH540T_CH700':'MCHS','CH70P_CH40P_CH700':'CH70P','LNH3S_CH540T_CH700':'LNH3S','CH3OHS_CH540T_CH700':'CH3OHS',
'LH2S_LH2T_CH700_2':'BLH2S','MCHS_CH540T_CH700_2':'BMCHS','CH70P_CH40P_CH700_2':'BCH70P','LNH3S_CH540T_CH700_2':'BLNH3S','CH3OHS_CH540T_CH700_2':'BCH3OHS'
,'None':'None'}

n_abc = {'1':'a','2':'b','3':'c','4':'d','5':'e','6':'f','7':'g','8':'h','9':'i'}
# col = {'0':'C0','1':'C1','2':'C2','3':'C3','4':'C4','5':'C5','6':'C6'}
col ={'LH2':'C0','MCH':'C1','CH70':'C2','LNH3':'C3','LNH3(DU)':'C4','None':'C20','CH3OH':'C5',
'BLH2':'C6','BMCH':'C7','BCH70':'C8','BLNH3':'C9','BLNH3(DU)':'C10','BCH3OH':'C11'
}
# cm_col = {'0':cm.Blues,'1':cm.Oranges,'2':cm.Greens,'3':cm.Reds,'4':cm.Purples,'5':cm.Greys}
# cm_col = {'LH2':cm.Blues,'MCH':cm.Oranges,'CH70':cm.Greens,'LNH3':cm.Reds,'LNH3(DU)':cm.Purples,'None':cm.Greys}#:
cm_col = {'LH2':cm.Blues,'MCH':cm.Blues,'CH70':cm.Blues,'LNH3':cm.Blues,'LNH3(DU)':cm.Blues,'CH3OH':cm.Blues,'None':cm.Blues,
'BLH2':cm.Blues,'BMCH':cm.Blues,'BCH70':cm.Blues,'BLNH3':cm.Blues,'BLNH3(DU)':cm.Blues,'BCH3OH':cm.Blues
}#:
marker ={'Malaysia':'o','Indonesia':'*','Australia':'^','Australia(G)':'v','Saudi Arabia':'>',
'Singapore':'o','Thailand':'v','China':'^','Japan':'>'}

sc_s1 =['SC20-LH2S','SC20-MCHS','SC20-CH70P','SC20-LNH3S','SCNH3-LNH3S']
sc_s2 =['SC700-LH2S','SC700-MCHS','SC700-CH70P','SC700-LNH3S']

line={'LH2S_CH40P_CH20':'-','MCHS_CH40P_CH20':'-','CH70P_CH40P_CH20':'-',
'LNH3S_CH40P_CH20':'-','LNH3S_LNH3P_LNH3':'-','CH3OHS_CH40P_CH20':'-',
'LH2S_CH40P_CH20_2':'--','MCHS_CH40P_CH20_2':'--','CH70P_CH40P_CH20_2':'--',
'LNH3S_CH40P_CH20_2':'--','LNH3S_LNH3P_LNH3_2':'--','CH3OHS_CH40P_CH20_2':'--',
'LH2S_LH2T_CH700':'--','MCHS_CH540T_CH700':'--','CH70P_CH40P_CH700':'--','LNH3S_CH540T_CH700':'--','CH3OHS_CH540T_CH700':'--',
'LH2S_LH2T_CH700_2':'--','MCHS_CH540T_CH700_2':'--','CH70P_CH40P_CH700_2':'--','LNH3S_CH540T_CH700_2':'--','CH3OHS_CH540T_CH700_2':'--'
}
line_dash={'LH2S_CH40P_CH20':(2,0),'MCHS_CH40P_CH20':(2,0),'CH70P_CH40P_CH20':(2,0),
'LNH3S_CH40P_CH20':(2,0),'LNH3S_LNH3P_LNH3':(2,0),'CH3OHS_CH40P_CH20':(2,0),
'LH2S_CH40P_CH20_2':(2,2),'MCHS_CH40P_CH20_2':(2,2),'CH70P_CH40P_CH20_2':(2,2),
'LNH3S_CH40P_CH20_2':(2,2),'LNH3S_LNH3P_LNH3_2':(2,2),'CH3OHS_CH40P_CH20_2':(2,2),
'LH2S_LH2T_CH700':(2,2),'MCHS_CH540T_CH700':(2,2),'CH70P_CH40P_CH700':(2,2),'LNH3S_CH540T_CH700':(2,2),'CH3OHS_CH540T_CH700':(2,2),
'LH2S_LH2T_CH700_2':(2,2),'MCHS_CH540T_CH700_2':(2,2),'CH70P_CH40P_CH700_2':(2,2),'LNH3S_CH540T_CH700_2':(2,2),'CH3OHS_CH540T_CH700_2':(2,2)
}


def new_sensitivity(data,xlim=[],ylim=[],ylim1=[],yticks=[],xlabel='CH20P Price, $/kg H2',ylabel='Landed Cost, $/kg H2',ylabel1='Cost Share, %',fig_dpi=300,filename=None):
    fig, ax = plt.subplots(figsize=(5,3.5))
    ax1=ax.twinx()
 
    ax.plot(data.columns.tolist(),data.iloc[0],color='C0',markersize=5,linewidth =3, label='Landed Cost, $/kg')
    # ax1.plot(data.columns.tolist(),data.iloc[1],color='C1',markersize=5,linewidth =3, label='Supply Chain, %')
    ax1.plot(data.columns.tolist(),data.iloc[2],color='C2',markersize=5,linewidth =3, label='Production, %')

    ax.set(xlim=xlim,ylim=ylim)
    ax1.set(xlim=xlim,ylim=ylim1)#
    ax1.set_yticks(yticks)
    ax.set_xlabel(label_replace(xlabel),**font2)#
    ax.set_ylabel(label_replace(ylabel),**font2)#
    ax1.set_ylabel(label_replace(ylabel1),**font2)
    ax.legend(prop=font3,ncol=1,loc='upper left',bbox_to_anchor=[0,1],labelspacing=0.5,columnspacing=0.5,handlelength=1.8,handletextpad=0.5)
    ax1.legend(prop=font3,ncol=1,loc='upper right',bbox_to_anchor=[1,1],labelspacing=0.5,columnspacing=0.5,handlelength=1.8,handletextpad=0.5)
                   
    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)

    for label in ax1.get_yticklabels():
        label.set_fontproperties(ticks_font)
    fig.tight_layout()
  
    ax1.yaxis.grid(False)
    ax1.xaxis.grid(False)
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})
    return fig


def break_down_bar_2(df,title,size=(12,8)):   
    fig, ax = plt.subplots(nrows=1, ncols=1,figsize=size)#,        
    ax.set_title(title,**font2)

    item = df.index.tolist()
    column = df.columns.tolist()
    color=['C0','C1','C2','C3','C4','C5','C6','C7']
    x = range(len(item))
    a=[0 for i in range(len(item))]
    b_list=[] 
    for (index,val) in enumerate(column):
        if index < len(column):
            val_list = df[val].tolist()
            if index == 0:
                ax.bar([i for i in x], val_list, width=0.4,label=val,color=color[index]) #
            else:
                ax.bar([i for i in x], val_list, bottom = a,width=0.4,label=val,color=color[index])#
            b_list = [val_list[j]+a[j] for j in range(len(val_list))]   
        a = b_list
        b_list=[]

    # for tick in ax.get_xticklabels():
        # tick.set_rotation(90)
        
    plt.legend(loc='best',ncol=2,prop=font3)

    cost = df.values.sum(axis=1)
    ymax = np.max(cost)
    # if len(item)<=20:
    #     ax.set_xlim(-0.5,19.5) 
    # else:
    #     ax.set_xlim(-0.5,len(item)-0.5) 
    short_item = [label_short_name[i] for i in item]
    plt.xticks(x,short_item)

    ax.set_ylim(0,ymax*1.2) 

    ax.set_ylabel('\$/kg $\mathregular{H_2}$',**font2)#

    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)

    fig.tight_layout()
    plt.subplots_adjust(left=0.1,bottom=0.25,top=0.90,right=0.95,hspace=0.35,wspace=0.2)    
    return fig

def break_down_bar(df,title,size=(12,8)):   
    fig, ax = plt.subplots(nrows=1, ncols=1,figsize=size)#,        
    ax.set_title(title,**font2)

    item = df.index.tolist()
    column = df.columns.tolist()
    color=['C0','C1','C2','C3','C4','C5','C6','C7']
    x = range(len(item))
    a=[0 for i in range(len(item))]
    b_list=[] 
    for (index,val) in enumerate(column):
        if index < len(column):
            val_list = df[val].tolist()
            if index == 0:
                ax.bar([i for i in x], val_list, label=val,width=0.4,color=color[index])
            else:
                ax.bar([i for i in x], val_list, bottom = a,label=val,width=0.4,color=color[index])
            b_list = [val_list[j]+a[j] for j in range(len(val_list))]   
        a = b_list
        b_list=[]

    for tick in ax.get_xticklabels():
        tick.set_rotation(90)
        
    plt.legend(loc='best',ncol=2,prop=font3)

    cost = df.values.sum(axis=1)
    ymax = np.max(cost)
    if len(item)<=20:
        ax.set_xlim(-0.5,19.5) 
    else:
        ax.set_xlim(-0.5,len(item)-0.5) 

    plt.xticks(x,item)

    ax.set_ylim(0,ymax*1.2) 

    ax.set_ylabel(label_replace('$/kg H2'),**font2)#

    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)

    fig.tight_layout()
    plt.subplots_adjust(left=0.1,bottom=0.25,top=0.90,right=0.95,hspace=0.35,wspace=0.2)    
    return fig
    
def sensitivity(data,xlabel=None,ylabel=None,title=None,xlim=None,ylim=None,ylim_b_t=[0.1,0.1],size=(6.4,4.8),layout_l=None,fig_dpi=300,filename=None
    ,legend_col=2,legend_loc='upper left',legend_anchor=(0, 1),legend_off=False,double_y=False,coe_a=0,coe_b=0,ylabel2=None):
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
        j=0
        for i in df.index.tolist():
            ax[0,k].plot(df.columns.tolist(),df.loc[i],linestyle=line[i],dashes=line_dash[i],color=col[label_short_name[i]], linewidth =3, markersize=5,label=label_name[i])
            j = j + 1
            # x_p = (max(df.columns.tolist())-min(df.columns.tolist()))/(len(df.index.tolist())+1)*j
            # y_p = df.loc[i][int(x_p)]
            # ax[0,k].text(x_p,y_p,label_name[i],va="center",ha="right",**font3)

        ax[0,k].set(xlim=xlim,ylim=ylim)#

        xlabel =label_replace(xlabel)
        ylabel =label_replace(ylabel)

        ax[0,k].set_xlabel(xlabel,**font2)
        ax[0,k].set_ylabel(ylabel,**font2)
        if legend_off ==False:
            ax[0,k].legend(prop=font3,ncol=legend_col,loc=legend_loc,bbox_to_anchor=legend_anchor,
            labelspacing=0.5,columnspacing=0.5,handlelength=1.8,handletextpad=0.5)
        
        if title != None:
            ax[0,k].set_title(title[k],**font2)

        for label in ax[0,k].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[0,k].get_yticklabels():
            label.set_fontproperties(ticks_font)
        
        if double_y == True:
            ax_t =ax[0,k].twinx()
            temp = [coe_a*i+coe_b for i in ylim]
            ylim_t = temp
            ax_t.set(xlim=xlim,ylim=ylim_t)#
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
c_number = {'Malaysia':0.1,'Indonesia':1.1,'Australia':2.1,'Australia(G)':3.1,'Saudi Arabia':4.1,
'Singapore':0.1,'Thailand':1.1,'China':2.1,'Japan':3.1}
country_name = {'Malaysia':'M','Indonesia':'I','Australia':r'$\beta$','Australia(G)':r'$\alpha$'}
def scatter_cost(cost_dict,xlim=None,ylim_b_t=[0.1,0.1],ylim=None,figsize=(5,4),fig_dpi=300,filename=None):

    fig, ax = plt.subplots(figsize=figsize)    
    # ax.set(ylim=ylim)
    ax.set_xlabel('Country',**font2)
    ax.set_ylabel(label_replace('Landed Cost, $/kg H2'),**font2)
       
    ax.set(xlim=xlim)
    if ylim ==None:
        ymin = min(cost_dict.values())
        ymax = max(cost_dict.values())
        ymin = math.floor(ymin-ylim_b_t[0]*(ymax-ymin)) if math.ceil(ymin-ylim_b_t[0]*(ymax-ymin)) > ymin else math.ceil(ymin-ylim_b_t[0]*(ymax-ymin))
        ymax = ymax+ ylim_b_t[1]*(ymax-ymin)
        ylim = [ymin,ymax]     
    ax.set(ylim=ylim)
    # ax.set_xticks(range(5)) 

    for k in cost_dict:
        str_list = k.split('-')
        c = str_list[0]
        sc = str_list[1]
        if label_name[sc] in sc_s1:
            ax.scatter(c,cost_dict[k],color=col[label_short_name[sc]],s=0.01,marker=marker[c])
            ax.text(c_number[c]-0.1,cost_dict[k],country_name[c],va="center",ha="center",color=col[label_short_name[sc]],**font3)
            ax.text(c_number[c],cost_dict[k],label_name[sc],va="center",ha="left",color=col[label_short_name[sc]],**font5)#
        elif label_name[sc] in sc_s2:
            ax.scatter(c,cost_dict[k],color='',edgecolors=col[label_short_name[sc]],s=0.01,marker=marker[c])
            ax.text(c_number[c]-0.1,cost_dict[k],country_name[c],va="center",ha="center",color=col[label_short_name[sc]],**font3)
            ax.text(c_number[c],cost_dict[k],label_name[sc],va="center",ha="left",color=col[label_short_name[sc]],**font5)#
    
    for label in ax.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax.get_yticklabels():
        label.set_fontproperties(ticks_font)
    # ax.set_xticks(['f','Malaysia','Indonesia','Australia',''])        
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})
    return fig

def scatter_broken(carbon_a_dict,carbon_ac_dict,xlabel=None,ylabel=None,xlim=None,ylim=None,ylim_b_t=[0.1,0.1],xlims=None,ylims=None,figsize=(5,4),fig_dpi=300,filename=None):
    
    for k in list(carbon_a_dict):
        if carbon_a_dict[k]<0:
            del carbon_ac_dict[k]
            del carbon_a_dict[k]
    if ylim ==None:
        ymin = min(carbon_ac_dict.values())
        ymax = max(carbon_ac_dict.values())  
        ymin = math.floor(ymin-ylim_b_t[0]*(ymax-ymin)) if math.ceil(ymin-ylim_b_t[0]*(ymax-ymin)) > ymin else math.ceil(ymin-ylim_b_t[0]*(ymax-ymin))
        ymax = ymax+ ylim_b_t[1]*(ymax-ymin)
        ylim = [ymin,ymax]        

    if ylims ==None and xlims==None:
        fig,ax= plt.subplots(figsize=figsize) 
        ax.set(ylim=ylim)  
        if xlim !=None:
            ax.set(xlim=xlim)        
    else: 
        fig= plt.figure(figsize=figsize)
        if ylims !=None and xlims==None:
            bax = brokenaxes(ylims=ylims,despine=False,hspace=.05)   
            if xlim !=None:
                bax.set(xlim=xlim)               
        elif xlims !=None and ylims ==None:
            bax = brokenaxes(xlims=xlims,despine=False,wspace=.05)
            bax.set(ylim=ylim)     
        else:
            bax = brokenaxes(xlims=xlims,ylims=ylims,despine=False,hspace=.05,wspace=0.05)         
        ax = bax

    ax.set_xlabel(label_replace(xlabel),**font2)#
    ax.set_ylabel(label_replace(ylabel),**font2)
    # ax.vlines(0, 0, 1, colors = "black", linestyles = "--")
    # ax.hlines(0, 0, 100, colors = "black", linestyles = "--")
 
    for k in carbon_a_dict:
        str_list = k.split('-')
        c = str_list[0]
        sc = str_list[1]
        if ylims !=None and xlims==None:
            j = 1
            for section in ylims:
                if carbon_ac_dict[k]<=section[1] and carbon_ac_dict[k] >=section[0]:
                    ax.axs[-j].text(carbon_a_dict[k],carbon_ac_dict[k],country_name[c],va="center",ha="center",color=col[label_short_name[sc]],**font3)#
                j= j + 1

        if xlims !=None and ylims==None:
            j = 0
            for section in xlims:
                if carbon_a_dict[k]<=section[1] and carbon_a_dict[k] >=section[0]:
                    ax.axs[j].text(carbon_a_dict[k],carbon_ac_dict[k],country_name[c],va="center",ha="center",color=col[label_short_name[sc]],**font3)#
                j= j + 1
        # if label_name[sc] in sc_s1:
            # if carbon_a_dict[k]>0:
            # ax.scatter(carbon_a_dict[k],carbon_ac_dict[k],color=col[label_short_name[sc]],s=0.5)#,marker=marker[c]
        # elif label_name[sc] in sc_s2:
            # pass
            # if carbon_a_dict[k]>0:
            # ax.scatter(carbon_a_dict[k],carbon_ac_dict[k],color='',edgecolors=col[label_short_name[sc]],s=0.5)#,marker=marker[c]
        # print(carbon_a_dict[k],carbon_ac_dict[k])
        
    if ylims !=None or xlims!=None:
        for ax_ in ax.axs:
            for label in ax_.get_xticklabels():
                label.set_fontproperties(ticks_font)
            for label in ax_.get_yticklabels():
                label.set_fontproperties(ticks_font)
    else:
        for label in ax.get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax.get_yticklabels():
            label.set_fontproperties(ticks_font)     

    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})
    return fig


def broken_sensitivity(data,xlabel=None,ylabel=None,title=None,xlim=None,ylim=None,ylim_b_t=[0.1,0.1],size=(6.4,4.8),
    layout_l=None,fig_dpi=300,filename=None,legend_col=2,legend_loc='best',legend_anchor=(1, 1),ylims=((50, 75), (94, 104.9))):
    (m,n)=size
    fig= plt.figure(figsize=(m,n))

    if xlim ==None:
        xmin = np.min(data.columns)
        xmax = np.max(data.columns)
        xlim = [xmin,xmax]
    if ylim ==None:
        ymin = np.min(data.values)
        ymax = np.max(data.values) 
        ymin = math.floor(ymin-ymin-ylim_b_t[0]*(ymax-ymin)) if math.ceil(ymin-ymin-ylim_b_t[0]*(ymax-ymin)) > ymin else math.ceil(ymin-ymin-ylim_b_t[0]*(ymax-ymin))
        ymax = ymax+ymin-ylim_b_t[1]*(ymax-ymin)
        ylim = [ymin,ymax]    
 
    bax = brokenaxes(ylims=ylims,despine=False,hspace=.05)
    
    for i in data.index.tolist():
        bax.plot(data.columns.tolist(),data.loc[i],linestyle=line[i],dashes=line_dash[i],linewidth =3, markersize=5,color=col[label_short_name[i]],label=label_name[i])
        
    bax.set(xlim=xlim)#,ylim=ylim
    xlabel =label_replace(xlabel)
    ylabel =label_replace(ylabel)

    bax.set_xlabel(xlabel,**font2)
    bax.set_ylabel(ylabel,**font2)
    bax.legend(prop=font3,ncol=legend_col,loc=legend_loc,bbox_to_anchor=legend_anchor,
    labelspacing=0.5,columnspacing=0.5,handlelength=1.8,handletextpad=0.5)#
    if title != None:
        bax.set_title(title,**font2)
    for ax in bax.axs:
        for label in ax.get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax.get_yticklabels():
            label.set_fontproperties(ticks_font)
                
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})
    return fig


def contourf_3d(x,y,dict_data,limit=None,opp=False,xlabel=None,ylabel=None,zlabel = None,minc = None,maxc = None,title=None, 
    size = (3,3),ncols=4,layout_l=[0.1,0.9,0.18,0.9,0.2,0.2],result_p=False,fig_dpi=300,filename = None):
    xlabel =label_replace(xlabel)
    ylabel =label_replace(ylabel)

    number = len(dict_data)    
    (m,n)=size

    ncols = ncols
    nrows = number//ncols
    if number//ncols ==0 or (number%ncols !=0):
        nrows = nrows+1
    
    if minc == None:
        minc = min([np.min(dict_data[i]) for i in dict_data])
    if maxc == None:
        maxc = max([np.max(dict_data[i]) for i in dict_data])

    fig, ax = plt.subplots(nrows=nrows, ncols=ncols, figsize=(m*ncols, n*nrows),squeeze=False)
    norm = mpl.colors.Normalize(vmin=minc, vmax=maxc)
    for i in range(ncols*nrows):
        if i>=number:
            ax[i//ncols,i%ncols].get_xaxis().set_visible(False)
            ax[i//ncols,i%ncols].yaxis.set_visible(False)
        
    i = 0
    for k in dict_data:
        # xx = x[dict_data[k]>limit]
        # yy = y[dict_data[k]>limit]
        # z = dict_data[k][dict_data[k]>limit]
        # (m,)=z.shape
        # z=z.reshape(1,m)
        # xx=xx.reshape(1,m)
        # yy=yy.reshape(1,m)

        # ax[0,i].scatter(xx, yy, c=z, alpha=0.9,cmap=cm.PuBu,norm=norm)#x, y, dict_data[k]
        # ax[0,i].set_title('('+n_abc[str(i+1)]+') '+label_name[k],**font2)
        # ax[0,i].grid(False)
        # xmin,xmax=np.min(xx),np.max(xx)
        # ymin,ymax=np.min(yy),np.max(yy)
        # ax[0,i].set(xlim=[xmin,xmax],ylim=[ymin,ymax])
        # axx = ax[i//ncols,i%ncols].twiny()
        
        result = ''
        if result_p == True:
            result = result+ ' ({}%~{}%)'.format(str(int(np.min(dict_data[k]))),str(int(np.max(dict_data[k]))))         
        else:
            result = result+ ' ({}~{})'.format(str(np.min(dict_data[k]).round(1)),str(np.max(dict_data[k]).round(1))) 
        ax[i//ncols,i%ncols].contourf(x, y, dict_data[k], alpha=0.9,cmap=cm.PuBu,norm=norm)#cm.Greys cm.Blues,cm.Oranges,cm.Greens,cm.Reds,cm.Purples,cm.Greys
        ax[i//ncols,i%ncols].set_title(label_name[k]+result,**font4) #'('+n_abc[str(i+1)]+') '+
        ax[i//ncols,i%ncols].grid(False)        
        
        # mx,my = compare_data_limit(x,y,dict_data[k],limit=limit[k] if limit != None else None,opp=opp)
        # ax[i//ncols,i%ncols].scatter(mx,my,s=1, c='black',alpha=0.5)
        # ax[i//ncols,i%ncols].text(np.max(x)/2,0.95*np.max(y),result,va="top",ha="center",**font4)#color='gray',
        
        plt.rcParams['font.sans-serif'] = 'Cambria'
        contour = ax[i//ncols,i%ncols].contour(x, y, dict_data[k],colors='lightgray')
        ax[i//ncols,i%ncols].clabel(contour,colors='black',fontsize=10,fmt='%.2f' if result_p==False else '%.0f')#

        if i%ncols ==0:
            ax[i//ncols,i%ncols].set_ylabel(ylabel,**font2) 

        for label in ax[i//ncols,i%ncols].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[i//ncols,i%ncols].get_yticklabels():
            label.set_fontproperties(ticks_font)
        
        i+=1

    y_position = np.min(y) - 0.15*(np.max(y)-np.min(y))
    x_position = np.min(x) + 0.5*(np.max(x)-np.min(x)) 
    m_i = ncols//2
    if ncols%2 == 1:
        m_i = m_i
        ax[nrows-1,m_i].text(x_position,y_position,xlabel,va="top",ha="center",**font2)
    if ncols%2 == 0:
        m_i = m_i-1
        ax[nrows-1,m_i].text(np.max(x),y_position,xlabel,va="top",ha="center",**font2)        
    
    # le,ri,bo,to,hs,ws = layout_l 
    # plt.subplots_adjust(left=0.10,right=0.90,bottom=0.18,top=0.90,hspace=0.4,wspace=0.2)
    le,ri,bo,to,hs,ws = layout_l
    plt.subplots_adjust(left=le,right=ri,bottom=bo,top=to,hspace=hs,wspace=ws)

    #l,b,w,h
    l = ri+0.015
    b = bo
    w = 0.015
    h = to - bo
    cbar_ax = fig.add_axes([l,b,w,h]) 
    #for colarbar display
    fig2, ax2 = plt.subplots(nrows=1, ncols=1, figsize=(1, 1))

    # all_data = np.random.randint(math.floor(minc),math.ceil(maxc)+1,size = (100,100)) # math.ceil(maxc) is not included
    # all_data = minc+(maxc-minc)*np.random.randint(0,101,size = (50,50))/100
    all_data = math.floor(minc)+(math.ceil(maxc)-math.floor(minc))*np.random.randint(0,101,size = (50,50))/100
    cs = ax2.contourf(all_data,alpha=0.9,cmap=cm.PuBu,extend='neither',norm=norm)#,levels=np.linspace(-20,100,9)
    ########,
    cbar1 = fig.colorbar(cs,cax=cbar_ax,orientation='vertical') #horizontal  cax=position,
    # cbar1.set_ticks([-20,-5,10,25,40,55,70,85,100])
    # cbar1.set_ticks([-15,0,15,30,45,60,75,90])

    zlabel =label_replace(zlabel)
    cbar_ax.set_ylabel(zlabel,**font4)

    for l in cbar1.ax.yaxis.get_ticklabels():
        l.set_fontproperties(ticks_font)

    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})

    return fig 

def compare_data_limit(x,y,data,limit,opp=False):
    if limit == None:
        limit = np.max(data)
    (m,n)=x.shape
    x=x.reshape(1,m*n)
    y=y.reshape(1,m*n)
    data= data.reshape(1,m*n)
    mx = []
    my = []       
    k=n
    while k < n*(m-1):
        if opp == False:
            if (k%n!=0) and (k%n!=n-1) and (data[0,k-n]<=limit) and(data[0,k+n]>=limit): 
                if data[0,k]<=limit:
                    mx.append((x[0,k]+x[0,k+n])/2)
                    my.append((y[0,k]+y[0,k+n])/2)
                else:
                    mx.append((x[0,k]+x[0,k-n])/2)
                    my.append((y[0,k]+y[0,k-n])/2)       
            if (k%n!=0) and (k%n!=n-1) and (data[0,k-1]<=limit) and(data[0,k+1]>=limit): 
                if data[0,k]<=limit:
                    mx.append((x[0,k]+x[0,k+1])/2)
                    my.append((y[0,k]+y[0,k+1])/2)
                else:
                    mx.append((x[0,k]+x[0,k-1])/2)
                    my.append((y[0,k]+y[0,k-1])/2)       
        else:
            if (k%n!=0) and (k%n!=n-1) and (data[0,k-n]>=limit) and(data[0,k+n]<=limit): 
                if data[0,k]>=limit:
                    mx.append((x[0,k]+x[0,k+n])/2)
                    my.append((y[0,k]+y[0,k+n])/2)
                else:
                    mx.append((x[0,k]+x[0,k-n])/2)
                    my.append((y[0,k]+y[0,k-n])/2)       
            if (k%n!=0) and (k%n!=n-1) and (data[0,k-1]>=limit) and(data[0,k+1]<=limit): 
                if data[0,k]>=limit:
                    mx.append((x[0,k]+x[0,k+1])/2)
                    my.append((y[0,k]+y[0,k+1])/2)
                else:
                    mx.append((x[0,k]+x[0,k-1])/2)
                    my.append((y[0,k]+y[0,k-1])/2)                                  
        k = k + 1 
    return mx,my            

def contourf_3d_compare(x,y,data,limit=None,opp=False,xlabel=None,ylabel=None,zlabel=None,minc=None,maxc=None,
    title=None,suptitle=None,size=(3,3),layout_l=[0.1,0.85,0.18,0.9,0.2,0.2],fig_dpi=300,filename=None):
    
    xlabel,ylabel,zlabel = label_replace(xlabel),label_replace(ylabel),label_replace(zlabel)
    (m,n)=size
    
    fig, ax = plt.subplots(nrows=1, ncols=len(data), figsize=(m*len(data), n),squeeze=False)    
    
    x_num,y_num,c_num,maxc,mx,my ={},{},{},{},{},{}
    sc = {}

    for k in data:
        dict_data = data[k]
        x_num[k],y_num[k],c_num[k],maxc[k],mx[k],my[k] = compare_data(x,y,dict_data,limit=limit[k] if limit != None else None,opp=opp)

    if minc == None or maxc == None:
        c_list = []
        for key in c_num:
            for key2 in c_num[key]:
                c_list.extend(c_num[key][key2])
        minc = min(c_list)
        maxc = max(c_list)

    i = 0
    for k in data:
        # dict_data = data[k]
        # title = ''
        # for key in dict_data:
        #     if title == '':
        #         title = label_short_name[key]
        #     else:
        #         title = title + '/' + label_short_name[key]   
        title =  k #label_replace(k)  #'('+n_abc[str(i+1)]+') '+ 
        sc[k] = scatter_compare(ax[0,i],x_num[k],y_num[k],c_num[k],mx[k],my[k],vmin=minc,vmax=maxc,title = title)
        total = [len(c_num[k][key]) for key in c_num[k]]
        for key in c_num[k]:
                if c_num[k][key] != []:
                    x_p = list_mean(x_num[k][key])
                    y_p = list_mean(y_num[k][key])
                    if len(c_num[k][key])/sum(total) >= 0.5:
                        ax[0,i].text(x_p,y_p,label_name[key],va="center",ha="center",**font4)#label_name[key].replace('-','-\n') label_name_c[key]
                    else:
                        ax[0,i].text(x_p,y_p,label_name[key].replace('-','-\n'),va="center",ha="center",**font4)
        if i ==0:
            ax[0,i].set_ylabel(ylabel,**font2)
        i = i + 1

    y_position = np.min(y) - 0.2*(np.max(y)-np.min(y))
    x_position = np.min(x) + 0.5*(np.max(x)-np.min(x)) 
    m_i = len(data)//2
    if len(data)%2 == 1:
        ax[0,m_i].text(x_position,y_position,xlabel,va="top",ha="center",**font2)
    if len(data)%2 == 0:
        m_i = m_i -1 
        ax[0,m_i].text(np.max(x),y_position,xlabel,va="top",ha="center",**font2)        

    for i in range(len(data)):
        for label in ax[0,i].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[0,i].get_yticklabels():
            label.set_fontproperties(ticks_font)

    le,ri,bo,to,hs,ws = layout_l
    plt.subplots_adjust(left=le,right=ri,bottom=bo,top=to,hspace=hs,wspace=ws)

    l = ri + 0.01
    b = bo
    w = 0.01
    h= to - bo
    lbwh = {}
    for i in range(5):
        temp = [l,b,w,h]
        lbwh[i] = temp
        l = l + 0.01

    cbar_ax={}
    cbar ={}    
    a= 0
    last_sc = sc[list(sc.keys())[-1]]
    # for key in last_sc.keys():
    #     if key != 'None':
    #         cbar_ax[key] = fig.add_axes(lbwh[a])
    #         a= a+1
    #         cbar[key] = fig.colorbar(last_sc[key],cax=cbar_ax[key],orientation='vertical')#horizontal  cax=position,
    #         for l in cbar[key].ax.yaxis.get_ticklabels():
    #             l.set_fontproperties(ticks_font)        
    #         if key != list(last_sc.keys())[-2]:  #-2 because -1 is 'None'
    #             cbar[key].set_ticks([])
    # cbar_ax[list(last_sc.keys())[-2]].set_ylabel(zlabel,**font4) #last one
    
    #if all in same color, one is enough
    cbar_ax = fig.add_axes(lbwh[0])
    cbar = fig.colorbar(last_sc[list(last_sc.keys())[0]],cax=cbar_ax,orientation='vertical')#horizontal  cax=position,
    for l in cbar.ax.yaxis.get_ticklabels():
        l.set_fontproperties(ticks_font)       
    cbar_ax.set_ylabel(zlabel,**font4) 

    plt.suptitle(suptitle,**font1)

    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})
        
    return fig

def compare_data(x,y,dict_data,limit,opp=False):
    if limit == None:
        limit = max_dict(dict_data)
    (m,n)=x.shape
    x=x.reshape(1,m*n)
    y=y.reshape(1,m*n)

    z_num = {}
    x_num = {}
    y_num = {}
    c_num = {}
    # a = 0        # a=a+1
    for key in dict_data:
        z_num[key] = dict_data[key].reshape(1,m*n)
        x_num[key] = []
        y_num[key] = [] 
        c_num[key] = []
    x_num['None'] = []
    y_num['None'] = [] 
    c_num['None'] = []        
    color = []
    mx = []
    my = []       
    if opp ==False:
        for i in range(m*n):
            for a in z_num:
                if z_num[a][0,i] < min([z_num[b][0,i] for b in list(set(list(z_num.keys())).difference(set([a]))) ]):
                    if z_num[a][0,i] <= limit:# and  z_num[a][0,i]>0
                        color.append(col[ label_short_name[a] ])
                        ind = min([z_num[b][0,i]-z_num[a][0,i] for b in list(set(list(z_num.keys())).difference(set([a]))) ])
                        x_num[a].append(x[0,i])
                        y_num[a].append(y[0,i])
                        c_num[a].append(ind)
                    else:
                        color.append('C5')
                        ind = 0
                        x_num['None'].append(x[0,i])
                        y_num['None'].append(y[0,i])
                        c_num['None'].append(ind)
    else:
        for i in range(m*n):
            for a in z_num:
                if z_num[a][0,i] > max([z_num[b][0,i] for b in list(set(list(z_num.keys())).difference(set([a]))) ]):
                    if z_num[a][0,i] >= limit:
                        color.append(col[ label_short_name[a] ])
                        ind = min(z_num[a][0,i]-[z_num[b][0,i] for b in list(set(list(z_num.keys())).difference(set([a]))) ])
                        x_num[a].append(x[0,i])
                        y_num[a].append(y[0,i])
                        c_num[a].append(ind)
                    else:
                        color.append('C5')
                        ind = 0
                        x_num['None'].append(x[0,i])
                        y_num['None'].append(y[0,i])
                        c_num['None'].append(ind)        

    k=n
    while k < n*(m-1):
        if (k%n!=0) and (k%n!=n-1) and (color[k-n] != color[k+n]): 
            if color[k-n]==color[k]:
                mx.append((x[0,k]+x[0,k+n])/2)
                my.append((y[0,k]+y[0,k+n])/2)
            else:
                mx.append((x[0,k]+x[0,k-n])/2)
                my.append((y[0,k]+y[0,k-n])/2)       
        if (k%n!=0) and (k%n!=n-1) and (color[k-1] != color[k+1]): 
            if color[k-1]==color[k]:
                mx.append((x[0,k]+x[0,k+1])/2)
                my.append((y[0,k]+y[0,k+1])/2)
            else:
                mx.append((x[0,k]+x[0,k-1])/2)
                my.append((y[0,k]+y[0,k-1])/2)                       
        k = k + 1
    
    max_list = []
    for a in c_num:
        t = max(c_num[a]) if c_num[a]!=[] else 0
        max_list.append(t)
    maxc = max(max_list)

    return x_num,y_num,c_num,maxc,mx,my            

def scatter_compare(ax,x_num,y_num,c_num,mx,my,vmin=None,vmax=None,title=None):
    
    if vmin == None or vmax == None:
        c_list = []
        for key in c_num:
            c_list.extend(c_num[key])
        vmin = min(c_list)
        vmax = max(c_list)

    norm = mpl.colors.Normalize(vmin=vmin,vmax=vmax)
    sc = {}
    for key in x_num:
        sc[key] = ax.scatter(x_num[key],y_num[key],c=c_num[key], cmap=cm_col[label_short_name[key]],norm=norm) #vmin=vmin,vmax=vmax These information has been included in norm
    ax.scatter(mx,my,s=0.2, c='gray',alpha=0.5)

    ax.set_title(title,**font4)
    xmin,xmax=min_max_list([x_num[key] for key in x_num])
    ymin,ymax=min_max_list([y_num[key] for key in y_num])

    ax.set(xlim=[xmin,xmax],ylim=[ymin,ymax])

    return sc


def contourf_3d_compare2(x,y,data,limit,opp=False,xlabel=None,xlabel2=None,ylabel=None,zlabel=None,minc=None,maxc=None,
    title=None,suptitle=None,size=(3,3),layout_l=[0.1,0.85,0.18,0.9,0.2,0.2],fig_dpi=300,filename=None,country='XXX'):
    # xlabel = label_replace(xlabel)
    xlabel2,ylabel,zlabel =label_replace(xlabel2),label_replace(ylabel),label_replace(zlabel)
    (m,n)=size
    
    fig, ax = plt.subplots(nrows=1, ncols=len(data), figsize=(m*len(data), n),squeeze=False)    
    
    x_num,y_num,c_num,maxc,mx,my ={},{},{},{},{},{}
    sc = {}

    for k in data:
        x_num[k],y_num[k],c_num[k],maxc[k],mx[k],my[k] = compare_data(x[k],y[k],data[k],limit=limit[k],opp=opp)

    if minc == None or maxc == None:
        c_list = []
        for key in c_num:
            for key2 in c_num[key]:
                c_list.extend(c_num[key][key2])
        minc = min(c_list)
        maxc = max(c_list)

    i = 0
    for k in data:
        # dict_data = data[k]
        # title = ''
        # for key in dict_data:
        #     if title == '':
        #         title = label_short_name[key]
        #     else:
        #         title = title + '/' + label_short_name[key]   
        title =  k.replace('_','') #'('+n_abc[str(i+1)]+') ' +
        sc[k] = scatter_compare(ax[0,i],x_num[k],y_num[k],c_num[k],mx[k],my[k],vmin=minc,vmax=maxc,title = title)

        total = [len(c_num[k][key]) for key in c_num[k]]
        maxx = max_dict(x_num[k]) - min_dict(x_num[k])
        for key in c_num[k]:
                if c_num[k][key] != []:
                    x_p = list_mean(x_num[k][key])
                    y_p = list_mean(y_num[k][key])
                    if len(c_num[k][key])/sum(total) >= 0.4 or np.max(x_num[k][key])-np.min(x_num[k][key]) >= 0.5*maxx:
                        ax[0,i].text(x_p,y_p,label_name[key],va="center",ha="center",**font4)
                    else:
                        ax[0,i].text(x_p,y_p,label_name[key].replace('-','-\n'),va="center",ha="center",**font4)
        if i ==0:
            ax[0,i].set_ylabel(ylabel,**font2)
        i = i + 1
    x_key = list(x.keys())
    y_key = list(y.keys())

    y_position1 = np.min(y[y_key[0]]) - 0.15*(np.max(y[y_key[0]])-np.min(y[y_key[0]]))
    y_position2 = np.min(y[y_key[2]]) - 0.15*(np.max(y[y_key[2]])-np.min(y[y_key[2]]))
    
    ax[0,0].text(np.max(x[x_key[0]]),y_position1,xlabel,va="top",ha="center",**font2)        
    ax[0,2].text(np.max(x[x_key[2]]),y_position2,xlabel2,va="top",ha="center",**font2)        

    if country=='Singapore':
        ax[0,2].plot(0.97,3.5,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,2].plot(1.04,7,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,2].text(0.97,3.5,'Australia',va="top",ha="left",**font3)
        ax[0,2].text(1.04,7,'Saudi Arabia',va="top",ha="left",**font3)
        ax[0,3].plot(0.96,0.45,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,3].plot(0.71,0.95,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,3].text(0.96,0.45,'Malaysia',va="top",ha="left",**font3)
        ax[0,3].text(0.71,0.95,'Indoneisa',va="top",ha="left",**font3)
    if country=='Malaysia':
        ax[0,2].plot(0.96,2.5,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,2].plot(1.33,5,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,2].text(0.96,2.5,'China',va="bottom",ha="left",**font3)
        ax[0,2].text(1.33,5,'Japan',va="bottom",ha="right",**font3)
        ax[0,3].plot(1.20,0.45,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,3].plot(1.20,1.2,linewidth =3, markersize=5,marker='D',color='C7')#
        ax[0,3].text(1.20,0.45,'Singapore',va="bottom",ha="left",**font3)
        ax[0,3].text(1.20,1.2,'Thailand',va="bottom",ha="left",**font3)

    for i in range(len(data)):
        for label in ax[0,i].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[0,i].get_yticklabels():
            label.set_fontproperties(ticks_font)

    le,ri,bo,to,hs,ws = layout_l
    plt.subplots_adjust(left=le,right=ri,bottom=bo,top=to,hspace=hs,wspace=ws)

    l = ri + 0.01
    b = bo
    w = 0.01
    h= to - bo
    lbwh = {}
    for i in range(5):
        temp = [l,b,w,h]
        lbwh[i] = temp
        l = l + 0.01

    cbar_ax={}
    cbar ={}    
    a= 0
    last_sc = sc[list(sc.keys())[-1]]
    # for key in last_sc.keys():
    #     if key != 'None':
    #         cbar_ax[key] = fig.add_axes(lbwh[a])
    #         a= a+1
    #         cbar[key] = fig.colorbar(last_sc[key],cax=cbar_ax[key],orientation='vertical')#horizontal  cax=position,
    #         for l in cbar[key].ax.yaxis.get_ticklabels():
    #             l.set_fontproperties(ticks_font)        
    #         if key != list(last_sc.keys())[-2]:  #-2 because -1 is 'None'
    #             cbar[key].set_ticks([])
    # cbar_ax[list(last_sc.keys())[-2]].set_ylabel(zlabel,**font4) #last one
    cbar_ax = fig.add_axes(lbwh[0])
    cbar = fig.colorbar(last_sc[list(last_sc.keys())[0]],cax=cbar_ax,orientation='vertical')#horizontal  cax=position,
    for l in cbar.ax.yaxis.get_ticklabels():
        l.set_fontproperties(ticks_font)       
    cbar_ax.set_ylabel(zlabel,**font4) 

    plt.suptitle(suptitle,**font1)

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

def histogram(data,data0,xlabel=None,ylabel=None,title=None,bins=20,ncols=3,size=(6.4,4.8),layout_l=None,fig_dpi=300,filename=None):
    xlabel =label_replace(xlabel)
    ylabel =label_replace(ylabel)
    number = len(data)
    (m,n)=size

    ncols = ncols
    nrows = number//ncols
    if number//ncols ==0 or (number%ncols !=0):
        nrows = nrows+1

    fig, ax = plt.subplots(nrows=nrows, ncols=ncols, figsize=(m*ncols,n*nrows),squeeze=False)
 
    i = 0
    for key in data:
        # sns.distplot(data[key],ax=ax[i//ncols,i%ncols],color=col[label_short_name[key]])
        p, _, _ = ax[i//ncols,i%ncols].hist(data[key], bins=bins, color=col[label_short_name[key]],weights=[1./len(data[key])]*len(data[key]))#,density=True,cumulative=True

        # pd_s = pd.Series(data[key])
        # pd_s.plot.kde(ax=ax[i//ncols,i%ncols])
        # pd_s.plot.hist(ax=ax[i//ncols,i%ncols],weights=[1./len(data[key])]*len(data[key]))
        mean = np.mean(data[key]).round(2)
        var = np.var(data[key]).round(2)
        std = np.std(data[key],ddof=1).round(2)

        ax[i//ncols,i%ncols].vlines(mean, 0, p.max(), colors = "black", linestyles = "-.",label='Mean')
        ax[i//ncols,i%ncols].vlines(data0[key], 0, p.max(), colors = "blue", linestyles = "-",label='Reference')

        if i%ncols == 0:
            ax[i//ncols,i%ncols].set_ylabel(ylabel,**font2)
        if i//ncols == nrows - 1:
            ax[i//ncols,i%ncols].set_xlabel(xlabel,**font2)

        haha = ': '+ r'$\mu=$'+ str(mean) +', '+ r'$\sigma=$'+ str(std)
        ax[i//ncols,i%ncols].set_title(label_name[key] + haha,**font2)

        # ax[i//ncols,i%ncols].yaxis.set_major_formatter(FuncFormatter(lambda y, p: str(int(100 * y)) + '%'))
        ax[i//ncols,i%ncols].xaxis.set_major_formatter(mpl.ticker.StrMethodFormatter('{x:,.1f}'))

        for label in ax[i//ncols,i%ncols].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[i//ncols,i%ncols].get_yticklabels():
            label.set_fontproperties(ticks_font)
            
        ax[i//ncols,i%ncols].legend(loc='best',ncol=1,prop=font3)
        i = i + 1

    if layout_l == None:
        fig.tight_layout()
    else:
        le,ri,bo,to,hs,ws = layout_l  #[0.15,0.95,0.06,0.90,0.4,0.2]
        plt.subplots_adjust(left=le,bottom=bo,top=to,right=ri,hspace=hs,wspace=ws)  
    
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})

    return fig


def rand_histogram(data,xlabel=None,ylabel=None,title=None,bins=20,size=(6.4,4.8),layout_l=None,fig_dpi=300,filename=None):
    number = len(data)
    row = number//3 + 1 
    (m,n)=size
    fig, ax = plt.subplots(nrows=row, ncols=3, figsize=(m*row,n*3),squeeze=False)
 
    i = 0
    for key in data:
        mean = np.mean(data[key])
        # ax[i//3,i%3].plot(np.arange(0,len(data[key])),data[key])
        ax[i//3,i%3].hist(data[key], bins=bins,weights=[1./len(data[key])]*len(data[key]))#,density=True,cumulative=True

        xlabel =label_replace(xlabel)
        ylabel =label_replace(ylabel)
        ax[i//3,i%3].set_xlabel(xlabel,**font2)
        ax[i//3,i%3].set_ylabel(ylabel,**font2)
        if title != None:
            ax[i//3,i%3].set_title(label_short_name[title[i]],**font2)
        i = i + 1

    for i in range(row*3):
        for label in ax[i//3,i%3].get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax[i//3,i%3].get_yticklabels():
            label.set_fontproperties(ticks_font)

    if layout_l == None:
        fig.tight_layout()
    else:
        le,ri,bo,to,hs,ws = layout_l  #[0.15,0.95,0.06,0.90,0.4,0.2]
        plt.subplots_adjust(left=le,bottom=bo,top=to,right=ri,hspace=hs,wspace=ws)  
    
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})

    return fig



