# -*- coding: utf-8 -*-
"""
Toplevel of HELP GUI and Frames 
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
from tkinter import scrolledtext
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
from gams import *

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import tree
from core import custom
from core import miscellaneous as misc

docs_dir = BASE_DIR/"docs"
docs_dir_figure = docs_dir/"figure"
docs_dir_default = docs_dir/"default"

class AppGUI_help(tk.Toplevel,tk.Tk):#
        
    def __init__(self, controller=None):    
        if __name__ == "__main__":  
            tk.Tk.__init__(self, controller)
        else:    
            tk.Toplevel.__init__(self, controller)
        
        self.w, self.h = self.winfo_screenwidth(),self.winfo_screenheight() # self.w, self.h = tk.Tk.maxsize(self)
        self.geometry("{}x{}".format(self.w,self.h))# self.geometry("1280x800+100+0") #1920x1080
        self.update()
        self.title('HEART')   #u'H\u2082ERO'
        self.config(bg='white')
        self.state('zoomed')    

        self.abbreviation = misc.read_excel(docs_dir_default / 'Abbreviation.xlsx')    
        self.c_style = custom.C_Style() 
        self.c_style.ttk_style()

        self.create_title_label()
        self.create_tab_control(controller)

        self.protocol('WM_DELETE_WINDOW', lambda controller = controller:self.exit(controller))   
        self.bind("<Configure>",lambda event:self.resize(event))

    def resize(self,event):
        if event.widget != self:
            return
        if (self.w == self.winfo_width() and self.h == self.winfo_height()) or self.winfo_width() ==1 or self.winfo_height()==1:
            return
        self.w=self.winfo_width()
        self.h=self.winfo_height()
        self.tabControl.place(x=0,y=40,anchor="nw",width=self.w,height=self.h-40)
        for p in self.tabs:
            self.tabs[p].scrollable_frame.refresh_canvas(self.w,self.h-40-10)
            self.update()

    def exit(self,controller):
        if controller ==  None:
            controller = self
        controller.help_root_exit = 0
        try:
            self.destroy()
        except AttributeError:
            pass

    def create_title_label(self):
        self.l_title = ttk.Label(self,text='HEART',style='SgEC1.TLabel')  # u'H\u2082ERO'     
        self.l_title.place(x=10,y=20,anchor="w")      
        self.logo_image_file = tk.PhotoImage(file=docs_dir_figure / 'Logo.png') 
        self.logo = ttk.Label(self,image=self.logo_image_file)  #, bd=0height=40,width=280,bg='white',
        self.logo.place(x=1280,y=20,anchor="e")
        
    def create_tab_control(self,controller):       
        self.tabControl = ttk.Notebook(self,style='SgEC1.TNotebook')     # Create Tab Control 
        self.tabs = {}
        for F in (H2SC_Structure,Tool_Framework,Tutorial,Abbreviations):
            tab = F(self.tabControl,controller)
            self.tabControl.add(tab, text=F.__name__.replace('_',' '))
            self.tabs[F.__name__]=tab
        self.tabControl.place(x=0,y=40,anchor="nw",width=self.winfo_width(),height=self.winfo_height()-40)  

class H2SC_Structure(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),750, parent.winfo_height()-10)

        self.structure_file = tk.PhotoImage(file=docs_dir_figure / 'Structure.png') 
        self.structure = ttk.Label(self.scrollable_frame,image=self.structure_file)  #, bd=0height=40,width=280,bg='white',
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
        self.T1_text1 = scrolledtext.ScrolledText(self.scrollable_frame,font=self.c_style.f3)    
        self.T1_text1.place(x=880,y=0,anchor="nw",height=700,width=390)  
        self.T1_text1.insert('end',h2sc)
        self.T1_text1["state"] = 'disable'

class Tool_Framework(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),750, parent.winfo_height()-10)

        self.framework_file = tk.PhotoImage(file=docs_dir_figure / 'Framework.png') 
        self.framework = ttk.Label(self.scrollable_frame ,image=self.framework_file)  #, bd=0height=40,width=280,bg='white',
        self.framework.place(x=640,y=0,anchor="n")

class Tutorial(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),3000, parent.winfo_height()-10)

        # tutorial='1.Please wait. We are working 24/7.' + '\n' + \
        #     '2.Test' + '\n'
        # self.text1 = scrolledtext.ScrolledText(self.tab3,font=self.c_style.f3)    
        # self.text1.place(x=10,y=10,anchor="nw",height=700,width=1260)  
        # self.text1.insert('end',tutorial)
        # self.text1["state"] = 'disable'

        #basic
        self.basic_file = tk.PhotoImage(file=docs_dir_figure / 'FlowchartBasic.png') 
        self.basic= ttk.Label(self.scrollable_frame,image=self.basic_file)  #, bd=0height=40,width=280,bg='white',
        self.basic.place(x=640,y=20,anchor="n")

        basic_tutorial='1.Select countries for the following analysis.' + '\n' + \
            '2.Select the analysis period, begin and end years.' + '\n' + \
            '3.Check the default data, location factor, interest rate, electricity price, carbon tax, CO2 deliery cost, etc.' + '\n' +\
            '4.Revise the default data or import user-defined data' + '\n' + \
            '5.Carry out following analysis.' + '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference:' + '\n'
        self.basic_text = scrolledtext.ScrolledText(self.scrollable_frame,font=self.c_style.f3)    
        self.basic_text.place(x=10,y=380,anchor="nw",height=300,width=1240)  
        self.basic_text.insert('end',basic_tutorial)
        self.basic_text["state"] = 'disable'

        #demand
        self.demand_file = tk.PhotoImage(file=docs_dir_figure / 'FlowchartDemand.png') 
        self.demand = ttk.Label(self.scrollable_frame,image=self.demand_file)  #, bd=0height=40,width=280,bg='white',
        self.demand.place(x=640,y=700,anchor="n")

        demand_tutorial='1.Select one country for hydrogen demand projection.' + '\n' + \
            '2.Select sectors, power, industry, transport (road, air, and others), domestic, marine, and others.' + '\n' + \
            '3.Curve fitting by the tool according to the historical energy consumption data.' + '\n' +\
            '4.User-defined energy consumption projection. Method: 1-non-linear, 2-linear, 3-logistic; Year: reference year for projection; Base: reference energy consumption; Rate: increasing rate.' + '\n' + \
            '5.Define H2 penetration curve. dt: period from 0.1K to 0.9K; tm: time to reach 0.5K; K: final penetration percentage.' + '\n'+ \
            '6.Save demand projection for the following analysis.' + '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference: APEC Energy Database https://www.egeda.ewg.apec.org/egeda/database_info/index.html'
        self.demand_text = scrolledtext.ScrolledText(self.scrollable_frame,font=self.c_style.f3)    
        self.demand_text.place(x=10,y=1060,anchor="nw",height=300,width=1240)  
        self.demand_text.insert('end',demand_tutorial)
        self.demand_text["state"] = 'disable'
        #production
        self.production_file = tk.PhotoImage(file=docs_dir_figure / 'FlowchartProduction.png') 
        self.production = ttk.Label(self.scrollable_frame,image=self.production_file)  #, bd=0height=40,width=280,bg='white',
        self.production.place(x=640,y=1380,anchor="n")

        production_tutorial='1.Select countries as "H2 sources".' + '\n' + \
            '2.Select technologies and energy resources.' + '\n' + \
            '3.Automatically search default data.' + '\n' + \
            '4.Import user-defined techno-economic data.' + '\n' + \
            '5.Insert Capacity and Year.' + '\n' + \
            '6.Calculate and compare H2 production costs.' + '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference: Our techno-economic analysis (not published yet)'
        self.production_text = scrolledtext.ScrolledText(self.scrollable_frame,font=self.c_style.f3)    
        self.production_text.place(x=10,y=1740,anchor="nw",height=300,width=1240)  
        self.production_text.insert('end',production_tutorial)
        self.production_text["state"] = 'disable'
        #transport
        self.transport_file = tk.PhotoImage(file=docs_dir_figure / 'FlowchartTransport.png') 
        self.transport = ttk.Label(self.scrollable_frame,image=self.production_file)  #, bd=0height=40,width=280,bg='white',
        self.transport.place(x=640,y=2060,anchor="n")

        transport_tutorial='1.Please wait. We are working 24/7.' + '\n' + \
            '2.' +  '\n' + '\n'+ '\n'+ '\n'+ \
            'Reference: Our techno-economic analysis (not published yet)'
        self.transport_text = scrolledtext.ScrolledText(self.scrollable_frame,font=self.c_style.f3)    
        self.transport_text.place(x=10,y=2420,anchor="nw",height=300,width=1240)  
        self.transport_text.insert('end',transport_tutorial)
        self.transport_text["state"] = 'disable'        

class Abbreviations(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),750, parent.winfo_height()-10)
       
        self.tree=misc.Custom_Tree(self.scrollable_frame,style='SgEC.Treeview') #Hide the first column             
        self.tree.place(x=20,y=40,anchor="nw",width=1240,height = 650)      

        self.abbreviation = misc.read_excel(docs_dir_default / 'Abbreviation.xlsx')    
        tree.treeview_show(self.tree,self.abbreviation,240,1000) 

if __name__ == "__main__":     
    app=AppGUI_help() 
    app.mainloop()  