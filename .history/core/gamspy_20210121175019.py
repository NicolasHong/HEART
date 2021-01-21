# -*- coding: utf-8 -*-
"""
Connecting gams with python
"""

from __future__ import print_function  

import numpy as np
import pandas as pd
import math
import win32api,win32con
import re
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib.ticker import MultipleLocator, FormatStrFormatter, FuncFormatter 
from matplotlib import rc, font_manager
import seaborn as sns
import os
import sys

sns.set_style('whitegrid') 

plt.rcParams['image.interpolation'] = 'nearest' 
plt.rcParams['image.cmap'] = 'gray'
plt.rcParams['savefig.dpi'] = 300 
plt.rcParams['figure.dpi'] = 300 

font1 = {'family' : 'Calibri','weight' : 'bold','size'   : 18,}
font2 = {'family' : 'Calibri','weight' : 'bold','size'   : 15,}
font3 = {'family' : 'Calibri','weight' : 'bold','size'   : 12,}

ticks_font = font_manager.FontProperties(family='Calibri', style='normal',size=12, weight='bold', stretch='normal')


from gams import *
import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

docs_dir = os.path.join(BASE_DIR,'docs\\')
docs_dir_figure = os.path.join(docs_dir,'figure\\')
docs_dir_user = os.path.join(BASE_DIR,'docs_user\\')
docs_dir_default = os.path.join(docs_dir,'default\\')  
docs_dir_gams = os.path.join(docs_dir,'GAMS\\')  
  

def create_gdx(controller):
    pass


def run_gams(filename):
    #wdir=os.getcwd()
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(docs_dir_gams)

    db = ws.add_database() #prepare a gdx database for gams, refer to transport4.py about importing data from python data strucuture
    




    plants   = [ "Seattle", "San-Diego" ]
    markets  = [ "New-York", "Chicago", "Topeka" ]
    capacity = { "Seattle": 350.0, "San-Diego": 600.0 } 
    demand   = { "New-York": 325.0, "Chicago": 300.0, "Topeka": 275.0 }
    distance = { ("Seattle",   "New-York") : 2.5,
                 ("Seattle",   "Chicago")  : 1.7,
                 ("Seattle",   "Topeka")   : 1.8,
                 ("San-Diego", "New-York") : 2.5,
                 ("San-Diego", "Chicago")  : 1.8,
                 ("San-Diego", "Topeka")   : 1.4
               }
               
    db = ws.add_database() #prepare a gdx database for gams
    #
    # refer to transport4.py about importing data from python data strucuture
    #
    i = db.add_set("i", 1, "canning plants")
    for p in plants:
        i.add_record(p)
    
    j = db.add_set("j", 1, "markets")
    for m in markets:
        j.add_record(m)
        
    a = db.add_parameter_dc("a", [i], "capacity of plant i in cases")
    for p in plants:
        a.add_record(p).value = capacity[p]

    b = db.add_parameter_dc("b", [j], "demand at market j in cases")
    for m in markets:
        b.add_record(m).value = demand[m]
    
    d = db.add_parameter_dc("d", [i,j], "distance in thousands of miles")
    for k, v in iter(distance.items()):
        d.add_record(k).value = v
    
    f = db.add_parameter("f", 0, "freight in dollars per case per thousand miles")
    f.add_record().value = 90
    










    # opt = ws.add_options()
    # opt.all_model_types = "cplex"        
    # # file = open(os.path.join(ws.working_directory, "xpress.opt"), "w")
    # # file.write("algorithm=barrier")
    # # file.close()         
    # # opt.defines["gdxincname"] = db.name    
    
    # t1 = ws.add_job_from_file(filename)  # Need to save .gms file in docs_dir
    # # t1 = ws.add_job_from_string(get_model_text())   # Need to define a get_model_text function
    # opt.optfile = 1    
    # t1.run(opt, databases = db,output=sys.stdout)
    
    # TC = read_gams_result(t1)
    # return TC

def read_gams_result(t1):
    db = t1.out_db # result databank, gdx file

    t = [ rec.keys[0] for rec in db["t"] ]
    c = [ rec.keys[0] for rec in db["c"] ]
    g = [ rec.keys[0] for rec in db["g"] ]
    
    costt = {rec.keys[0]:rec.value for rec in db["costt"] }
    cgp = dict( (tuple(rec.keys), rec.value) for rec in db["cgp"] )
    cgta = dict( (tuple(rec.keys), rec.value) for rec in db["cgta"] )
    cgt1 = dict( (tuple(rec.keys), rec.value) for rec in db["cgt1"] )
    cgs = dict( (tuple(rec.keys), rec.value) for rec in db["cgs"] )
    cgtb = dict( (tuple(rec.keys), rec.value) for rec in db["cgtb"] )
    cgdt = dict( (tuple(rec.keys), rec.value) for rec in db["cgdt"] )
    cgdd = dict( (tuple(rec.keys), rec.value) for rec in db["cgdd"] )
    cgrs = dict( (tuple(rec.keys), rec.value) for rec in db["cgrs"] )

    PRT = dict( (tuple(rec.keys), rec.level) for rec in db["PRT"] )
    TC = [rec.level for rec in db["TC"]]

    print("Results:")
    print(costt)
    print(cgrs)

    return TC

def get_model_text():
    return '''
  
  '''

def plot(df1,df2):

    fig, [ax1,ax2] = plt.subplots(nrows=1, ncols=2, figsize=(10, 3))
    year_list =df.index.tolist()

    for i in df1.colulmns.tolist():
        ax1.plot(year_list,df1.loc[:,i],linewidth=3,markersize=5)#,marker='o',label='Transport-50% $\mathregular{H_2}$ Penetration',label='_nolegend_')

    ax1.set(xlim=[2020,2050],ylim=[0,20])
    ax1.set_title("(a) 700-bar $\mathregular{H_2}$",**font2)
    ax1.set_xlabel('Year',**font2)
    ax1.set_ylabel('$/kg',**font2)
    ax1.legend(loc="best", borderaxespad=0, ncol=1, prop=font3)

    for i in df2.colulmns.tolist():
        ax2.plot(year_list,df2.loc[:,i],linewidth=3,markersize=5)#,marker='o',label='Transport-50% $\mathregular{H_2}$ Penetration',label='_nolegend_')
    ax2.set(xlim=[2020,2050],ylim=[0,20])
    ax2.set_title("(b) 20-bar $\mathregular{H_2}$",**font2)
    ax2.set_xlabel('Year',**font2)
    ax2.set_ylabel('$/kg',**font2)
    # ax2.legend_.remove()   
    ax2.legend(loc="best", borderaxespad=0, ncol=1, prop=font3)

    for label in ax1.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax1.get_yticklabels():
        label.set_fontproperties(ticks_font)

    for label in ax2.get_xticklabels():
        label.set_fontproperties(ticks_font)
    for label in ax2.get_yticklabels():
        label.set_fontproperties(ticks_font)

    plt.subplots_adjust(left=0.15,bottom=0.1,top=0.85,right=0.95,hspace=0.1,wspace=0.15)
    plt.show()

if __name__ == '__main__':
    # run_gams("H2SC.gms")
    pass
    
    