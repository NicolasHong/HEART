# -*- coding: utf-8 -*-
"""
Results data processing
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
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
from matplotlib.ticker import MultipleLocator, FormatStrFormatter
from gams import *

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))

docs_dir = BASE_DIR/"docs"
docs_dir_default = docs_dir/"default" 

def break_down_bar(break_down,fig,ax):   
    if fig == '':
        fig= plt.figure()
    if ax == '':
        ax=fig.add_subplot() #1,1,1
        
    year_list = break_down.index.tolist()
    column = break_down.columns.tolist()
    
    a=[0 for i in range(len(year_list))]
    b_list=[] 
    for (index,val) in enumerate(column):
        if index < len(column)-1:
            list = break_down[val].tolist()
            if index == 0:
                ax.bar(year_list, list, label=val,width=0.5)
            else:
                ax.bar(year_list, list, bottom = a, label=val,width=0.5)
            b_list = [list[j]+a[j] for j in range(len(list))]   
        a = b_list
        b_list=[]
    for tick in ax.get_xticklabels():
        tick.set_rotation(90)
        
    xmajorLocator   = MultipleLocator(1) 
    xmajorFormatter = FormatStrFormatter('%.0f') 
    ymajorLocator  = MultipleLocator(2) 
    ymajorFormatter = FormatStrFormatter('%.0f') 
    xminorLocator   = MultipleLocator(1) 
    yminorLocator   = MultipleLocator(1) 
    ax.xaxis.set_major_locator(xmajorLocator)
    ax.xaxis.set_major_formatter(xmajorFormatter)
    ax.yaxis.set_major_locator(ymajorLocator)
    ax.yaxis.set_major_formatter(ymajorFormatter)
    ax.xaxis.set_minor_locator(xminorLocator)
    ax.yaxis.set_minor_locator(yminorLocator)    
    lower=min(year_list)
    upper=max(year_list)
    ax.set_xlim(lower-0.5,upper+0.5)  #ax1.set_ylim(0,20)  
    # ax.set_xticklabels(range(lower-1,upper+1,1))    
    plt.legend(loc='best')
    return ax
    
def h2cost_line(h2cost,fig1='',ax1=''):
    if fig1 == '':
        fig1= plt.figure()
    if ax1 == '':
        ax1=fig1.add_subplot()
    ax1.plot(h2cost,label= h2cost.name) 
    plt.legend(loc='best')
    return ax1

#if __name__ == "__main__":  
def test_bar():
    xlsx = pd.ExcelFile(docs_dir_default + 'result.xlsx')
    data = pd.read_excel(xlsx,'Sheet1')
    data = data.set_index('Year')
    #print(data)
    year_list = data.index.tolist()  #[str(x) for x in ]
    #print(year_list) 
    l=len(data.columns)
    break_down=data.iloc[:,:l-1]
    h2cost = data['H2 Cost']   #one column of DateFrame is Series
    column = break_down.columns.tolist()

    fig = plt.figure()
    ax=break_down_bar(break_down,fig,'') 
    ax=h2cost_line(h2cost,fig,ax)
    #plt.legend(loc='best')
    #plt.show()
    return fig
