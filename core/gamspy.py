# -*- coding: utf-8 -*-
"""
Connecting gams with python
"""

from __future__ import print_function
# Standard
import math
import re
import os
import shutil
import pathlib
import sys
# Third party
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from matplotlib.ticker import MultipleLocator, FormatStrFormatter, FuncFormatter 
from matplotlib import rc, font_manager
import seaborn as sns
from gams import *

sns.set_style('whitegrid') 
plt.rcParams['image.interpolation'] = 'nearest' 
plt.rcParams['image.cmap'] = 'gray'
plt.rcParams['savefig.dpi'] = 300 
plt.rcParams['figure.dpi'] = 300 
font1 = {'family' : 'Calibri','weight' : 'bold','size'   : 18,}
font2 = {'family' : 'Calibri','weight' : 'bold','size'   : 15,}
font3 = {'family' : 'Calibri','weight' : 'bold','size'   : 12,}
ticks_font = font_manager.FontProperties(family='Calibri', style='normal',size=12, weight='bold', stretch='normal')

BASE_DIR = pathlib.Path(__file__).parent.parent

docs_dir = BASE_DIR/"docs"
docs_dir_default = docs_dir/"default"
docs_dir_default_optimization = docs_dir_default/"optimization"
  
def run_gams(dir,filename,controller):
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(working_directory=dir,system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(working_directory=dir,system_directory=None)

    t1 = ws.add_job_from_file(filename)  # Need to save .gms file in docs_dir
    opt = ws.add_options()
    opt.lp="CPLEX"
    opt.reslim=controller.time

    # file = open(dir/"cplex.opt", "w")
    # file.write("threads=0")
    # file.write('\n')
    # file.write("optrcr=0.00")
    # file.close()
    # opt.optfile = 1

    t1.run(opt,output=sys.stdout,create_out_db=False) #databases = db # db = t1.out_db # result databank, gdx file
    
    db = ws.add_database_from_gdx('H2SCResult.gdx')
    return db
    
def export_gdx(controller,dir,category=''):
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(working_directory=dir,system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(working_directory=dir,system_directory=None)
    db = ws.add_database()
    try:
        os.mkdir(dir/'GDXF')
    except FileExistsError:
        pass

    if category == 'M':
        
        wmtr = db.add_parameter("wmtr", 0, "Which model to run")
        wmtr.add_record().value = controller.wmtr
        papo = db.add_parameter("papo", 0, "Pareto-Points") 
        papo.add_record().value = controller.papo
        co2n = db.add_parameter("co2n", 0, "Zero Carbon")  
        co2n.add_record().value = controller.co2n
        
        db.export(dir/'GDXF'/"H2SCDataM.gdx")
    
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
    p_list = []
    e_list = []
    i_list = []
    for kk in controller.user_production:
        _,p,e,i = kk
        p_list.append(p)
        e_list.append(e)
        i_list.append(i)
    p_list = set(p_list)
    e_list = set(e_list)

    p = db.add_set("p", 1, "Producation technologies")
    for item in p_list: #controller.default_p
        p.add_record(item)

    e = db.add_set("e", 1, "Energy")
    for item in e_list: #controller.default_e
        e.add_record(item)

    for kk in controller.user_h2t_tedt.index.tolist():
        _,i,ii = kk.split('_')
        i_list.append(i)
        i_list.append(ii)

    for kk in controller.user_h2e_tede.index.tolist():
        _,i,ii = kk.split('_')
        i_list.append(i)
        i_list.append(ii)   

    i_list = set(i_list)
    i = db.add_set("i", 1, "H2 forms")
    for item in i_list: #controller.default_i
        i.add_record(item)
    
    db.export(dir/'GDXF'/"H2SCDataSet.gdx")

    if category == 'Basic':
        indexdi = db.add_set("indexdi", 1, "index")
        for item in ['truck','pipe','ship']:
            indexdi.add_record(item)   

        gcountry = db.add_parameter_dc("gcountry", [g,c], "Location country")
        for location in controller.user_gcountry.index.tolist():
            country = controller.user_gcountry.loc[location,'country']
            gcountry.add_record([location,country]).value = 1
        lfg = db.add_parameter_dc("lfg", [g,t], "Location factor")
        rateg = db.add_parameter_dc("rateg", [g,t], "Dicount rate")
        gridp = db.add_parameter_dc("gridp", [g,t], "Grid electricity price, $/MWh")
        gridef = db.add_parameter_dc("gridef", [g,t], "Grid emissions factor, kg CO2/kWh")
        energyp = db.add_parameter_dc("energyp", [g,e,t], "Energy price, $/MWh")
        energyc = db.add_parameter_dc("energyc", [g,e,t], "Energy constraint, MW")
        energyghg = db.add_parameter_dc("energyghg", [g,e,t], "Energy supply chain emissions, kg CO2/kWh")
        ctax = db.add_parameter_dc("ctax", [g,t], "Carbon tax, $/t CO2")
        co2ds = db.add_parameter_dc("co2ds", [g,t], "CO2 delivery and sequestration cost, $/t CO2")
        co2ds_c = db.add_parameter_dc("co2ds_c", [g,t], "CO2 delivery and sequestration constraint, t CO2/day")
        eftf = db.add_parameter_dc("eftf", [g,t], "Emissions facotr of trucking fuel, kg CO2/L")
        efsf = db.add_parameter_dc("efsf", [g,t], "Emissions facotr of shipping fuel, kg CO2/kg")
        fpt = db.add_parameter_dc("fpt", [g,t], "Fuel price of trucking, $/L")
        fps = db.add_parameter_dc("fps", [g,t], "Fuel price of shipping, $/tonne")
        ir = db.add_parameter_dc("ir", [g,t], "Inflation rate compared to the previous year")
        gdp = db.add_parameter_dc("gdp", [g,t], "GDP, Billion Dollar")
        gdp_c = db.add_parameter_dc("gdp_c", [g,t], "GDP constraint, %")
        
        for location in controller.user_locations:
            for year in controller.user_t_s:
                lfg.add_record([location,year]).value = float(controller.user_pr.loc[(location,'LF'),year])
                rateg.add_record([location,year]).value = float(controller.user_pr.loc[(location,'Rate'),year])
                gridp.add_record([location,year]).value = float(controller.user_pr.loc[(location,'GridP'),year])
                gridef.add_record([location,year]).value = float(controller.user_pr.loc[(location,'GridEF'),year])

                for energy in e_list:
                    energyp.add_record([location,energy,year]).value = float(controller.user_pr.loc[(location,energy),year])
                    e_c = energy + '-C'
                    energyc.add_record([location,energy,year]).value = float(controller.user_pr.loc[(location,e_c),year])
                    e_ghg = energy + '-GHG'
                    try:
                        energyghg.add_record([location,energy,year]).value = float(controller.user_pr.loc[(location,e_ghg),year])
                    except KeyError:
                        pass
                ctax.add_record([location,year]).value = float(controller.user_pr.loc[(location,'CT'),year])
                co2ds.add_record([location,year]).value = float(controller.user_pr.loc[(location,'CO2DS'),year])
                co2ds_c.add_record([location,year]).value = float(controller.user_pr.loc[(location,'CO2DS-C'),year])
                eftf.add_record([location,year]).value = float(controller.user_pr.loc[(location,'EFTF'),year])
                efsf.add_record([location,year]).value = float(controller.user_pr.loc[(location,'EFSF'),year])
                fpt.add_record([location,year]).value = float(controller.user_pr.loc[(location,'FPT'),year])
                fps.add_record([location,year]).value = float(controller.user_pr.loc[(location,'FPS'),year])
                ir.add_record([location,year]).value = float(controller.user_pr.loc[(location,'IR'),year])
                gdp.add_record([location,year]).value = float(controller.user_pr.loc[(location,'GDP'),year])
                gdp_c.add_record([location,year]).value = float(controller.user_pr.loc[(location,'GDP-C'),year])

        db.export(dir/'GDXF'/"H2SCDataBasic.gdx")

    if category == 'H2P':
        indexp = db.add_set("indexp", 1, "index")
        for item in controller.user_h2p_tedp.columns.tolist():
            indexp.add_record(item)  

        tedp = db.add_parameter_dc("tedp", [g,p,e,i,indexp], "Techno-economic data of production")
        for item in controller.user_h2p_tedp.index.tolist():
            for index in controller.user_h2p_tedp.columns.tolist():
                (location,technology,energy,form) = item
                tedp.add_record([location,technology,energy,form,index]).value = float(controller.user_h2p_tedp.loc[item,index])

        crfp = db.add_parameter_dc("crfp", [g,p,e,i,t], "Cost reduction factor of production")
        for item in controller.user_h2p_crfp.index.tolist():
            for time in controller.user_h2p_crfp.columns.tolist():
                (location,technology,energy,form) = item
                crfp.add_record([location,technology,energy,form,time]).value = float(controller.user_h2p_crfp.loc[item,time])

        efp = db.add_parameter_dc("efp", [g,p,e,i,t], "Efficiency factor of production")
        for item in controller.user_h2p_efp.index.tolist():
            for time in controller.user_h2p_efp.columns.tolist():
                (location,technology,energy,form) = item
                efp.add_record([location,technology,energy,form,time]).value = float(controller.user_h2p_efp.loc[item,time])
        
        db.export(dir/'GDXF'/"H2SCDataH2P.gdx")

    if category == 'H2DE':

        h2de = db.add_parameter_dc("h2de", [g,t], "H2 demand")
        for location in controller.user_h2de.index.tolist():
            for time in controller.user_h2de.columns.tolist():
                h2de.add_record([location,time]).value = float(controller.user_h2de.loc[location,time])
        
        db.export(dir/'GDXF'/"H2SCDataH2DE.gdx")

    if category == 'H2TH2S':
        indext = db.add_set("indext", 1, "index")
        for item in controller.user_h2t_tedt.columns.tolist():
            indext.add_record(item)  

        tedt = db.add_parameter_dc("tedt", [g,i,i,indext], "Techno-economic data of terminal process")
        for item in controller.user_h2t_tedt.index.tolist():
            for index in controller.user_h2t_tedt.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                tedt.add_record([location,form,form2,index]).value = float(controller.user_h2t_tedt.loc[item,index])
        crft = db.add_parameter_dc("crft", [g,i,i,t], "Cost reduction factor of terminal process")
        for item in controller.user_h2t_crft.index.tolist():
            for index in controller.user_h2t_crft.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                crft.add_record([location,form,form2,index]).value = float(controller.user_h2t_crft.loc[item,index])
        eft = db.add_parameter_dc("eft", [g,i,i,t], "Efficiency factor of terminal process")
        for item in controller.user_h2t_eft.index.tolist():
            for index in controller.user_h2t_eft.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                eft.add_record([location,form,form2,index]).value = float(controller.user_h2t_eft.loc[item,index])

        indexs = db.add_set("indexs", 1, "index")
        for item in controller.user_h2s_teds.columns.tolist():
            indexs.add_record(item)  

        teds = db.add_parameter_dc("teds", [g,i,indexs], "Techno-economic data of storage")
        for item in controller.user_h2s_teds.index.tolist():
            for index in controller.user_h2s_teds.columns.tolist():
                (location,form) = tuple(item.split('_'))
                teds.add_record([location,form,index]).value = float(controller.user_h2s_teds.loc[item,index])
        crfs = db.add_parameter_dc("crfs", [g,i,t], "Cost reduction factor of storage")
        for item in controller.user_h2s_crfs.index.tolist():
            for index in controller.user_h2s_crfs.columns.tolist():
                (location,form) = tuple(item.split('_'))
                crfs.add_record([location,form,index]).value = float(controller.user_h2s_crfs.loc[item,index])

        indexe = db.add_set("indexe", 1, "index")
        for item in controller.user_h2e_tede.columns.tolist():
            indexe.add_record(item)  

        tede = db.add_parameter_dc("tede", [g,i,i,indexe], "Techno-economic data of end node operation")
        for item in controller.user_h2e_tede.index.tolist():
            for index in controller.user_h2e_tede.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                tede.add_record([location,form,form2,index]).value = float(controller.user_h2e_tede.loc[item,index])
        crfe = db.add_parameter_dc("crfe", [g,i,i,t], "Cost reduction factor of end node operation")
        for item in controller.user_h2e_crfe.index.tolist():
            for index in controller.user_h2e_crfe.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                crfe.add_record([location,form,form2,index]).value = float(controller.user_h2e_crfe.loc[item,index])
        mcfe = db.add_parameter_dc("mcfe", [g,i,i,t], "Maximum operationg capacity factor of end node operation")
        for item in controller.user_h2e_mcfe.index.tolist():
            for index in controller.user_h2e_mcfe.columns.tolist():
                (location,form,form2) = tuple(item.split('_'))
                mcfe.add_record([location,form,form2,index]).value = float(controller.user_h2e_mcfe.loc[item,index])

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

        h2ip = db.add_parameter_dc("h2ip", [g,i,t], "Imported H2 price")
        for item in controller.user_h2ip.index.tolist():
            for year in controller.user_h2ip.columns.tolist():
                (location,form) = tuple(item.split('_'))
                h2ip.add_record([location,form,year]).value = float(controller.user_h2ip.loc[item,year])        
        h2ie = db.add_parameter_dc("h2ie", [g,i,t], "Imported H2 emission factor")
        for item in controller.user_h2ie.index.tolist():
            for year in controller.user_h2ie.columns.tolist():
                (location,form) = tuple(item.split('_'))
                h2ie.add_record([location,form,year]).value = float(controller.user_h2ie.loc[item,year])        

        db.export(dir/'GDXF'/"H2SCDataH2TH2S.gdx")

def copy_file(dir,filename = 'H2SC.gms',dir_source=docs_dir_default_optimization):
    filePath = dir_source / filename
    shutil.copy(filePath, dir)

def read_result_single(db,name): # zero-dimension variable 
    result = []
    for n in name:
        result.append(db[n].find_record().level)
    return result

def read_result_parameter(db,name): # one-dimensional 
    result =[]
    for n in name:
        a = { rec.keys[0]:rec.value for rec in db[n] }
        result.append(a)
    return result

def read_result(db,name,prefix,axis_name):
    result = []
    for n in name:
        result_dict={}
        for rec in db[n]:
            new_key = (prefix,) + tuple(rec.keys[:-1])
            if new_key not in result_dict:
                result_dict[new_key] = {rec.keys[-1]:rec.value}
            else:
                temp = result_dict[new_key]
                temp[rec.keys[-1]] = rec.value  # parameters: use rec.value variables: use rec.level
                result_dict[new_key] = temp
        result_df = pd.DataFrame.from_dict(result_dict,orient='index')
        try: # If result_df.empty != Ture:
            result_df.index.names = axis_name
        except ValueError:
            pass
        result.append(result_df)
    return result

# def read_result(db,name,prefix,axis_name):
#     # t = [ rec.keys[0] for rec in db["t"] ]
#     # costt = {rec.keys[0]:rec.value for rec in db["costt"] }
#     # cgdd = dict( (tuple(rec.keys), rec.value) for rec in db["cgdd"] )
#     # PRT = dict( (tuple(rec.keys), rec.level) for rec in db["PRT"] )
#     result = []
#     for n in name:
#         result_dict={}
#         for rec in db[n]:
#             new_key = prefix + '_' + connect(rec.keys[:-1])
#             if new_key not in result_dict:
#                 result_dict[new_key] = {rec.keys[-1]:rec.value}
#             else:
#                 temp = result_dict[new_key]
#                 temp[rec.keys[-1]] = rec.value
#                 result_dict[new_key] = temp
#         result_df = pd.DataFrame.from_dict(result_dict,orient='index')
#         result_df = result_df.rename_axis(axis_name)
#         result.append(result_df)
#     return result

# def connect(l):
#     r = str(l[0])
#     for i in l[1:]:
#         r = r + '_' + str(i)
#     return r

if __name__ == '__main__':
    pass
    
    