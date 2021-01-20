# -*- coding: utf-8 -*-
"""
Toplevel of HELP GUI and Frames 
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 

import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
from tkinter import scrolledtext
import numpy as np
import pandas as pd
import math
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
import win32api,win32con
import re

from gams import *
import os
import sys

#abspath return the absolute path, dirname return the upper path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#add dir to sys path
sys.path.append(BASE_DIR)

from core import tree
from core import custom
from core import miscellaneous as misc

docs_dir = os.path.join(BASE_DIR,'docs\\')
docs_dir_figure = os.path.join(docs_dir,'figure\\')
docs_dir_default = os.path.join(docs_dir,'default\\')

class AppGUI_help(tk.Toplevel,tk.Tk):#
        
    def __init__(self, controller=None):    
        if __name__ == "__main__":  
            tk.Tk.__init__(self, controller)
            tk.Tk.geometry(self,"1280x800+0+0") #1920x1080
            tk.Tk.title(self,'HEART') #u'H\u2082ERO'
            tk.Tk.config(self,bg='white')
            tk.Tk.resizable(self,width=False, height=False)  
        else:    
            tk.Toplevel.__init__(self, controller)
            tk.Toplevel.geometry(self,"1280x800+0+0") #1920x1080
            tk.Toplevel.title(self,'HEART')#u'H\u2082ERO'
            tk.Toplevel.config(self,bg='white')
            tk.Toplevel.resizable(self,width=False, height=False)  

        self.abbreviation = misc.read_csv(docs_dir_default + 'Abbreviation.csv')    
        self.c_style = custom.C_Style() 
        self.c_style.ttk_style()

        self.create_title_label()
        self.create_tab_control()
        self.create_tab1()
        self.create_tab2() 
        self.create_tab3()
        self.create_tab4()  

        self.protocol('WM_DELETE_WINDOW', lambda controller = controller:self.exit(controller))   

    def exit(self,controller):
        if controller ==  None:
            controller = self
        controller.help_root_exit = 0
        self.destroy()

    def create_title_label(self):
        self.l_title = ttk.Label(self,text='HEART',style='SgEC1.TLabel')  # u'H\u2082ERO'     
        self.l_title.place(x=10,y=20,anchor="w")      
        self.logo_image_file = tk.PhotoImage(file=docs_dir_figure + 'Logo.png') 
        self.logo = ttk.Label(self,image=self.logo_image_file)  #, bd=0height=40,width=280,bg='white',
        self.logo.place(x=1280,y=20,anchor="e")
        
    def create_tab_control(self):       

        self.tabControl = ttk.Notebook(self,style='SgEC1.TNotebook')     # Create Tab Control 
        self.tab1 = ttk.Frame(self.tabControl,style='SgEC.TFrame')            # Create a tab 
        self.tabControl.add(self.tab1, text='H2SC Structure')                      # Add the tab 
        self.tab2 = ttk.Frame(self.tabControl,style='SgEC.TFrame')            # Add a second tab
        self.tabControl.add(self.tab2, text='Tool Framework')                           # Make tab visible
        self.tabControl.place(x=0,y=40,anchor="nw",width=1280,height=760)    
        self.tab3 = ttk.Frame(self.tabControl,style='SgEC.TFrame')            # Create a tab 
        self.tabControl.add(self.tab3, text='Tutorial')                      # Add the tab 
        self.tab4 = ttk.Frame(self.tabControl,style='SgEC.TFrame')            # Add a second tab
        self.tabControl.add(self.tab4, text='Abbreviations')                           # Make tab visible
        self.tabControl.place(x=0,y=40,anchor="nw",width=1280,height=760)  

    def create_tab1(self):
        self.structure_file = tk.PhotoImage(file=docs_dir_figure + 'Structure.png') 
        self.structure = ttk.Label(self.tab1,image=self.structure_file)  #, bd=0height=40,width=280,bg='white',
        self.structure.place(x=10,y=0,anchor="nw")
        h2sc = 'The structure of a typical H2 supply chain is shown in the figure. \
Four entities are considered, which are H2 production, H2 terminal, H2 utilization, and CO2 reservoir. \
For an H2 production entity, the input can be fossil fuel resources or renewable energy resources while the output includes H2 product to terminals, \
emitted CO2 to the atmosphere, and/or captured CO2 to a specified CO2 reservoir depending on whether carbon capture and sequestration (CCS) is considered. \
The availability of production technologies depends on local energy availability. After being produced, H2 must be sent to H2 exporting terminals for processing and storage. \
H2 exporting terminals are generally constructed near production facilities, connected by pipelines. \
H2 will be transformed from low-pressure gas to compressed hydrogen (CH2) or liquid form (LH2), or stored in liquid organic hydrogen carriers (LOHC, MCH in this research) or liquid ammonia (NH3) in exporting terminals. \
Then, H2 can be directly transported to H2 end-user sectors, such as refueling stations (HRSs) or power plants, or transported to other terminals. \
The terminal-to-demand transport (distribution) is deployed by pipelines or trucks, while the terminal-to-terminal transport (transmission) can be deployed by ships, pipelines, or trucks. \
What’s more, all CO2 emissions from the entire supply chain are considered.'
        self.T1_text1 = scrolledtext.ScrolledText(self.tab1,font=self.c_style.f3)    
        self.T1_text1.place(x=880,y=0,anchor="nw",height=700,width=390)  
        self.T1_text1.insert('end',h2sc)
        self.T1_text1["state"] = 'disable'

    def create_tab2(self):
        self.framework_file = tk.PhotoImage(file=docs_dir_figure + 'Framework.png') 
        self.framework = ttk.Label(self.tab2,image=self.framework_file)  #, bd=0height=40,width=280,bg='white',
        self.framework.place(x=640,y=0,anchor="n")

    def create_tab3(self):
        # tutorial='1.Please wait. We are working 24/7.' + '\n' + \
        #     '2.Test' + '\n'
        # self.text1 = scrolledtext.ScrolledText(self.tab3,font=self.c_style.f3)    
        # self.text1.place(x=10,y=10,anchor="nw",height=700,width=1260)  
        # self.text1.insert('end',tutorial)
        # self.text1["state"] = 'disable'

        self.T3_tabControl = ttk.Notebook(self.tab3,style='SgEC3.TNotebook')    
        self.T3_tab1 = ttk.Frame(self.tabControl,style='SgEC.TFrame') 
        self.T3_tab2 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        self.T3_tab3 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        self.T3_tab4 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        self.T3_tab5 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        self.T3_tabControl.add(self.T3_tab1, text='Basic Information')
        self.T3_tabControl.add(self.T3_tab2, text='H2 Demand')
        self.T3_tabControl.add(self.T3_tab3, text='H2 Production')
        self.T3_tabControl.add(self.T3_tab4, text='H2 Transport')
        self.T3_tabControl.add(self.T3_tab5, text='Case')
        self.T3_tabControl.pack(expand=1, fill="both")  

        #basic
        self.basic_file = tk.PhotoImage(file=docs_dir_figure + 'FlowchartBasic.png') 
        self.basic= ttk.Label(self.T3_tab1,image=self.basic_file)  #, bd=0height=40,width=280,bg='white',
        self.basic.place(x=640,y=20,anchor="n")

        basic_tutorial='1.Select countries for the following analysis.' + '\n' + \
            '2.Select the analysis period, begin and end years.' + '\n' + \
            '3.Check the default data, location factor, interest rate, electricity price, carbon tax, CO2 deliery cost, etc.' + '\n' +\
            '4.Revise the default data or import user-defined data' + '\n' + \
            '5.Carry out following analysis.' + '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference:' + '\n'
        self.basic_text = scrolledtext.ScrolledText(self.T3_tab1,font=self.c_style.f3)    
        self.basic_text.place(x=10,y=380,anchor="nw",height=300,width=1240)  
        self.basic_text.insert('end',basic_tutorial)
        self.basic_text["state"] = 'disable'

        #demand
        self.demand_file = tk.PhotoImage(file=docs_dir_figure + 'FlowchartDemand.png') 
        self.demand = ttk.Label(self.T3_tab2,image=self.demand_file)  #, bd=0height=40,width=280,bg='white',
        self.demand.place(x=640,y=20,anchor="n")

        demand_tutorial='1.Select one country for hydrogen demand projection.' + '\n' + \
            '2.Select sectors, power, industry, transport (road, air, and others), domestic, marine, and others.' + '\n' + \
            '3.Curve fitting by the tool according to the historical energy consumption data.' + '\n' +\
            '4.User-defined energy consumption projection. Method: 1-non-linear, 2-linear, 3-logistic; Year: reference year for projection; Base: reference energy consumption; Rate: increasing rate.' + '\n' + \
            '5.Define H2 penetration curve. dt: period from 0.1K to 0.9K; tm: time to reach 0.5K; K: final penetration percentage.' + '\n'+ \
            '6.Save demand projection for the following analysis.' + '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference: APEC Energy Database https://www.egeda.ewg.apec.org/egeda/database_info/index.html'
        self.demand_text = scrolledtext.ScrolledText(self.T3_tab2,font=self.c_style.f3)    
        self.demand_text.place(x=10,y=380,anchor="nw",height=300,width=1240)  
        self.demand_text.insert('end',demand_tutorial)
        self.demand_text["state"] = 'disable'
        #production
        self.production_file = tk.PhotoImage(file=docs_dir_figure + 'FlowchartProduction.png') 
        self.production = ttk.Label(self.T3_tab3,image=self.production_file)  #, bd=0height=40,width=280,bg='white',
        self.production.place(x=640,y=20,anchor="n")

        production_tutorial='1.Select countries as "H2 sources".' + '\n' + \
            '2.Select technologies and energy resources.' + '\n' + \
            '3.Automatically search default data.' + '\n' + \
            '4.Import user-defined techno-economic data.' + '\n' + \
            '5.Insert Capacity and Year.' + '\n' + \
            '6.Calculate and compare H2 production costs.' + '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference: Our techno-economic analysis (not published yet)'
        self.production_text = scrolledtext.ScrolledText(self.T3_tab3,font=self.c_style.f3)    
        self.production_text.place(x=10,y=380,anchor="nw",height=300,width=1240)  
        self.production_text.insert('end',production_tutorial)
        self.production_text["state"] = 'disable'
        #transport
        self.transport_file = tk.PhotoImage(file=docs_dir_figure + 'FlowchartTransport.png') 
        self.transport = ttk.Label(self.T3_tab4,image=self.production_file)  #, bd=0height=40,width=280,bg='white',
        self.transport.place(x=640,y=20,anchor="n")

        transport_tutorial='1.Please wait. We are working 24/7.' + '\n' + \
            '2.' +  '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference: Our techno-economic analysis (not published yet)'
        self.transport_text = scrolledtext.ScrolledText(self.T3_tab4,font=self.c_style.f3)    
        self.transport_text.place(x=10,y=380,anchor="nw",height=300,width=1240)  
        self.transport_text.insert('end',transport_tutorial)
        self.transport_text["state"] = 'disable'        

    def create_tab4(self):        
        self.tree=misc.Custom_Tree(self.tab4,style='SgEC.Treeview') #Hide the first column             
        self.tree.place(x=20,y=40,anchor="nw",width=1240,height = 650)      

        self.abbreviation = misc.read_csv(docs_dir_default + 'Abbreviation.csv')    
        tree.treeview_show(self.tree,self.abbreviation.reset_index(drop=False),240,1000) 

if __name__ == "__main__":     
    app=AppGUI_help() 
    app.mainloop()  