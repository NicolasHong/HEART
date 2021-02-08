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
  

def run_gams(filename,controller):
    #wdir=os.getcwd()
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(docs_dir_gams)

    db = ws.add_database() #prepare a gdx database for gams, refer to transport4.py about importing data from python data strucuture
   

   
    # opt = ws.add_options()
    # opt.all_model_types = "cplex"        
    # # file = open(os.path.join(ws.working_directory, "xpress.opt"), "w")
    # # file.write("algorithm=barrier")
    # # file.close()         
    # # opt.defines["gdxincname"] = db.name    
    
    # t1 = ws.add_job_from_file(filename)  # Need to save .gms file in docs_dir
    # t1 = ws.add_job_from_string(get_model_text())   # Need to define a get_model_text function
    # opt.optfile = 1    
    # t1.run(opt, databases = db,output=sys.stdout)
    
    # TC = read_gams_result(t1)
    # return TC

def get_model_text():
    return '''
  Sets
       c   country
       g   location
       t   time
       p   production
       e   energy
       d   demand
       i   h2form

  Parameters
       gridp(g,t) distance in thousands of miles
       gridef(g,t) distance in thousands of miles
       energyp(g,e,t) energy price

$if not set gdxincname $abort 'no include file name for data file provided'
$gdxin %gdxincname%
$load c,g,t,p,e,d,i,gridp,gridef,energyp
$gdxin  
  '''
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

def export_gdx(controller,dir,category=''):
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(dir)
    db = ws.add_database()
    
    # Define Sets first
    c = db.add_set("c", 1, "Countries")
    if controller.user_countries != []:
        for item in controller.user_countries:
            c.add_record(item) 
    else:
        for item in controller.default_c:
            c.add_record(item)         

    g = db.add_set("g", 1, "Locations")
    if controller.user_locations !=[]:
        for item in controller.user_locations:
            g.add_record(item)
    else:
        for item in controller.default_g:
            g.add_record(item)        
    
    t = db.add_set("t", 1, "Time")
    for item in controller.user_t_s:
        t.add_record(item)
        
    #p,e,i using default, since users are not allowed to change
    p = db.add_set("p", 1, "Producation technologies")
    for item in controller.default_p:
        p.add_record(item)

    e = db.add_set("e", 1, "Energy")
    for item in controller.default_e:
        e.add_record(item)

    i = db.add_set("i", 1, "H2 forms")
    for item in controller.default_i:
        i.add_record(item)
    
    db.export("H2SCDataSet.gdx")

    if category == 'Basic':
        indexlf = db.add_set("indexlf", 1, "index")
        for item in ['lf','rate']:
            indexlf.add_record(item)   
        indexgg = db.add_set("indexgg", 1, "index")
        for item in ['truck','pipe','ship']:
            indexgg.add_record(item)   

        gcountry = db.add_parameter_dc("gcountry", [g,c], "Location country")
        for location in controller.user_gcountry.index.tolist():
            country = controller.user_gcountry.loc[location,'country']
            gcountry.add_record([location,country]).value = 1
        lfrate = db.add_parameter_dc("lfrate", [g,indexlf], "Location factor, lf and rate")
        for location in controller.user_lf.index.tolist():
            for index in controller.user_lf.columns.tolist():
                lfrate.add_record([location,index]).value = float(controller.user_lf.loc[location,index])
        gridp = db.add_parameter_dc("gridp", [g,t], "Grid electricity price, $/MWh")
        for location in controller.user_gridp.index.tolist():
            for time in controller.user_gridp.columns.tolist():
                gridp.add_record([location,time]).value = float(controller.user_gridp.loc[location,time])
        gridef = db.add_parameter_dc("gridef", [g,t], "Grid emissions factor, kg CO2/kWh")
        for location in controller.user_gridef.index.tolist():
            for time in controller.user_gridef.columns.tolist():
                gridef.add_record([location,time]).value = float(controller.user_gridef.loc[location,time])
        energyp = db.add_parameter_dc("energyp", [g,e,t], "Energy price, $/MWh")
        for item in controller.user_energyp_all.index.tolist():
            for time in controller.user_energyp_all.columns.tolist():
                (location,energy) = tuple(item.split('_'))
                energyp.add_record([location,energy,time]).value = float(controller.user_energyp_all.loc[item,time])
        ctax = db.add_parameter_dc("ctax", [g,t], "Carbon tax, $/t CO2")
        for location in controller.user_ct.index.tolist():
            for time in controller.user_ct.columns.tolist():
                ctax.add_record([location,time]).value = float(controller.user_ct.loc[location,time])
        co2ds = db.add_parameter_dc("co2ds", [g,t], "CO2 delivery and sequestration cost, $/t CO2")
        for location in controller.user_co2ds.index.tolist():
            for time in controller.user_co2ds.columns.tolist():
                co2ds.add_record([location,time]).value = float(controller.user_co2ds.loc[location,time])
        
        eftf = db.add_parameter_dc("eftf", [g,t], "Emissions facotr of trucking fuel, kg CO2/L")
        for location in controller.user_eftf.index.tolist():
            for time in controller.user_eftf.columns.tolist():
                eftf.add_record([location,time]).value = float(controller.user_eftf.loc[location,time])
        efsf = db.add_parameter_dc("efsf", [g,t], "Emissions facotr of shipping fuel, kg CO2/kg")
        for location in controller.user_efsf.index.tolist():
            for time in controller.user_efsf.columns.tolist():
                efsf.add_record([location,time]).value = float(controller.user_efsf.loc[location,time])
        fpt = db.add_parameter_dc("fpt", [g,t], "Fuel price of trucking, $/L")
        for location in controller.user_fpt.index.tolist():
            for time in controller.user_fpt.columns.tolist():
                fpt.add_record([location,time]).value = float(controller.user_fpt.loc[location,time])
        fps = db.add_parameter_dc("fps", [g,t], "Fuel price of shipping, $/tonne")
        for location in controller.user_fps.index.tolist():
            for time in controller.user_fps.columns.tolist():
                fps.add_record([location,time]).value = float(controller.user_fps.loc[location,time])
                                                              
        db.export("H2SCDataBasic.gdx")

    if category == 'H2P':
        indexp = db.add_set("indexp", 1, "index")
        for item in controller.user_h2p_tedp.columns.tolist():
            indexp.add_record(item)  

        tedp = db.add_parameter_dc("tedp", [g,p,e,i,indexp], "Techno-economic data of production")
        for item in controller.user_h2p_tedp.index.tolist():
            for index in controller.user_h2p_tedp.columns.tolist():
                (location,technology,energy,form) = tuple(item.split('_'))
                tedp.add_record([location,technology,energy,form,index]).value = float(controller.user_h2p_tedp.loc[item,index])

        crfp = db.add_parameter_dc("crfp", [p,e,i,t], "Cost reduction factor of production")
        for item in controller.user_h2p_crfp.index.tolist():
            for time in controller.user_h2p_crfp.columns.tolist():
                (technology,energy,form) = tuple(item.split('_'))
                crfp.add_record([technology,energy,form,time]).value = float(controller.user_h2p_crfp.loc[item,time])

        efp = db.add_parameter_dc("efp", [p,e,i,t], "Efficiency factor of production")
        for item in controller.user_h2p_efp.index.tolist():
            for time in controller.user_h2p_efp.columns.tolist():
                (technology,energy,form) = tuple(item.split('_'))
                efp.add_record([technology,energy,form,time]).value = float(controller.user_h2p_efp.loc[item,time])
        
        db.export("H2SCDataH2P.gdx")

    if category == 'H2DE':

        h2de = db.add_parameter_dc("h2de", [g,t], "H2 demand")
        for location in controller.user_h2de.index.tolist():
            for time in controller.user_h2de.columns.tolist():
                h2de.add_record([location,time]).value = float(controller.user_h2de.loc[location,time])
        
        db.export("H2SCDataH2DE.gdx")

    if category == 'H2TH2S':
        indext = db.add_set("indext", 1, "index")
        for item in controller.user_h2t_tedt.columns.tolist():
            indext.add_record(item)  

        tedt = db.add_parameter_dc("tedt", [g,i,i,indext], "Techno-economic data of terminal process")
        for item in controller.user_h2t_tedt.index.tolist():
            for index in controller.user_h2t_tedt.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                tedt.add_record([location,form,form2,index]).value = float(controller.user_h2t_tedt.loc[item,index])
        crft = db.add_parameter_dc("crft", [i,i,t], "Cost reduction factor of terminal process")
        for item in controller.user_h2t_crft.index.tolist():
            for index in controller.user_h2t_crft.columns.tolist():
                (form,form2) = tuple(item.split('_'))
                crft.add_record([form,form2,index]).value = float(controller.user_h2t_crft.loc[item,index])
        eft = db.add_parameter_dc("eft", [i,i,t], "Efficiency factor of terminal process")
        for item in controller.user_h2t_eft.index.tolist():
            for index in controller.user_h2t_eft.columns.tolist():
                (form,form2) = tuple(item.split('_'))
                eft.add_record([form,form2,index]).value = float(controller.user_h2t_eft.loc[item,index])

        indexs = db.add_set("indexs", 1, "index")
        for item in controller.user_h2s_teds.columns.tolist():
            indexs.add_record(item)  

        teds = db.add_parameter_dc("teds", [g,i,indexs], "Techno-economic data of storage")
        for item in controller.user_h2s_teds.index.tolist():
            for index in controller.user_h2s_teds.columns.tolist():
                (location,form) = tuple(item.split('_'))
                teds.add_record([location,form,index]).value = float(controller.user_h2s_teds.loc[item,index])
        crfs = db.add_parameter_dc("crfs", [i,t], "Cost reduction factor of storage")
        for item in controller.user_h2s_crfs.index.tolist():
            for index in controller.user_h2s_crfs.columns.tolist():
                crfs.add_record([item,index]).value = float(controller.user_h2s_crfs.loc[item,index])

        indexe = db.add_set("indexe", 1, "index")
        for item in controller.user_h2e_tede.columns.tolist():
            indexe.add_record(item)  

        tede = db.add_parameter_dc("tede", [g,i,i,indexe], "Techno-economic data of end node operation")
        for item in controller.user_h2e_tede.index.tolist():
            for index in controller.user_h2e_tede.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                tede.add_record([location,form,form2,index]).value = float(controller.user_h2e_tede.loc[item,index])
        crfe = db.add_parameter_dc("crfe", [i,i,t], "Cost reduction factor of end node operation")
        for item in controller.user_h2e_crfe.index.tolist():
            for index in controller.user_h2e_crfe.columns.tolist():
                (form,form2) = tuple(item.split('_'))
                crfe.add_record([form,form2,index]).value = float(controller.user_h2e_crfe.loc[item,index])
        acfe = db.add_parameter_dc("acfe", [i,i,t], "Cost reduction factor of end node operation")
        for item in controller.user_h2e_acfe.index.tolist():
            for index in controller.user_h2e_acfe.columns.tolist():
                (form,form2) = tuple(item.split('_'))
                acfe.add_record([form,form2,index]).value = float(controller.user_h2e_acfe.loc[item,index])

        indexd = db.add_set("indexd", 1, "index")
        for item in controller.user_delivery.columns.tolist():
            indexd.add_record(item)  

        tedd = db.add_parameter_dc("tedd", [i,indexd], "Techno-economic data of delivery tool")
        for item in controller.user_delivery.index.tolist():
            for index in controller.user_delivery.columns.tolist():
                tedd.add_record([item,index]).value = float(controller.user_delivery.loc[item,index])

        indexdi = db.add_set("indexdi", 1, "index")
        for item in controller.user_dd.columns.tolist():
            indexdi.add_record(item)  

        distance = db.add_parameter_dc("distance", [g,g,indexdi], "Delivery distance by i")
        for item in controller.user_dd.index.tolist():
            for index in controller.user_dd.columns.tolist():
                (location,location2) = tuple(item.split('_'))
                distance.add_record([location,location2,index]).value = float(controller.user_dd.loc[item,index])

        db.export("H2SCDataH2TH2S.gdx")

    if category == 'Others':
        
        db.export("H2SCDataOthers.gdx")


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
    
    