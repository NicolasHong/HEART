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
from pyecharts.charts import Map
from pyecharts import options as opts
# from pyecharts.render import make_snapshot
# from snapshot_selenium import snapshot

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local 
from core import transport 

sns.set_style('whitegrid') 

plt.rcParams['image.interpolation'] = 'nearest' 
plt.rcParams['image.cmap'] = 'gray'
plt.rcParams['savefig.dpi'] = 100 
plt.rcParams['figure.dpi'] = 100 

plt.rcParams['font.sans-serif'] = ['Cambria']  # 黑体
plt.rcParams['axes.unicode_minus'] = False    # 解决无法显示符号的问题
sns.set(font='Cambria', font_scale=1.5)        # 解决Seaborn中文显示问题  'SimHei'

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
    ,fig_dpi=300,legend_col=1,legend_loc='upper left',legend_anchor=(0, 1),legend_off=False,double_y=False,coe_a=0,coe_b=0,ylabel2=None,hidden = "False"):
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
        xlim = {}
        for k in range(number):
            xmin=np.min(data[k].columns)
            xmax=np.max(data[k].columns)
            xlim[k] = [xmin,xmax]
 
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
            ax[0,k].plot(df.columns.tolist(),df.loc[i],linewidth =3, marker=marker[m],markersize=5,label=i)#,label='_nolegend_'   [item%24 for item in df.columns.tolist()]
            m=m+1
        ax[0,k].set(xlim=xlim[k],ylim=ylim)#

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
            ax_t.set(xlim=xlim[k],ylim=ylim_t)
            ax_t.set_ylabel(ylabel2,**font2)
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
    
    if hidden == "True":
        plt.close()
    # return fig

def label_replace(label):
    if label ==None:
        pass
        return
    str_list = label.split(' ')
    result = ''
    for i in str_list:
        if i != 'CH20P' and i != 'CH20' and "LH2T" not in i and "LH2S" not in i and "CH20" not in i:
            i = i.replace('$','\$')
            i = i.replace('CO2','$\mathregular{CO_2}$')
            i = i.replace('H2','$\mathregular{H_2}$')
        result = result + i + ' '
    return result


PROVINCE_NAMES = {
    '河北': '河北省',
    '山西': '山西省',
    '黑龙江': '黑龙江省',
    '吉林': '吉林省',
    '辽宁': '辽宁省',
    '江苏': '江苏省',
    '浙江': '浙江省',
    '安徽': '安徽省',
    '福建': '福建省',
    '江西': '江西省',
    '山东': '山东省',
    '河南': '河南省',
    '湖北': '湖北省',
    '湖南': '湖南省',
    '广东': '广东省',
    '海南': '海南省',
    '四川': '四川省',
    '贵州': '贵州省',
    '云南': '云南省',
    '陕西': '陕西省',
    '甘肃': '甘肃省',
    '青海': '青海省',
    '台湾': '台湾省',
    '内蒙古': '内蒙古自治区',
    '广西': '广西壮族自治区',
    '西藏': '西藏自治区',
    '宁夏': '宁夏回族自治区',
    '新疆': '新疆维吾尔自治区',
    '北京': '北京市',
    '上海': '上海市',
    '天津': '天津市',
    '重庆': '重庆市',
    '香港': '香港特别行政区',
    '澳门': '澳门特别行政区',
}


def replace_province(data):
    return {PROVINCE_NAMES.get(name, name): value for name, value in data.items()}


def H2_map(data_dict, title, r=1, height="600px", width="800px", *, r_min=None, r_max=None, label=True):
    data_dict = replace_province(data_dict)
    values = [[i, round(data_dict[i],r)] for i in data_dict.keys()]
    if r_min in (None, 'None'):
        r_min = round(min(list(data_dict.values())),r)
    if r_max in (None, 'None'):
        r_max = round(max(list(data_dict.values())),r)
    map = Map(init_opts=opts.InitOpts(height=height, width=width))
    map.add("", values,is_map_symbol_show=False)     #,name_map=name_tran
    map.set_global_opts(visualmap_opts=opts.VisualMapOpts(max_=r_max, min_=r_min,is_piecewise=True,textstyle_opts=opts.TextStyleOpts(font_size=12,font_family='Cambria')),
                            legend_opts=opts.LegendOpts(is_show=False),
                            title_opts=opts.TitleOpts(title=title,title_textstyle_opts=opts.TextStyleOpts(color='Black',font_size=24,font_family='Cambria',font_weight='bold')))
    if label:
        map.set_series_opts(label_opts=opts.LabelOpts(is_show=True, color="black",font_size=12,font_family='Cambria'))
    else:
        map.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    # map.render(path="LCOH_Map_Max.html")
    # map.render_notebook()

    return map

def H2_map_province(province, data_dict, title, r=1, label=True, height="600px", width="800px", *, r_min=None, r_max=None):
    values = [[i, round(data_dict[i],r)] for i in data_dict.keys()]
    if r_min in (None, 'None'):
        r_min = round(min(list(data_dict.values())),r)
    if r_max in (None, 'None'):
        r_max = round(max(list(data_dict.values())),r)
    map = Map(init_opts=opts.InitOpts(height=height, width=width))
    map.add("",values,province,is_map_symbol_show=False)
    map.set_global_opts(visualmap_opts=opts.VisualMapOpts(max_=r_max, min_=r_min,is_piecewise=True,textstyle_opts=opts.TextStyleOpts(font_size=12,font_family='Cambria')),
                            legend_opts=opts.LegendOpts(is_show=False),
                            title_opts=opts.TitleOpts(title=title,title_textstyle_opts=opts.TextStyleOpts(color='Black',font_size=24,font_family='Cambria',font_weight='bold')))
    if label:
        map.set_series_opts(label_opts=opts.LabelOpts(is_show=True, color="black",font_size=12,font_family='Cambria'))
    else:
        map.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    # map.render(path="LCOH_Map_Max.html")
    # map.render_notebook()
    return map

def H2_heatmap(data,mask,xlabel,ylabel,title,hidden=False,filename=None,fig_dpi=300):
    fig, ax = plt.subplots(figsize=(10,10),squeeze=False)
    sns.heatmap(data,xticklabels=xlabel,yticklabels=ylabel,cmap='RdYlGn',annot =True,fmt='g',mask=mask,
        linewidth=1,linecolor='white',cbar=True,cbar_kws={"shrink":0.5,'extend':'both',},square =True,
        annot_kws={'color':'black','size':10,'family':'Cambria','style':None,'weight':10}
        ) # center=0, annot=True   cmap=sns.diverging_palette(20, 220, n=200)  center=np.average(data),
    plt.title(label_replace(title), **font2)
    plt.xticks(**font3)
    plt.yticks(**font3)
    
    if hidden == "True":
        plt.close()
    
    if filename != None:
        fig.savefig(filename,dpi=fig_dpi,bbox_inches='tight',pil_kwargs={"compression":'tiff_lzw'})

hatch = ['+',"\\","/","x",'--','o','O','|','-']
color = {'GRID':'C0','PV':'C1','WT':'C2','BT':'C3','WE':'C4','BTC':'C5','HS':'C6','HC':'C7','LCOH':'C0','CEOH':'C1','LCOE':'C2'}

def plot_bar(data_list,title,xlabel,ylabel,size=(30, 4),ymf='None'):
    number = len(data_list)
    (m,n)=size
    fig, ax = plt.subplots(nrows=number, ncols=1, figsize=(m,n*number)) #,squeeze=False

    for k in range(number):     
        data_df = data_list[k]
        ax_c = ax[k]
        item_list =  data_df.index.tolist()
        column =  data_df.columns.tolist()

        n=0
        for (index,val) in enumerate(column):
            data = np.array(data_df[val])
            if n !=0:
                ax_c.bar(data_df.index, data, bottom = p_data, label=val,width=0.3,hatch=hatch[n],color=color[val])
                p_data = p_data + data
            else:

                ax_c.bar(data_df.index, data, label=val,width=0.3,hatch=hatch[n],color=color[val])
                p_data = data
            n=n+1

        ax_c.set(xlim=[-0.5,len(data_df.index)]) #,ylim=[0,1]
        ax_c.set_title(title[k],**font2) 
        ax_c.set_xlabel(xlabel[k],**font2)
        ax_c.set_ylabel(ylabel[k],**font2)
        if k != number-1:        
            ax_c.legend(prop=font3)
            ax_c.legend_.remove()
            ax_c.get_xaxis().set_visible(False)
        else:
            ax_c.legend(prop=font3,loc="best",ncol = 5)

        if ymf !="None":
            ymajorLocator   = MultipleLocator(ymf[0]) 
            ymajorFormatter = FormatStrFormatter(ymf[1]) #'%.0f'
            yminorLocator   = MultipleLocator(ymf[2]) 
            ax_c.yaxis.set_major_locator(ymajorLocator)
            ax_c.yaxis.set_major_formatter(ymajorFormatter)
            ax_c.yaxis.set_minor_locator(yminorLocator)    
        
        if k == number-1:
            for tick in ax_c.get_xticklabels():
                tick.set_rotation(90)

        for label in ax_c.get_xticklabels():
            label.set_fontproperties(ticks_font)
        for label in ax_c.get_yticklabels():
            label.set_fontproperties(ticks_font)
    
    fig.tight_layout()
    plt.subplots_adjust(left=0.15,bottom=0.1,top=0.92,right=0.95,hspace=0.2,wspace=0.1)
    plt.show()
    # fig.savefig('T.png',dpi=300,bbox_inches='tight')
