#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Define Main Interface and frames.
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
import webbrowser
import datetime
import time

from PIL import Image, ImageTk 

from gams import *
import os
import sys
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

import rungams
import result
import gui_help
import gui_tool
import tree
import electrolysis as we
import custom
import projection
import production
import transport
import transport_figure
import miscellaneous as misc
import gamspy

docs_dir = os.path.join(BASE_DIR,'docs\\')
docs_dir_figure = os.path.join(docs_dir,'figure\\')
docs_dir_user = os.path.join(BASE_DIR,'docs_user\\')
docs_dir_default = os.path.join(docs_dir,'default\\')  
   
class AppGUI(tk.Tk):
    """
    Root, containter for frames
    And it controlls all default data and user data.
    """    

    def __init__(self,*args,**kwargs):    
        """
        Initialize root and creat path for the user
        """   

        tk.Tk.__init__(self, *args, **kwargs)
        # w, h = tk.Tk.maxsize(self)
        # tk.Tk.geometry(self,"{}x{}".format(w, h))
        tk.Tk.geometry(self,"1280x800+0+0") #1920x1080
        tk.Tk.title(self,'HEART')   #u'H\u2082ERO'
        tk.Tk.config(self,bg='white')
        tk.Tk.resizable(self,width=False, height=False)  
        self.protocol('WM_DELETE_WINDOW', self.exit) #

        self.user_id, self.id_type = args   
        self.user_dir = os.path.join(docs_dir_user,self.user_id + '\\')        
        self.user_dir_basic, self.user_dir_production, self.user_dir_demand, self.user_dir_transport, self.user_dir_optimization,self.user_dir_tool = misc.create_dir(self.user_dir)
        
        self.initialization()      
        
    def initialization(self):
        """
        Initialization
        """   

        self.c_style = custom.C_Style()
        self.c_style.ttk_style()

        self.create_menu()     
        self.create_title_label()
        self.create_tab_control()

        #some date
        #frame_class
        self.frame_class = {'Welcome':Welcome,'Basic_Information':Basic_Information,'H2_Production':H2_Production,'H2_Demand':H2_Demand,'H2_Transport':H2_Transport,'Optimization':Optimization}
        #Pages for each project
        self.project_page = {'Welcome':['Welcome'],'Basic_Information':['Basic_Information'],'H2_Production':['Basic_Information','H2_Production'],'H2_Demand':['Basic_Information','H2_Demand'],'H2_Production_Demand':['Basic_Information','H2_Production','H2_Demand'],
        'H2_Transport':['Basic_Information','H2_Production','H2_Demand','H2_Transport'],'Optimization':['Basic_Information','H2_Production','H2_Demand','H2_Transport','Optimization']} 
        #Pre-requistic pages for each page
        self.frame_1 = {'H2_Production':[],'H2_Demand':[],'H2_Transport':['H2_Production','H2_Demand'],'Optimization':['H2_Production','H2_Demand','H2_Transport']} 
        #As a pre-requistic page for other pages
        self.frame_2 = {'H2_Production':['H2_Transport','Optimization'],'H2_Demand':['H2_Transport','Optimization'],'H2_Transport':['Optimization'],'Optimization':[]} 
        #tab's state
        self.tabs_state = {'Welcome':False,'Basic_Information':False,'H2_Production':False,'H2_Demand':False,'H2_Transport':False,'Optimization':False}
        #tab's data create function
        self.tabs_data = {'Basic_Information':self.basic_information_data,'H2_Production':self.h2_production_data,'H2_Demand':self.h2_demand_data,'H2_Transport':self.h2_transport_data,'Optimization':self.optimization_data}
        #tab's dir
        self.tabs_dir = {'Basic_Information':self.user_dir_basic,'H2_Production':self.user_dir_production,'H2_Demand':self.user_dir_demand,'H2_Transport':self.user_dir_transport,'Optimization':self.user_dir_optimization}
        
        #Steps,steps have been done, all steps for each project
        self.steps = ['Choose countries and analysis years','Choose production technologies','Choose demand sectors','Choose transport options','Choose model','None']
        self.steps_done = []
        self.steps_all = {'Welcome':[0],'Basic_Information':[0,5],'H2_Production':[0,1,5],'H2_Production_Demand':[0,1,2,5],
        'H2_Demand':[0,2,5],'H2_Transport':[0,1,2,3,5],'Optimization':[0,1,2,3,4,5]}
        self.project = 'Welcome'  
        self.next_step = 'None'
        
        self.add_page('Welcome')    
        self.load_default()
        
    def create_menu(self):
        self.menubar = tk.Menu(self,font='25')
        # file menu
        self.filemenu = tk.Menu(self.menubar, tearoff=0,font=self.c_style.f3)
        self.menubar.add_cascade(label='File', menu=self.filemenu)
        self.filemenu.add_command(label='Open',command=self.open)  
        self.filemenu_s_new = tk.Menu(self.filemenu, tearoff=0,font=self.c_style.f3)       
        self.filemenu.add_cascade(label='New',menu = self.filemenu_s_new, underline=0)
        self.filemenu_s_new.add_command(label='H2 Production Cost',command= lambda: self.new_project('H2_Production'))
        self.filemenu_s_new.add_command(label='H2 Demand Projection',command=lambda:self.new_project('H2_Demand'))
        self.filemenu_s_new.add_command(label='H2 Transport Cost',command=lambda:self.new_project('H2_Transport'))
        self.filemenu_s_new.add_command(label='Optimization',command=lambda:self.new_project('Optimization'))
        self.filemenu.add_command(label='Close',command=self.close)
        self.filemenu.add_command(label='Save',command=self.save)
        self.filemenu.add_command(label='Save As', command=self.save_as) 
        self.filemenu.add_separator()    # add one line
        self.filemenu.add_command(label='Exit', command=self.exit)  
        # edit menu
        self.editmenu = tk.Menu(self.menubar, tearoff=0,font=self.c_style.f3)
        self.menubar.add_cascade(label='Edit', menu=self.editmenu)   
        self.editmenu_s_add = tk.Menu(self.editmenu, tearoff=0,font=self.c_style.f3)  
        self.editmenu.add_cascade(label='Add',menu = self.editmenu_s_add, underline=0)
        self.editmenu_s_add.add_command(label='H2_Production',command = lambda :self.add_page('H2_Production'))
        self.editmenu_s_add.add_command(label='H2_Demand',command = lambda :self.add_page('H2_Demand')) 
        self.editmenu_s_add.add_command(label='H2_Transport',command = lambda :self.add_page('H2_Transport'))
        self.editmenu_s_add.add_command(label='Optimization',command = lambda :self.add_page('Optimization'))
        self.editmenu_s_delete = tk.Menu(self.editmenu, tearoff=0,font=self.c_style.f3)  
        self.editmenu.add_cascade(label='Delete',menu = self.editmenu_s_delete, underline=0)        
        self.editmenu_s_delete.add_command(label='H2_Production',command = lambda :self.delete_page('H2_Production'))
        self.editmenu_s_delete.add_command(label='H2_Demand',command = lambda :self.delete_page('H2_Demand')) 
        self.editmenu_s_delete.add_command(label='H2_Transport',command = lambda :self.delete_page('H2_Transport'))
        self.editmenu_s_delete.add_command(label='Optimization',command = lambda :self.delete_page('Optimization'))
        # data menu
        self.datamenu = tk.Menu(self.menubar, tearoff=0,font=self.c_style.f3)
        self.menubar.add_cascade(label='DataBase', menu=self.datamenu)        
        self.datamenu.add_command(label='Update')
        # tool menu
        self.toolmenu = tk.Menu(self.menubar, tearoff=0,font=self.c_style.f3)
        self.menubar.add_cascade(label='Tool', menu=self.toolmenu)        
        self.toolmenu.add_command(label='Piecewise Linearization',command = lambda: self.tool('Piecewise_Linearization'))
        self.toolmenu.add_command(label='Water Electrolysis',command = lambda: self.tool('Water_Electrolysis'))
        self.toolmenu.add_command(label='Transport Sensitivity',command = lambda: self.tool('Transport_Sensitivity'))
        # help menu
        self.helpmenu = tk.Menu(self.menubar, tearoff=0,font=self.c_style.f3)
        self.menubar.add_cascade(label='Help', menu=self.helpmenu) 
        self.helpmenu.add_command(label='H2SC Structure',command = lambda :self.help(1))
        self.helpmenu.add_command(label='Tool Framework',command = lambda :self.help(2))        
        self.helpmenu.add_command(label='Tutorial',command = lambda :self.help(3))
        self.helpmenu.add_command(label='Abbreviations',command = lambda :self.help(4)) 
        # about menu
        self.aboutmenu = tk.Menu(self.menubar, tearoff=0,font=self.c_style.f3)
        self.menubar.add_cascade(label='About', menu=self.aboutmenu) 
        self.aboutmenu.add_command(label='SgEC',command = self.about_sgec)
        self.aboutmenu.add_command(label='HEART')        
        self.aboutmenu.add_command(label='NUS',command = self.about_nus)
        self.aboutmenu.add_command(label='ExxonMobil',command = self.about_exxon)      
        # pre-configuration
        self.help_root_exit=0
        self.tool_root_exit=0
        self.config(menu=self.menubar)
        self.menubar.entryconfig('Edit',state='disabled')
        self.menubar.entryconfig("DataBase",state='disabled')    
        self.menubar.entryconfig("Tool",state='disabled') 
        self.filemenu.entryconfig("Close",state='disabled')   
        self.filemenu.entryconfig("Save",state='disabled')
        self.filemenu.entryconfig("Save As",state='disabled')

    def create_title_label(self):      
        self.l_title_text = tk.StringVar()
        self.l_title = ttk.Label(self,textvariable = self.l_title_text,style='SgEC1.TLabel')   #  u'SgEC H\u2080ERO'  
        self.l_title_text.set('Hydrogen Economy Assessment & Resource Tool (HEART)')   # + u'(H\u2082ERO)'
        self.l_title.place(x=10,y=20,anchor="w")    

        self.title1 = ttk.Label(self,text = 'H',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        self.title1.place(x=10,y=20,anchor="w")     
        self.title2 = ttk.Label(self,text = 'E',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        self.title2.place(x=151,y=20,anchor="w")  
        self.title3 = ttk.Label(self,text = 'A',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        self.title3.place(x=286,y=20,anchor="w")  
        self.title4 = ttk.Label(self,text = 'R',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        self.title4.place(x=485,y=20,anchor="w")    
        self.title5 = ttk.Label(self,text = 'T',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        self.title5.place(x=620,y=20,anchor="w")    

        self.logo_image_file = tk.PhotoImage(file=docs_dir_figure + 'Logo.png') 
        self.logo = ttk.Label(self,image=self.logo_image_file)  #, bd=0height=40,width=280,bg='white',
        self.logo.place(x=1280,y=20,anchor="e")

    @misc.logit
    def create_tab_control(self):                
        self.tabControl = ttk.Notebook(self,style='SgEC1.TNotebook')     # Create Tab Control 
        self.tabs = {}
        self.tabControl.place(x=0,y=40,anchor="nw",width=1280,height=760)

    @misc.logit
    def add_page(self,page):
        """
        Add page and update edit menu, project type, and next step.
        """

        try:  # if Frame exists, directly add it back
            self.tabControl.add(self.tabs[page],text= page.replace('_',' '))
            self.tabs_state[page]=True 
        except KeyError:
            F = self.frame_class[page]
            tab = F(self.tabControl,self)
            self.tabControl.add(tab, text= page.replace('_',' '))
            self.tabs[page]=tab      
            self.tabs_state[page]=True   
        except tk.TclError:
            F = self.frame_class[page]
            tab = F(self.tabControl,self)
            self.tabControl.add(tab, text= page.replace('_',' '))
            self.tabs[page]=tab      
            self.tabs_state[page]=True      

        self.update_edit_menu() 
        self.update_project()
        self.update_next()

    @misc.logit
    def delete_page(self,page,B=None):
        """
        Delete page and update edit menu, project type, next step, and dashboard.
        Edit menus: only add or delete specific pages. Refer to update_edit_menu.
        """

        if B == None:
            B = messagebox.askyesnocancel('Warning','Want to permanently remove (Yes) or hide (No)?')
        if B == None:
            return
        elif B == True or B == False:
            try:
                self.tabControl.forget(self.tabs[page])
                if B == True:
                    self.tabs[page].destroy()
                    misc.remove_all_file(self.tabs_dir[page])   
                    self.tabs_data[page]()  # initialize user data regarding to this page
                    
                self.tabs_state[page]=False  
                del self.tabs[page]
                self.update_edit_menu()
                self.update_project()
                self.update_next() 
            except KeyError:
                messagebox.showinfo('Warning','Not Exist!')

    def new_project(self,project): 
        """
        Create an new project according to project type
        """

        self.l_title_text.set('HEART')#u'H\u2082ERO'
        self.title1.destroy()
        self.title2.destroy()
        self.title3.destroy()
        self.title4.destroy()
        self.title5.destroy()
        self.create_user_data()   # either create new data or loading data from loaded project

        self.project = project
        self.project_type = tk.StringVar()
        self.label_proj = ttk.Label(self,textvariable = self.project_type,style='SgEC3.TLabel')   #  u'SgEC H\u2080ERO'
        self.project_type.set('Project: ' + self.project.replace('_',' '))
        self.label_proj.place(x=200,y=20,anchor="w")     

        self.project_next = tk.StringVar()
        self.label_next  = ttk.Label(self,textvariable = self.project_next ,style='SgEC5.TLabel')   #  u'SgEC H\u2080ERO'
        self.project_next.set('--> ')
        self.label_next.place(x=500,y=20,anchor="w")     
        self.delete_page('Welcome',False)
        self.update_menu()   
        for F in self.project_page[project]:
            self.add_page(F)
        self.tabControl.select(self.tabs[self.project_page[project][0]]) #Open the page of basic information

    def update_menu(self):  
        """
        update menu after creating a new project or closing a projcet and returning to Welcome page.
        """      

        self.filemenu.entryconfig("New",state='disable' if self.project !='Welcome' else 'normal')
        self.filemenu.entryconfig("Open",state='disable' if self.project !='Welcome' else 'normal')        
        self.menubar.entryconfig('Edit',state='normal' if self.project !='Welcome' else 'disable')
        self.menubar.entryconfig('Tool',state='normal' if self.project !='Welcome' else 'disable')
        self.filemenu.entryconfig('Close',state='normal' if self.project !='Welcome' else 'disable')
        self.filemenu.entryconfig("Save",state='normal' if self.project !='Welcome' else 'disable')
        self.filemenu.entryconfig("Save As",state='normal' if self.project !='Welcome' else 'disable')
   
    def update_edit_menu(self):
        """
        Change the state of edit menu for pages.
        """

        for page in ('H2_Production','H2_Demand','H2_Transport','Optimization'):
            try:
                add = True
                delete =False 
                if self.frame_1[page] != []:
                    t = [self.tabs_state[i] for i in self.frame_1[page]]
                    add = all(t)   
                if self.frame_2[page] != []:
                    t = [self.tabs_state[i] for i in self.frame_2[page]]
                    delete = any(t)  
                if add ==True and self.tabs_state[page] == False:  # cannot add existing page and cannot add page without certain pages 
                    self.editmenu_s_add.entryconfig(page,state='normal')    
                else:
                    self.editmenu_s_add.entryconfig(page,state='disable')   
                if delete == False and self.tabs_state[page] == True: #cannot delete non-existing page and cannot delete page with certain pages
                    self.editmenu_s_delete.entryconfig(page,state='normal')
                else:
                    self.editmenu_s_delete.entryconfig(page,state='disable')                  
            except KeyError:
                pass 

    def update_project(self):
        for p in self.project_page:
            t = [self.tabs_state[i] for i in self.project_page[p]]
            if all(t) == True:
                self.project = p
                misc.rewrite_txt(self.user_dir + 'ProjectType.txt','This is a project of ' +'"' + self.project +'"')

    def update_next(self):
        for n in self.steps_all[self.project]:
            if n in self.steps_done:
                pass
            else:
                self.next_step = self.steps[n]
                break
        try: # update dashboard
            self.project_type.set('Project: ' + self.project.replace('_',' '))
            self.project_next.set('--> ' + self.next_step)
        except AttributeError:
            pass

    def update_steps_done(self):
        """
        For Frames to use, and update dashboard
        """

        self.steps_done = []
        if self.user_locations != [] and self.user_t != [] and 0 not in self.steps_done:
            self.steps_done.append(0)
        if self.user_production != [] and 1 not in self.steps_done:
            self.steps_done.append(1)
        if self.user_demand != [] and 2 not in self.steps_done:
            self.steps_done.append(2)
        if self.user_transport != [] and 3 not in self.steps_done:
            self.steps_done.append(3)
        self.update_next()
        self.project_next.set('--> ' + self.next_step)

    def open(self):
        """
        Open previous project by loading data from ZIP file to user path.
        And create a project according to project type.
        User data will be automatically loaded. 
        """

        filename = tk.filedialog.askopenfilename(title='Open a Project') #initia, initialfile=self.user_id,filetypes=[('ZIP','*.zip'),('TAR','*.tar'),('TARGZ','*.tar.gz')]
        if filename != '':
            misc.remove_all_file(self.user_dir)   # remove all files in user_dir
            misc.unpack(filename,self.user_dir)    # unpack files to user_dir 
            content = misc.read_txt(self.user_dir + 'ProjectType.txt')
            for key in self.project_page:
                if key in content:
                    p = key
                    break
            self.new_project(p)
        
    def close(self,B=None):
        """
        Close current project, and ask to save, return to Welcome page
        """

        a = messagebox.askyesnocancel('Warning','Want to save before closing current project?') if B == None else False
        if a == False:
            for key in list(self.tabs.keys()):
                self.delete_page(key,True)
            self.add_page('Welcome')
            self.update_menu()
            self.label_proj.destroy()
            self.label_next.destroy()
        elif a == True:
            saved = self.save_as() 
            if saved:
                self.close(False)          
        else: #a == None
            pass

    def save(self):
        pass

    def save_as(self):
        """
        Pack all data in user path as ZIP file
        """

        filename = tk.filedialog.asksaveasfilename(title='Save as New Project', initialfile=self.user_id,filetypes=[('ZIP','.zip'),('TAR','.tar'),('TAR.GZ','.tar.gz')], defaultextension='*.zip' ) #,initialdir=initialdir, initialfile=initialfile, 
        if filename != '':
            misc.pack(self.user_dir,filename) 
            return True 

    def exit(self,a=False):
        """
        Close APP, ask to save
        """

        if self.project != 'Welcome' and self.project != None:
            a = messagebox.askyesnocancel('Warning','Want to save before exit APP?')
        if a == False:
            misc.remove_all_file(self.user_dir)               
            self.destroy() #self.quit()        
        elif a == True:
            saved = self.save_as()
            if saved:         
                misc.remove_all_file(self.user_dir)                      
                self.destroy() #self.quit()     destrory will destroy all widget including toplevel such as tool or help GUI.             
        else: #a == None
            pass

    def tool(self,tab):
        """
        Create a Top level of Tool Interface and select pages
        """

        try:
            if self.tool_root.winfo_exists() == True:
                self.tool_root.wm_deiconify()    
            else:
                self.tool_root = gui_tool.AppGUI_tool(self)              
        except AttributeError:
            self.tool_root = gui_tool.AppGUI_tool(self)  
           
        self.tool_root.tabControl.select(self.tool_root.tabs[tab])

        self.tool_root.mainloop()

    def help(self,tab,event=None): 
        """
        Create a toplevel of Help Interface and select pages
        """

        try:
            if self.help_root.winfo_exists() == True:
                self.help_root.wm_deiconify() 
            else:
                self.help_root = gui_help.AppGUI_help(self)       
        except AttributeError:
            self.help_root = gui_help.AppGUI_help(self)  
                  
        if tab == 1:
            self.help_root.tabControl.select(self.help_root.tab1)
        elif tab == 2:
            self.help_root.tabControl.select(self.help_root.tab2)
        elif tab == 3:
            self.help_root.tabControl.select(self.help_root.tab3)
        else:
            self.help_root.tabControl.select(self.help_root.tab4)
        
        self.help_root.mainloop()
    
    def about_nus(self):
        webbrowser.open("http://www.nus.edu.sg/", new=0)

    def about_sgec(self):
        webbrowser.open("https://sgec.sg/", new=0)

    def about_exxon(self):
        webbrowser.open("https://www.exxonmobilchemical.com/en/", new=0)


    def load_default(self): #loading default data from Default File, named as default_X. 
        #default set
        self.default_c,self.default_g,self.default_p,self.default_e,self.default_i,self.default_t,self.default_d,self.default_e_ng,self.default_e_coal,self.default_e_biomass,self.default_e_lcoe = misc.read_set(docs_dir_default + 'DefaultSets.csv')                           
        self.grayp,self.bluep,self.greenp,self.graye,self.bluee,self.greene = misc.read_green_gray_blue(docs_dir_default + 'GrayBlueGreen.csv')
        self.ptoe = misc.read_csv(docs_dir_default + 'PtoE.csv')  
        self.ctog = misc.read_csv(docs_dir_default + 'CtoG.csv')  
        self.default_gcountry=misc.read_csv(docs_dir_default + 'GCountry.csv')
        self.default_b_y=int(self.default_t[0])
        self.default_e_y=int(self.default_t[-1])
        self.default_t=np.arange(self.default_b_y,self.default_e_y+1,1)
        self.default_t_s = [str(i) for i in self.default_t]
        # default electricity, energy, co2ds, lf, dd, etc
        self.default_lf = misc.read_csv(docs_dir_default + 'DefaultLF.csv')         
        self.default_energyp_all = misc.read_csv(docs_dir_default + 'DefaultEnergyp_All.csv',method=2)  
        self.default_energyp_ng = misc.read_csv(docs_dir_default + 'Defaultenergyp_NG.csv',method=2)  
        self.default_energyp_coal = misc.read_csv(docs_dir_default + 'Defaultenergyp_Coal.csv',method=2)  
        self.default_energyp_biomass = misc.read_csv(docs_dir_default + 'Defaultenergyp_Biomass.csv',method=2)  
        self.default_energyp_lcoe = misc.read_csv(docs_dir_default + 'Defaultenergyp_LCOE.csv',method=2)  

        self.default_electricity = misc.read_csv(docs_dir_default + 'DefaultElectricity.csv')  
        self.default_electricity_cf = misc.read_csv(docs_dir_default + 'DefaultElectricityCF.csv')         
        self.default_ct = misc.read_csv(docs_dir_default + 'DefaultCT.csv')
        self.default_co2ds = misc.read_csv(docs_dir_default + 'DefaultCO2DS.csv')
        self.default_fps = misc.read_csv(docs_dir_default + 'DefaultFPS.csv')
        self.default_fpt = misc.read_csv(docs_dir_default + 'DefaultFPT.csv')

        self.alldata = {'default_lf':self.default_lf,'default_fps':self.default_fps}
  
        #default production technologies
        self.default_we = misc.read_csv(docs_dir_default + 'DefaultWE.csv')       
        self.default_h2p= misc.read_csv(docs_dir_default + 'DefaultH2P.csv',method=3)
        self.default_h2p_g= self.default_h2p.reset_index(drop=False)  
        self.default_h2p_g= self.default_h2p_g.rename(columns={'pei':'gpei'})
        self.default_h2p_g= self.default_h2p_g.set_index('gpei',drop=True)  # for loading
        self.default_h2pcr= misc.read_csv(docs_dir_default + 'DefaultH2PCR.csv',method=3)
        self.default_h2pei= misc.read_csv(docs_dir_default + 'DefaultH2PEI.csv',method=3)
        #default demand, historical energy data, projection setting
        self.default_h2de = misc.read_csv(docs_dir_default + 'DefaultH2DE.csv') 
        self.default_his_energy = misc.read_csv(docs_dir_default + 'DefaultHISEnergy.csv')  
        self.default_proj_set = misc.read_csv(docs_dir_default + 'DefaultProjectSetting.csv')
        self.default_proj_set_c = self.default_proj_set.reset_index(drop=False)  
        self.default_proj_set_c = self.default_proj_set_c.rename(columns={'d':'cd'})
        self.default_proj_set_c = self.default_proj_set_c.set_index('cd',drop=True)  # for loading

        #default transport related data
        self.default_dd = misc.read_csv(docs_dir_default + 'DefaultDD.csv',method=2)    

        self.default_trans = misc.read_csv(docs_dir_default + 'DefaultTransmission.csv')
        self.default_trans_i = self.default_trans.index.tolist()
        self.default_dist = misc.read_csv(docs_dir_default + 'DefaultDistribution.csv')
        self.default_dist_i = self.default_dist.index.tolist()

        self.default_pathway = misc.read_csv(docs_dir_default + 'DefaultPathway.csv')
        self.default_path = misc.read_csv(docs_dir_default + 'DefaultPath.csv')
        self.default_endu=misc.read_csv(docs_dir_default + 'DefaultEndU.csv') 
        self.default_terminal=misc.read_csv(docs_dir_default + 'DefaultTerminal.csv')
        self.default_storage=misc.read_csv(docs_dir_default + 'DefaultStorage.csv')
        self.default_endu_i = np.unique(self.default_path.iloc[:,10].values)
        
        self.default_et = misc.read_csv(docs_dir_default + 'DefaultET.csv')
        self.default_it = misc.read_csv(docs_dir_default + 'DefaultIT.csv')

        self.default_et_c= self.default_et.reset_index(drop=False)  
        self.default_et_c= self.default_et_c.rename(columns={'i':'ci'})
        self.default_et_c= self.default_et_c.set_index('ci',drop=True)  # for loading        
        self.default_it_c= self.default_it.reset_index(drop=False)  
        self.default_it_c= self.default_it_c.rename(columns={'i':'ci'})
        self.default_it_c= self.default_it_c.set_index('ci',drop=True)  # for loading     
        
        self.et_dict = {}
        self.it_dict = {}
        for i in self.default_trans_i:
            temp = []
            for j in self.default_et.index.tolist():
                t = tuple(j.split('_'))
                if i in t[-1]:
                    temp.append(j)
                    self.et_dict[i]= temp
        
        for i in self.default_trans_i:
            temp2 = [] 
            for j in self.default_it.index.tolist():
                t = tuple(j.split('_'))
                if i in t[0]:
                    temp2.append(j)
                    self.it_dict[i]= temp2
       
    def create_user_data(self): 
        """
        Create/Load user data, named as user_X.
        When loading a project, user data file exists in the path.
        User data will be read, otherwise, blank data will be created.  
        """

        self.basic_information_data()
        self.h2_production_data()
        self.h2_demand_data()
        self.h2_transport_data()
        self.optimization_data()
        
    def basic_information_data(self):
        # time set
        self.user_b_y = 2021
        self.user_e_y = 2050
        self.user_t=np.arange(self.user_b_y,self.user_e_y+1,1)
        self.user_t_s=[str(i) for i in self.user_t]
        
        self.user_lf = misc.read_csv(self.user_dir_basic + 'user_lf.csv',default = self.default_lf)
        self.user_energyp_all = misc.read_csv(self.user_dir_basic + 'user_energyp_all.csv',default = self.default_energyp_all)
        self.user_energyp_ng = misc.read_csv(self.user_dir_basic + 'user_energyp_ng.csv',default = self.default_energyp_ng)
        self.user_energyp_coal = misc.read_csv(self.user_dir_basic + 'user_energyp_coal.csv',default = self.default_energyp_coal)
        self.user_energyp_biomass = misc.read_csv(self.user_dir_basic + 'user_energyp_biomass.csv',default = self.default_energyp_biomass)
        self.user_energyp_lcoe = misc.read_csv(self.user_dir_basic + 'user_energyp_lcoe.csv',default = self.default_energyp_lcoe)
        
        self.user_electricity = misc.read_csv(self.user_dir_basic + 'user_electricity.csv',default = self.default_electricity)
        self.user_electricity_cf = misc.read_csv(self.user_dir_basic + 'user_electricity_cf.csv',default = self.default_electricity_cf)
        self.user_ct = misc.read_csv(self.user_dir_basic + 'user_ct.csv',default = self.default_ct)
        self.user_co2ds = misc.read_csv(self.user_dir_basic + 'user_co2ds.csv',default = self.default_co2ds)
        self.user_fps = misc.read_csv(self.user_dir_basic + 'user_fps.csv',default = self.default_fps)
        self.user_fpt = misc.read_csv(self.user_dir_basic + 'user_fpt.csv',default = self.default_fpt)
        # country set
        self.user_locations = self.user_lf.index.tolist() 
        self.user_gcountry = misc.read_csv(self.user_dir_basic + 'user_gcountry.csv',default = self.default_gcountry)
        # self.user_locations = self.default_c if self.user_locations == [] else self.user_locations

    def h2_production_data(self):
        #user production technologies
        self.user_we =  misc.read_csv(self.user_dir_production + 'user_we.csv',default = self.default_we)
        self.user_h2p =  misc.read_csv(self.user_dir_production + 'user_h2p.csv',default = self.default_h2p_g)
        self.user_h2pcr =  misc.read_csv(self.user_dir_production + 'user_h2pcr.csv',default = self.default_h2pcr)    
        self.user_h2pei = misc.read_csv(self.user_dir_production + 'user_h2pei.csv',default = self.default_h2pei)

        self.user_production = self.user_h2p.index.tolist()
        self.user_production_pe = []        
        self.user_production_countries = []  

        self.user_production_cost = pd.DataFrame(columns=['cpe','CAPEX','FXOPEX','VAOPEX','CARBONT','CARBOND','H2COST'])
        self.user_production_cost.set_index('cpe',inplace=True)
        self.user_production_cost_2 = pd.DataFrame(columns=['cpe','CAPEX','FXOPEX','VAOPEX','CARBONT','CARBOND','H2COST'])
        self.user_production_cost_2.set_index('cpe',inplace=True)   

    def h2_demand_data(self):    
        #user demand
        self.user_h2de = misc.read_csv(self.user_dir_demand + 'user_h2de.csv',default = self.default_h2de) # only selected 
        self.user_h2de_all = misc.read_csv(self.user_dir_demand + 'user_h2de_all.csv',default = self.default_h2de) # all 
        self.user_proj_set = misc.read_csv(self.user_dir_demand + 'user_proj_set.csv',default = self.default_proj_set_c) #

        self.user_demand = self.user_h2de.index.tolist()
        self.user_demand_countries = []

    def h2_transport_data(self):   
        #user transport 
        self.user_it = misc.read_csv(self.user_dir_transport + 'user_it.csv',default = self.default_it_c)    
        self.user_et = misc.read_csv(self.user_dir_transport + 'user_et.csv',default = self.default_et_c)    

        self.user_dd = misc.read_csv(self.user_dir_transport + 'user_dd.csv',default = self.default_dd)    
        
        self.user_path = misc.read_csv(self.user_dir_transport + 'user_path.csv',default = self.default_path)    
        self.user_path_iii = self.user_path.index.tolist()

        self.user_trans = misc.read_csv(self.user_dir_transport + 'user_trans.csv',default = self.default_trans) 
        self.user_trans_i = self.user_trans.index.tolist()
        self.user_dist = misc.read_csv(self.user_dir_transport + 'user_dist.csv',default = self.default_dist) 
        self.user_dist_i = self.user_dist.index.tolist()
        self.user_endu= misc.read_csv(self.user_dir_transport + 'user_endu.csv',default = self.default_endu) 
        self.user_endu_i_ii = self.user_endu.index.tolist()
        self.user_terminal= misc.read_csv(self.user_dir_transport + 'user_terminal.csv',default = self.default_terminal)  
        self.user_terminal_i_ii = self.user_terminal.index.tolist()
        self.user_storage = misc.read_csv(self.user_dir_transport + 'user_storage.csv',default = self.default_storage) 
        self.user_storage_i = self.user_storage.index.tolist()

        default1 = pd.DataFrame(columns=['pathway','Production','ExportT','Transmission','ImportT','Distribution','EndUser','Production1','ExportT1','Transmission1','ImportT1','Distribution1','EndUser1'])
        default1.set_index('pathway',inplace=True)
        self.user_transport_cost = misc.read_csv(self.user_dir_transport + 'user_h2transportcost.csv',default = default1) 
        self.user_transport = self.user_transport_cost.index.tolist()

    def optimization_data(self):
        pass

"""
Welcome_Page frame as Class
"""

class Welcome(ttk.Frame):

    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
                      
        self.lable1 = ttk.Label(self,text='H2SC Structure...',style='SgEC1.TLabel')    
        self.lable1.place(x=320,y=40,anchor="n")        
        self.structure_file = tk.PhotoImage(file=docs_dir_figure + 'Structure2.png') 
        self.structure = ttk.Label(self,image=self.structure_file)  #, bd=0height=40,width=280,bg='white',
        self.structure.place(x=320,y=80,anchor="n")
        self.lable2 = ttk.Label(self,text='About HEART...',style='SgEC1.TLabel')    # + u'H\u2082ERO...'
        self.lable2.place(x=960,y=40,anchor="n")    
        self.framework_file = tk.PhotoImage(file=docs_dir_figure + 'Framework2.png') 
        self.framework = ttk.Label(self,image=self.framework_file)  #, bd=0height=40,width=280,bg='white',
        self.framework.place(x=960,y=80,anchor="n")

        self.structure.bind('<Button-1>',lambda event:controller.help(1,event))
        self.framework.bind('<Button-1>',lambda event:controller.help(2,event))

        self.lable3 = ttk.Label(self,text="What's New?",style='SgEC1.TLabel')    
        self.lable3.place(x=320,y=450,anchor="n")    

        whatsnew='The major updates in this version:' + '\n' + \
            'See Summary of Expansions, Updates, and Results in HEART 2020 (.pdf) ' + '\n' + \
            'Or Website for details' + '\n' +\
            'Bug fixes to make HEART more reliable' + '\n' + \
            '  ' + '\n'+ '\n'+ \
            '  '
        self.news = scrolledtext.ScrolledText(self,font=self.c_style.f3)    
        self.news.place(x=120,y=500,anchor="nw",height=200,width=400)  
        self.news.insert('end',whatsnew)
        self.news["state"] = 'disable'

        self.lable4 = ttk.Label(self,text='Getting Started...',style='SgEC1.TLabel')    
        self.lable4.place(x=960,y=450,anchor="n")    

        self.button1 = ttk.Button(self,text='H2 Production Cost',style='SgEC4.TButton',command= lambda: controller.new_project('H2_Production'))    
        self.button1.place(x=750,y=500,anchor="nw",width=200)   
        self.button2 = ttk.Button(self,text='H2 Demand Projection',style='SgEC4.TButton',command=lambda:controller.new_project('H2_Demand'))    
        self.button2.place(x=980,y=500,anchor="nw",width=200)   
        self.button3 = ttk.Button(self,text='H2 Transport Cost',style='SgEC4.TButton',command=lambda:controller.new_project('H2_Transport'))    
        self.button3.place(x=750,y=550,anchor="nw",width=200)   
        self.button4 = ttk.Button(self,text='Optimization',style='SgEC4.TButton',command=lambda:controller.new_project('Optimization'))    
        self.button4.place(x=980,y=550,anchor="nw",width=200)   
        self.button5 = ttk.Button(self,text='Turn to Tutorial',style='SgEC4.TButton',command = lambda:controller.help(3))    
        self.button5.place(x=750,y=600,anchor="nw",width=200)   
        self.button6 = ttk.Button(self,text='Turn to Abbreviation',style='SgEC4.TButton',command= lambda:controller.help(4))    
        self.button6.place(x=980,y=600,anchor="nw",width=200)           
        self.button7 = ttk.Button(self,text='Documents',style='SgEC4.TButton')    
        self.button7.place(x=750,y=650,anchor="nw",width=200)   
        self.button8 = ttk.Button(self,text='Support',style='SgEC4.TButton')    
        self.button8.place(x=980,y=650,anchor="nw",width=200)          

"""
Basic_Information frame as Class
"""

class Basic_Information(ttk.Frame):
    def __init__(self, parent, controller): #parent: where to put this Frame, controller: who is controlling this Frame
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        # #create a scrollable_frame
        self.canvas = tk.Canvas(self)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas,width=1280,height=3000,style='SgEC.TFrame')
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.place(x=0,y=0,width=1280,height=750)#
        self.scrollbar.pack(side="right", fill="y")

        # self.scrollable_frame = misc.ScrollableFrame(self,1280, 3000, 750)
        
        self.frame_main = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=900, height =200)

        self.FM_label_be_y = ttk.Label(self.frame_main,text='Analysis Years',style='SgEC2.TLabel')    
        self.FM_label_be_y.place(x=20,y=5,anchor="nw")                     
        self.analysis_years = tk.StringVar()
        self.analysis_years.set(str(controller.user_b_y) +'-'+ str(controller.user_e_y))
        self.FM_entry_be_y = ttk.Entry(self.frame_main,textvariable=self.analysis_years,font=self.c_style.f3)    
        self.FM_entry_be_y.place(x=150,y=5,anchor="nw",width=100)       
        self.FM_entry_be_y.bind('<Return>', lambda event:self.update_t(event,controller))    
        
        self.FM_lable1 = ttk.Label(self.frame_main,text='Country',style='SgEC2.TLabel')    
        self.FM_lable1.place(x=20,y=55,anchor="nw")    
        self.FM_cbb_country = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox') 
        self.FM_cbb_country["values"]=controller.default_c
        self.FM_cbb_country.place(x=100,y=55,anchor="nw",width=140)     
        self.FM_cbb_country.bind("<<ComboboxSelected>>",lambda event:self.refresh_cbb_location(event,item=self.FM_cbb_country.get(),controller=controller))
        
        self.FM_lable_location = ttk.Label(self.frame_main,text='Location',style='SgEC2.TLabel')    
        self.FM_lable_location.place(x=20,y=105,anchor="nw")    
        self.FM_cbb_location = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox') 
        self.FM_cbb_location.place(x=100,y=105,anchor="nw",width=140)     
        self.FM_cbb_location.bind("<<ComboboxSelected>>",lambda event:self.user_locations_add(event,location=self.FM_cbb_location.get(),country=self.FM_cbb_country.get(),controller=controller))
        self.FM_cbb_location.bind('<Return>', lambda event:self.user_locations_add(event,location=self.FM_cbb_location.get(),country=self.FM_cbb_country.get(),controller=controller))   
      
        self.FM_button_add = ttk.Button(self.frame_main,text='Add',style='SgEC3.TButton',command= lambda :self.user_locations_add(event=None,location=self.FM_cbb_location.get(),country=self.FM_cbb_country.get(),controller=controller))    
        self.FM_button_add.place(x=250,y=35,anchor="nw",width=100)
        self.FM_button_delete = ttk.Button(self.frame_main,text='Delete',style='SgEC3.TButton',command= lambda :self.user_locations_delete(controller))    
        self.FM_button_delete.place(x=250,y=70,anchor="nw",width=100)
        self.FM_button_deleteall = ttk.Button(self.frame_main,text='Delete All',style='SgEC3.TButton',command= lambda :self.user_locations_clear(controller))    
        self.FM_button_deleteall.place(x=250,y=105,anchor="nw",width=100)
        
        self.display_option = tk.IntVar()
        self.display_option.set(3)
        self.FM_rb_1 = ttk.Radiobutton(self.frame_main, text='Single', variable=self.display_option,value=1,style='SgEC.TCheckbutton')
        self.FM_rb_1.place(x=380,y=35,anchor="nw") 
        self.FM_rb_2 = ttk.Radiobutton(self.frame_main, text='Multiple', variable=self.display_option,value=2,style='SgEC.TCheckbutton')
        self.FM_rb_2.place(x=380,y=70,anchor="nw") 
        self.FM_rb_3 = ttk.Radiobutton(self.frame_main, text='Dispaly All', variable=self.display_option,value=3,style='SgEC.TCheckbutton')
        self.FM_rb_3.place(x=380,y=105,anchor="nw") 
        self.FM_rb_3.bind('<Button-1>', lambda event:self.refresh_tables(controller,selected=None))   
      
        self.FM_frame_gc = misc.FrameTreeButton(self.frame_main,width=400,height=170,text='Selected Locations') 
        self.FM_frame_gc.place(x=490,y=0,anchor="nw") 
        self.FM_tree_gc = self.FM_frame_gc.tree
        self.FM_tree_gc.bind('<<TreeviewSelect>>',lambda event:self.FM_tree_cg_selected(event,controller))    

        #frame LF
        self.frame_lf = misc.FrameTreeButton(self.scrollable_frame,width=300,height=200,text='Financial',import_c=lambda:self.import_file_lf(controller)) 
        self.frame_lf.place(x=940,y=10,anchor="nw") 
        self.FLF_tree = self.frame_lf.tree
        self.FLF_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FLF_tree,100,100,self.revise_lf,controller))    

        #frame GEP grid electricity price
        self.frame_ep = misc.FrameTreeButton(self.scrollable_frame,width=1220,height=200,text='Grid Electricity Price, $/MWh',import_c=lambda:self.import_file_electricity(controller)) 
        self.frame_ep.place(x=20,y=220,anchor="nw") 
        self.FEP_tree = self.frame_ep.tree
        self.FEP_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FEP_tree,100,100,self.revise_electricity,controller))    

        #frame GEF grid emissions factor 
        self.frame_GEF = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Grid Electricity Emissions factor, kg CO2/kWh',import_c=lambda:self.import_file_electricity_cf(controller))
        self.frame_GEF.place(x=20,y=430,anchor="nw") 
        self.FGEF_tree=self.frame_GEF.tree
        self.FGEF_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FGEF_tree,100,100,self.revise_electricity_cf,controller))    

        #frame NG price 
        self.frame_NG = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Natural Gas price, $/MWh',import_c=lambda:self.import_file_energyp_ng(controller))
        self.frame_NG.place(x=20,y=640,anchor="nw") 
        self.FNG_tree= self.frame_NG.tree
        self.FNG_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FNG_tree,200,100,self.revise_energyp_ng,controller))    

        #frame Coal price 
        self.frame_Coal = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Coal price, $/MWh',import_c=lambda:self.import_file_energyp_coal(controller))
        self.frame_Coal.place(x=20,y=850,anchor="nw") 
        self.FCoal_tree= self.frame_Coal.tree
        self.FCoal_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FCoal_tree,200,100,self.revise_energyp_coal,controller))    

        #frame Biomass price 
        self.frame_Biomass = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Biomass price, $/MWh',import_c=lambda:self.import_file_energyp_biomass(controller))
        self.frame_Biomass .place(x=20,y=1060,anchor="nw") 
        self.FBiomass_tree= self.frame_Biomass.tree
        self.FBiomass_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FBiomass_tree,200,100,self.revise_energyp_biomass,controller))    

        #frame LCOE of renewables
        self.frame_LCOE = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='LCOE of renewables, $/MWh',import_c=lambda:self.import_file_energyp_lcoe(controller))
        self.frame_LCOE .place(x=20,y=1270,anchor="nw") 
        self.FLCOE_tree= self.frame_LCOE.tree
        self.FLCOE_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FLCOE_tree,200,100,self.revise_energyp_lcoe,controller))    

        #frame carbon tax
        self.frame_CT = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Carbon tax, $/t CO2',import_c=lambda:self.import_file_ct(controller))
        self.frame_CT.place(x=20,y=1480,anchor="nw") 
        self.FCT_tree=self.frame_CT.tree          
        self.FCT_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FCT_tree,100,100,self.revise_ct,controller))    

        #frame7 CO2DS
        self.frame_CO2DS = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='CO2 Delivery & Sequstration Cost, $/t CO2',import_c=lambda:self.import_file_co2ds(controller))
        self.frame_CO2DS.place(x=20,y=1690,anchor="nw") 
        self.FCO2DS_tree=self.frame_CO2DS.tree
        self.FCO2DS_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FCO2DS_tree,100,100,self.revise_co2ds,controller))                        

        #frame FPT 
        self.frame_FPT = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Fuel price of trucking, $/MWh',import_c=lambda:self.import_file_fpt(controller))
        self.frame_FPT.place(x=20,y=1900,anchor="nw") 
        self.FFPT_tree=self.frame_FPT.tree
        self.FFPT_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FFPT_tree,100,100,self.revise_fpt,controller))                        

        #frame FPS
        self.frame_FPS = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =200, text='Fuel price of shipping, $/MWh',import_c=lambda:self.import_file_fps(controller))
        self.frame_FPS.place(x=20,y=2110,anchor="nw") 
        self.FFPS_tree=self.frame_FPS.tree
        self.FFPS_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FFPS_tree,100,100,self.revise_fps,controller))                        

        self.selected_locations_cb = {}     #selected countries checkbotton 
        self.selected_locations_cb_b = {}   #selected countries checkbotton botton to delete entire frame
        self.selected_locations_cb_v = {}  #selected countries checkbotton value
        self.selected_locations_f = {}   #selected countries checkbotton frame
     
        # #frame1
        # self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        # self.frame1.place(x=20,y=2500,anchor="nw",width=900, height =200) 
        # self.F1_lable0 = ttk.Label(self.frame1,text='Country',style='SgEC2.TLabel')    
        # self.F1_lable0.place(x=10,y=5,anchor="nw")    
        # self.F1_cbb1 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox') 
        # self.F1_cbb1["values"]=controller.default_c
        # self.F1_cbb1.place(x=90,y=5,anchor="nw",width=100)     
        # self.F1_cbb1.bind("<<ComboboxSelected>>",lambda event:self.selected_locations_add(event,item=self.F1_cbb1.get(),controller=controller))
        # #frame1_1
        # self.frame1_1 = ttk.LabelFrame(self.frame1, text='Country Set',style='SgEC.TLabelframe')
        # self.frame1_1.place(x=10,y=35,anchor="nw",width=880, height =130)
        # self.F1_button0 = ttk.Button(self.frame1_1,text='Clear all',style='SgEC3.TButton',command= lambda :self.selected_locations_clear(controller))    
        # self.F1_button0.place(x=875,y=5,anchor="se",width=100)

        self.loading_from_project(controller)

    def loading_from_project(self,controller):

        tree.treeview_show(self.FM_tree_gc,controller.user_gcountry,200,200)
        self.refresh_tables(controller)
        #update
        self.update_selected_energy(controller)
        #update tables
        # self.update_tables(controller)
        # self.update_energyp_all(controller)
        #update page
        self.update_user_locations_pages(controller)

    def refresh_cbb_location(self,event,item,controller):
        self.FM_cbb_location.delete(0, "end")
        temp = list(set(controller.ctog.loc[item].tolist()))
        if np.nan in temp:
            temp.remove(np.nan) # remove NaN
        self.FM_cbb_location['values']= temp

    def revise_lf(self,controller,row,column,new_value):
        controller.user_lf.loc[row,column] = float(new_value)
        controller.user_lf.to_csv(controller.user_dir_basic+'user_lf.csv')
        
    def revise_electricity(self,controller,row,column,new_value):
        controller.user_electricity.loc[row,column] = float(new_value)
        controller.user_electricity.to_csv(controller.user_dir_basic+'user_electricity.csv')

    def revise_electricity_cf(self,controller,row,column,new_value):
        controller.user_electricity_cf.loc[row,column] = float(new_value)
        controller.user_electricity_cf.to_csv(controller.user_dir_basic+'user_electricity_cf.csv')

    def revise_ct(self,controller,row,column,new_value):
        controller.user_ct.loc[row,column] = float(new_value)
        controller.user_ct.to_csv(controller.user_dir_basic+'user_ct.csv')

    def revise_energyp_ng(self,controller,row,column,new_value):
        controller.user_energyp_ng.loc[row,column] = float(new_value)
        controller.user_energyp_ng.to_csv(controller.user_dir_basic+'user_energyp_ng.csv')

    def revise_energyp_coal(self,controller,row,column,new_value):
        controller.user_energyp_coal.loc[row,column] = float(new_value)
        controller.user_energyp_coal.to_csv(controller.user_dir_basic+'user_energyp_coal.csv')

    def revise_energyp_biomass(self,controller,row,column,new_value):
        controller.user_energyp_biomass.loc[row,column] = float(new_value)
        controller.user_energyp_biomass.to_csv(controller.user_dir_basic+'user_energyp_biomass.csv')

    def revise_energyp_lcoe(self,controller,row,column,new_value):
        controller.user_energyp_lcoe.loc[row,column] = float(new_value)
        controller.user_energyp_lcoe.to_csv(controller.user_dir_basic+'user_energyp_lcoe.csv')

    def revise_co2ds(self,controller,row,column,new_value):
        controller.user_co2ds.loc[row,column] = float(new_value)
        controller.user_co2ds.to_csv(controller.user_dir_basic+'user_co2ds.csv')

    def revise_fps(self,controller,row,column,new_value):
        controller.user_fps.loc[row,column] = float(new_value)
        controller.user_fps.to_csv(controller.user_dir_basic+'user_fps.csv')

    def revise_fpt(self,controller,row,column,new_value):
        controller.user_fpt.loc[row,column] = float(new_value)
        controller.user_fpt.to_csv(controller.user_dir_basic+'user_fpt.csv')

    def update_tables(self,controller):
        self.search_default_lf(controller)
        self.search_default_electricity(controller)
        self.search_default_electricity_cf(controller)
        self.search_default_ct(controller)
        self.search_default_co2ds(controller)
        self.search_default_energyp_ng(controller)
        self.search_default_energyp_coal(controller)
        self.search_default_energyp_biomass(controller)
        self.search_default_energyp_lcoe(controller)
        self.search_default_fpt(controller)
        self.search_default_fps(controller)

        self.save_to_csv(controller)
        self.refresh_tables(controller)

    def search_default_lf(self,controller):
        controller.user_lf = misc.search_default(controller.user_lf,controller.user_locations,controller.default_lf,['lf','rate'],[1,0.08],'g')
        # tree.treeview_show(self.FLF_tree,controller.user_lf,100,100)#
        # controller.user_lf.to_csv(controller.user_dir_basic+'user_lf.csv')

    def search_default_electricity(self,controller):
        controller.user_electricity = misc.search_default(controller.user_electricity,controller.user_locations,controller.default_electricity,controller.user_t_s,100,'g')
        # tree.treeview_show(self.FEP_tree,controller.user_electricity,100,100)
        # controller.user_electricity.to_csv(controller.user_dir_basic+'user_electricity.csv')

    def search_default_electricity_cf(self,controller):
        controller.user_electricity_cf = misc.search_default(controller.user_electricity_cf,controller.user_locations,controller.default_electricity_cf,controller.user_t_s,100,'g')
        # tree.treeview_show(self.FGEF_tree,controller.user_electricity_cf,100,100)
        # controller.user_electricity_cf.to_csv(controller.user_dir_basic+'user_electricity_cf.csv')

    def search_default_ct(self,controller):
        controller.user_ct = misc.search_default(controller.user_ct,controller.user_locations,controller.default_ct,controller.user_t_s,200,'g')        
        # tree.treeview_show(self.FCT_tree,controller.user_ct,100,100)
        # controller.user_ct.to_csv(controller.user_dir_basic+'user_ct.csv')

    def search_default_energyp_ng(self,controller):
        controller.user_energyp_ng = misc.search_default(controller.user_energyp_ng,self.selected_energy_ng,controller.default_energyp_ng,controller.user_t_s,40,'ge') 
        # tree.treeview_show(self.FNG_tree,controller.user_energyp_ng,200,100)
        # controller.user_energyp_ng.to_csv(controller.user_dir_basic+'user_energyp_ng.csv')

    def search_default_energyp_coal(self,controller):
        controller.user_energyp_coal = misc.search_default(controller.user_energyp_coal,self.selected_energy_coal,controller.default_energyp_coal,controller.user_t_s,40,'ge') 
        # tree.treeview_show(self.FCoal_tree,controller.user_energyp_coal,200,100)
        # controller.user_energyp_coal.to_csv(controller.user_dir_basic+'user_energyp_coal.csv')

    def search_default_energyp_biomass(self,controller):
        controller.user_energyp_biomass = misc.search_default(controller.user_energyp_biomass,self.selected_energy_biomass,controller.default_energyp_biomass,controller.user_t_s,40,'ge') 
        # tree.treeview_show(self.FBiomass_tree,controller.user_energyp_biomass,200,100)
        # controller.user_energyp_biomass.to_csv(controller.user_dir_basic+'user_energyp_biomass.csv')

    def search_default_energyp_lcoe(self,controller):
        controller.user_energyp_lcoe = misc.search_default(controller.user_energyp_lcoe,self.selected_energy_lcoe,controller.default_energyp_lcoe,controller.user_t_s,40,'ge') 
        # tree.treeview_show(self.FLCOE_tree,controller.user_energyp_lcoe,200,100)
        # controller.user_energyp_lcoe.to_csv(controller.user_dir_basic+'user_energyp_lcoe.csv')

    def search_default_co2ds(self,controller):
        controller.user_co2ds = misc.search_default(controller.user_co2ds,controller.user_locations,controller.default_co2ds,controller.user_t_s,20,'g') 
        # tree.treeview_show(self.FCO2DS_tree,controller.user_co2ds,100,100)
        # controller.user_co2ds.to_csv(controller.user_dir_basic+'user_co2ds.csv')

    def search_default_fps(self,controller):
        controller.user_fps = misc.search_default(controller.user_fps,controller.user_locations,controller.default_fps,controller.user_t_s,0.037,'g') 
        # tree.treeview_show(self.FFPS_tree,controller.user_fps,100,100)
        # controller.user_fps.to_csv(controller.user_dir_basic+'user_fps.csv')

    def search_default_fpt(self,controller):
        controller.user_fpt = misc.search_default(controller.user_fpt,controller.user_locations,controller.default_fpt,controller.user_t_s,0.115,'g') 
        # tree.treeview_show(self.FFPT_tree,controller.user_fpt,100,100)
        # controller.user_fpt.to_csv(controller.user_dir_basic+'user_fpt.csv')

    def import_file_lf(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_lf.csv')
        controller.user_lf = df if b == True else controller.user_lf
        tree.treeview_show(self.FLF_tree,controller.user_lf,100,100)

    def import_file_electricity(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_electricity.csv')
        controller.user_electricity = df if b == True else controller.user_electricity
        tree.treeview_show(self.FEP_tree,controller.user_electricity,100,100)

    def import_file_electricity_cf(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_electricity_cf.csv')
        controller.user_electricity_cf = df if b == True else controller.user_electricity_cf
        tree.treeview_show(self.FGEF_tree,controller.user_electricity_cf,100,100)

    def import_file_ct(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_ct.csv')
        controller.user_ct = df if b == True else controller.user_ct
        tree.treeview_show(self.FCT_tree,controller.user_ct,100,100)

    def import_file_energyp_ng(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_energyp_ng.csv')
        controller.user_energyp_ng = df if b == True else controller.user_energyp_ng
        tree.treeview_show(self.FNG_tree,controller.user_energyp_ng,200,100)

    def import_file_energyp_coal(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_energyp_coal.csv')
        controller.user_energyp_coal = df if b == True else controller.user_energyp_coal 
        tree.treeview_show(self.FCoal_tree,controller.user_energyp_coal,200,100)

    def import_file_energyp_biomass(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_energyp_biomass.csv')
        controller.user_energyp_biomass = df if b == True else controller.user_energyp_biomass
        tree.treeview_show(self.FBiomass_tree,controller.user_energyp_biomass,200,100)

    def import_file_energyp_lcoe(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_energyp_lcoe.csv')
        controller.user_energyp_lcoe = df if b == True else controller.user_energyp_lcoe
        tree.treeview_show(self.FLCOE_tree,controller.user_energyp_lcoe,200,100)

    def import_file_co2ds(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_co2ds.csv')
        controller.user_co2ds = df if b == True else controller.user_co2ds
        tree.treeview_show(self.FCO2DS_tree,controller.user_co2ds,100,100)
 
    def import_file_fps(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_fps.csv')
        controller.user_fps = df if b == True else controller.user_fps
        tree.treeview_show(self.FFPS_tree,controller.user_fps,100,100)

    def import_file_fpt(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_fpt.csv')
        controller.user_fpt = df if b == True else controller.user_fpt
        tree.treeview_show(self.FFPT_tree,controller.user_fpt,100,100)
        
    def update_selected_energy(self,controller):
        self.selected_energy = []
        self.selected_energy_ng = []
        self.selected_energy_coal = []
        self.selected_energy_biomass = []
        self.selected_energy_lcoe = []        
        for i in controller.user_locations:
            for j in controller.default_e:
                self.selected_energy.append(i + '_' + j)  
            for j in controller.default_e_ng:
                self.selected_energy_ng.append(i + '_' + j)                       
            for j in controller.default_e_coal:
                self.selected_energy_coal.append(i + '_' + j)  
            for j in controller.default_e_biomass:
                self.selected_energy_biomass.append(i + '_' + j)  
            for j in controller.default_e_lcoe:
                self.selected_energy_lcoe.append(i + '_' + j)      

    def update_energyp_all(self,controller):
        controller.user_energyp_all = controller.user_energyp_all.drop(index=controller.user_energyp_all.index)
        controller.user_energyp_all = controller.user_energyp_all.append(controller.user_energyp_ng,ignore_index=False)
        controller.user_energyp_all = controller.user_energyp_all.append(controller.user_energyp_coal,ignore_index=False)
        controller.user_energyp_all = controller.user_energyp_all.append(controller.user_energyp_biomass,ignore_index=False)
        controller.user_energyp_all = controller.user_energyp_all.append(controller.user_energyp_lcoe,ignore_index=False)
        controller.user_energyp_all.to_csv(controller.user_dir_basic+'user_energyp_all.csv') 

    # def create_frame_cb(self,item,controller):
    #     i = len(self.selected_locations_f)                    
    #     f= ttk.Frame(self.frame1_1,style='SgEC.TFrame')
    #     v = tk.IntVar()
    #     c = ttk.Checkbutton(f, text=item, variable=v,style='SgEC.TCheckbutton')
    #     c.pack(side='left')  
    #     v.set(1)
    #     f.grid(column=i%6, row=i//6, sticky=tk.W)      
    #     b = ttk.Button(f, text='✕', style='SgEC2.TButton',width=1.5, command=lambda: self.selected_locations_destroy(i,controller))
    #     b.pack(side='left') 
    #     self.selected_locations_f[item] = f  # add frame, which includes checkbox and button. For clear action.
    #     self.selected_locations_cb_v[item] = v    

    # def selected_locations_add(self,event,item,controller):   
    #     self.F1_cbb1.delete(0, 'end') 
    #     if item in controller.user_locations and item in self.selected_locations_f:
    #         messagebox.showinfo('Warning','Exists! Please select another one')
    #         return 
    #     if item not in controller.default_c:
    #         messagebox.showinfo('Warning',item + ' is not in Databank! Default data is adopted. Please check and revise!')

    #     self.create_frame_cb(item,controller)

    #     if not (item in controller.user_locations):
    #         controller.user_locations.append(item)       
    #     #update
    #     self.update_selected_energy(controller)
    #     #update tables
    #     self.update_tables(controller)
    #     self.update_energyp_all(controller)
    #     #update page
    #     self.update_user_locations_pages(controller)

    # def selected_locations_destroy(self,ind,controller):    
    #     controller.user_locations.pop(ind)
         
    #     for key in self.selected_locations_f:
    #         if self.selected_locations_f[key].winfo_exists():    # Checks if the widget exists or not
    #             self.selected_locations_f[key].destroy()        # use destroy if you dont need those checkbuttons in future    
                             
    #     self.selected_locations_f = {}   
    #     self.selected_locations_cb_v = {}
    #     for item in controller.user_locations:   
    #         self.create_frame_cb(item,controller)
    #     #update
    #     self.update_selected_energy(controller)
    #     #update tables
    #     self.update_tables(controller)
    #     self.update_energyp_all(controller)
    #     #update page
    #     self.update_user_locations_pages(controller)

    # def selected_locations_clear(self,controller):  
    #     for i in self.selected_locations_f:
    #         if self.selected_locations_f[i].winfo_exists():    # Checks if the widget exists or not
    #             self.selected_locations_f[i].destroy()        # use destroy if you dont need those checkbuttons in future        
    #     controller.user_locations = []
    #     self.selected_locations_f = {}          
    #     self.selected_locations_cb_v = {}
    #     #update
    #     self.update_selected_energy(controller)
    #     #update tables
    #     self.update_tables(controller)
    #     self.update_energyp_all(controller)
    #     #update page
    #     self.update_user_locations_pages(controller)

    def user_locations_add(self,event,location,country,controller):
        if location == '' or country == '':
            messagebox.showinfo('Warning','Not completed!')
            return 
        if location in controller.user_locations:
            messagebox.showinfo('Warning','Exists! Please select another one')
            return
        if location not in controller.default_g:
            messagebox.showinfo('Warning',location + ' is not in Databank! Default data is adopted. Please check and revise!')
        self.FM_cbb_location.delete(0, 'end') 
        controller.user_locations.append(location)
        controller.user_gcountry.loc[location] = country
        tree.treeview_show(self.FM_tree_gc,controller.user_gcountry,200,200)
        controller.user_gcountry.to_csv(controller.user_dir_basic+'user_gcountry.csv')
        #update
        self.update_selected_energy(controller)
        #update tables
        self.update_tables(controller)
        self.update_energyp_all(controller)
        #update page
        self.update_user_locations_pages(controller)        

    def user_locations_delete(self,controller):
        
        selected = tree.treeview_current_selection(self.FM_tree_gc)
        selected.reverse()
        for i in selected:
            controller.user_locations.pop(i)
        to_drop =list(set(controller.user_gcountry.index.tolist()).difference(set(controller.user_locations)))
        controller.user_gcountry= controller.user_gcountry.drop(index=to_drop)
        tree.treeview_show(self.FM_tree_gc,controller.user_gcountry,200,200)
        controller.user_gcountry.to_csv(controller.user_dir_basic+'user_gcountry.csv')

        #update
        self.update_selected_energy(controller)
        #update tables
        self.update_tables(controller)
        self.update_energyp_all(controller)
        #update page
        self.update_user_locations_pages(controller)        

    def user_locations_clear(self,controller):
        controller.user_locations = []
        controller.user_gcountry= controller.user_gcountry.drop(index=controller.user_gcountry.index)
        tree.treeview_show(self.FM_tree_gc,controller.user_gcountry,200,200)
        controller.user_gcountry.to_csv(controller.user_dir_basic+'user_gcountry.csv')
        #update
        self.update_selected_energy(controller)
        #update tables
        self.update_tables(controller)
        self.update_energyp_all(controller)
        #update page
        self.update_user_locations_pages(controller)  

    def FM_tree_cg_selected(self,event,controller):
        if self.display_option.get() ==3:
            pass
        else:
            self.refresh_tables(controller,selected=tree.treeview_current_selection(self.FM_tree_gc))
        
    def update_t(self,event,controller):
        old_user_t_s = controller.user_t_s
        old_user_b_y = controller.user_b_y
        old_user_e_y = controller.user_e_y
        temp = self.analysis_years.get().split('-')
        self.begin_year,self.end_year=temp[0],temp[1]

        if int(self.begin_year) < 2021:
            messagebox.showinfo('Warning',"Begin year can not be smaller than 2021.") 
            self.begin_year.set(old_user_b_y)  
            return
        if int(self.end_year) < int(self.begin_year) :
            messagebox.showinfo('Warning',"End year can not be smaller than begin year.")   
            self.end_year.set(old_user_e_y)
            return # Stop the function                      

        controller.user_b_y = int(self.begin_year)
        controller.user_e_y = int(self.end_year)
        controller.user_t=np.arange(controller.user_b_y,controller.user_e_y + 1,1)
        controller.user_t_s=[str(i) for i in controller.user_t]

        to_drop =list(set(old_user_t_s).difference(set(controller.user_t_s)))
        to_add = list(set(controller.user_t_s).difference(set(old_user_t_s)))

        if to_add == [] and to_drop != []:
            controller.user_electricity = controller.user_electricity.loc[:,controller.user_t_s]
            controller.user_electricity_cf = controller.user_electricity_cf.loc[:,controller.user_t_s]
            controller.user_ct = controller.user_ct.loc[:,controller.user_t_s]
            controller.user_energyp_ng = controller.user_energyp_ng.loc[:,controller.user_t_s]
            controller.user_energyp_coal = controller.user_energyp_coal.loc[:,controller.user_t_s]
            controller.user_energyp_biomass = controller.user_energyp_biomass.loc[:,controller.user_t_s]
            controller.user_energyp_lcoe = controller.user_energyp_lcoe.loc[:,controller.user_t_s]
            controller.user_co2ds = controller.user_co2ds.loc[:,controller.user_t_s]
            controller.user_fps = controller.user_fps.loc[:,controller.user_t_s]
            controller.user_fpt = controller.user_fpt.loc[:,controller.user_t_s]

        if to_add != []:
            controller.user_electricity = controller.user_electricity.drop(to_drop,axis=1)
            controller.user_electricity_cf = controller.user_electricity_cf.drop(to_drop,axis=1)
            controller.user_ct = controller.user_ct.drop(to_drop,axis=1)
            controller.user_energyp_ng = controller.user_energyp_ng.drop(to_drop,axis=1)     
            controller.user_energyp_coal = controller.user_energyp_coal.drop(to_drop,axis=1)    
            controller.user_energyp_biomass = controller.user_energyp_biomass.drop(to_drop,axis=1)    
            controller.user_energyp_lcoe = controller.user_energyp_lcoe.drop(to_drop,axis=1)                      
            controller.user_co2ds = controller.user_co2ds.drop(to_drop,axis=1)   
            controller.user_fps = controller.user_fps.drop(to_drop,axis=1)   
            controller.user_fpt = controller.user_fpt.drop(to_drop,axis=1)     

            controller.user_electricity = misc.update_by_columns(controller.user_electricity,to_add,controller.default_electricity,100)
            controller.user_electricity_cf = misc.update_by_columns(controller.user_electricity_cf,to_add,controller.default_electricity_cf,100)
            controller.user_ct = misc.update_by_columns(controller.user_ct,to_add,controller.default_ct,200)
            controller.user_energyp_ng = misc.update_by_columns(controller.user_energyp_ng,to_add,controller.default_energyp_ng,40)
            controller.user_energyp_coal = misc.update_by_columns(controller.user_energyp_coal,to_add,controller.default_energyp_coal,20)
            controller.user_energyp_biomass = misc.update_by_columns(controller.user_energyp_biomass,to_add,controller.default_energyp_biomass,40)
            controller.user_energyp_lcoe = misc.update_by_columns(controller.user_energyp_lcoe,to_add,controller.default_energyp_lcoe,100)
            controller.user_co2ds = misc.update_by_columns(controller.user_fps,to_add,controller.default_fps,20)            
            controller.user_fps = misc.update_by_columns(controller.user_fps,to_add,controller.default_fps,0.031)
            controller.user_fpt = misc.update_by_columns(controller.user_fpt,to_add,controller.default_fpt,0.115)

        self.save_to_csv(controller)
        self.refresh_tables(controller)

    def save_to_csv(self,controller):
        controller.user_lf.to_csv(controller.user_dir_basic+'user_lf.csv')
        controller.user_electricity.to_csv(controller.user_dir_basic+'user_electricity.csv') 
        controller.user_electricity_cf.to_csv(controller.user_dir_basic+'user_electricity_cf.csv')                 
        controller.user_ct.to_csv(controller.user_dir_basic+'user_ct.csv')
        controller.user_energyp_ng.to_csv(controller.user_dir_basic+'user_energyp_ng.csv')
        controller.user_energyp_coal.to_csv(controller.user_dir_basic+'user_energyp_coal.csv')
        controller.user_energyp_biomass.to_csv(controller.user_dir_basic+'user_energyp_biomass.csv')
        controller.user_energyp_lcoe.to_csv(controller.user_dir_basic+'user_energyp_lcoe.csv')
        controller.user_co2ds.to_csv(controller.user_dir_basic+'user_co2ds.csv')
        controller.user_fps.to_csv(controller.user_dir_basic+'user_fps.csv')
        controller.user_fpt.to_csv(controller.user_dir_basic+'user_fpt.csv')

    def refresh_tables(self,controller,selected=None):
        tree.treeview_show(self.FLF_tree,controller.user_lf,100,100,selected)
        tree.treeview_show(self.FEP_tree,controller.user_electricity,100,100,selected)
        tree.treeview_show(self.FGEF_tree,controller.user_electricity_cf,100,100,selected)
        tree.treeview_show(self.FCT_tree,controller.user_ct,100,100,selected)
        tree.treeview_show(self.FNG_tree,controller.user_energyp_ng,200,100,selected)
        tree.treeview_show(self.FCoal_tree,controller.user_energyp_coal,200,100,selected)
        tree.treeview_show(self.FBiomass_tree,controller.user_energyp_biomass,200,100,selected)
        tree.treeview_show(self.FLCOE_tree,controller.user_energyp_lcoe,200,100,selected)
        tree.treeview_show(self.FCO2DS_tree,controller.user_co2ds,100,100,selected)
        tree.treeview_show(self.FFPS_tree,controller.user_fps,100,100,selected)
        tree.treeview_show(self.FFPT_tree,controller.user_fpt,100,100,selected)
    
    #### Need to update data in other pages
    def update_user_locations_pages(self,controller):
        try:
            controller.tabs['H2_Production'].F1_cbb1["values"]= controller.user_locations
        except KeyError:
            pass
        try:
            controller.tabs['H2_Demand'].F1_cbb1["values"]= controller.user_locations    
        except KeyError:
            pass
        controller.update_steps_done()


"""
H2_Production frame as Class
"""

class H2_Production(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
      
        self.scrollable_frame = misc.ScrollableFrame(self,1280, 3000, 750)


        #main frame
        self.frame_main = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=1220,height=340)
        self.FM_lable_location = ttk.Label(self.frame_main ,text='Country',style='SgEC2.TLabel')    
        self.FM_lable_location.place(x=10,y=5,anchor="nw")    
        self.FM_cbb_location = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_location.place(x=10,y=35,anchor="nw",width=100)          
        self.FM_cbb_location["values"]= controller.user_locations       

        self.FM_lable_technology = ttk.Label(self.frame_main ,text='Technology',style='SgEC2.TLabel')    
        self.FM_lable_technology .place(x=120,y=5,anchor="nw")    
        self.FM_cbb_technology = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_technology.place(x=120,y=35,anchor="nw",width=100)          
        self.FM_cbb_technology["values"]= controller.default_p     
        self.FM_cbb_technology.bind("<<ComboboxSelected>>",lambda event:self.refresh_cbb_energy(event,item=self.FM_cbb_technology.get(),controller=controller))
        
        self.FM_lable_energy = ttk.Label(self.frame_main ,text='Energy',style='SgEC2.TLabel')    
        self.FM_lable_energy.place(x=230,y=5,anchor="nw")    
        self.FM_cbb_energy  = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_energy.place(x=230,y=35,anchor="nw",width=100)          
        self.FM_cbb_energy["values"]= controller.default_e          

        self.FM_lable_form = ttk.Label(self.frame_main ,text='H2 state',style='SgEC2.TLabel')    
        self.FM_lable_form.place(x=340,y=5,anchor="nw")    
        self.FM_cbb_form  = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_form.place(x=340,y=35,anchor="nw",width=100)          
        self.FM_cbb_form["values"]= ['CH20P'] 

        self.FM_button_add = ttk.Button(self.frame_main ,text='Add',style='SgEC3.TButton',command=lambda:self.selected_production_add('',item1=self.F1_cbb1.get(),controller=controller))   
        self.FM_button_add.place(x=470,y=35,anchor="nw",width=80)     
        self.FM_button_delete = ttk.Button(self.frame_main ,text='Delete',style='SgEC3.TButton',command=lambda:self.selected_production_add('',item1=self.F1_cbb1.get(),controller=controller))   
        self.FM_button_delete.place(x=570,y=35,anchor="nw",width=80)     
        self.FM_button_clear = ttk.Button(self.frame_main ,text='Delete All',style='SgEC3.TButton',command=lambda:self.selected_production_add('',item1=self.F1_cbb1.get(),controller=controller))   
        self.FM_button_clear.place(x=670,y=35,anchor="nw",width=100)     

        self.FM_frame_gpei = misc.FrameTreeButton(self.frame_main,width=400,height=310,text='Selected Production') 
        self.FM_frame_gpei.place(x=800,y=0,anchor="nw") 
        self.FM_tree_gpei = self.FM_frame_gpei.tree
        # self.FM_tree_gpei.bind('<<TreeviewSelect>>',lambda event:self.FM_tree_cg_selected(event,controller))    

        #frame1   
        self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='H2 Production',style='SgEC.TLabelframe')
        self.frame1.place(x=20,y=510,anchor="nw",width=500,height =340)
        self.F1_lable1 = ttk.Label(self.frame1,text='Country',style='SgEC2.TLabel')    
        self.F1_lable1.place(x=10,y=5,anchor="nw")    
        self.F1_cbb1 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.F1_cbb1.place(x=10,y=35,anchor="nw",width=100)                         
        self.F1_cbb1["values"]= controller.user_locations                
        self.F1_button1 = ttk.Button(self.frame1,text='Add',style='SgEC3.TButton',command=lambda:self.selected_production_add('',item1=self.F1_cbb1.get(),controller=controller))   
        self.F1_button1.place(x=120,y=35,anchor="nw",width=60)     

        self.selected_production_cb = {}
        self.selected_production_cb_b = {}
        self.selected_production_cb_v = {}
        self.selected_production_f = {}

        #frame1_2 
        self.frame1_2 = ttk.LabelFrame(self.frame1, text='Green/Blue/Gray H2',style='SgEC.TLabelframe')
        self.frame1_2.place(x=290,y=5,anchor="nw",width=200, height =65)    
        self.F1_2_check1_b = tk.IntVar()
        self.F1_2_check1_b.set(0)
        self.F1_2_check1 = ttk.Checkbutton(self.frame1_2, text="Green", variable=self.F1_2_check1_b, command=lambda: self.green_h2(controller),style='SgEC.TCheckbutton')        
        self.F1_2_check1.grid(column=0, row=0, sticky=tk.W)                 
        self.F1_2_check2_b = tk.IntVar()        
        self.F1_2_check2 = ttk.Checkbutton(self.frame1_2, text="Blue", variable=self.F1_2_check2_b, command=lambda: self.blue_h2(controller),style='SgEC.TCheckbutton') 
        self.F1_2_check2_b.set(0)
        self.F1_2_check2.grid(column=1, row=0, sticky=tk.W)                   
        self.F1_2_check3_b = tk.IntVar()
        self.F1_2_check3 = ttk.Checkbutton(self.frame1_2, text="Gray", variable=self.F1_2_check3_b, command=lambda: self.gray_h2(controller),style='SgEC.TCheckbutton')
        self.F1_2_check3_b.set(0)
        self.F1_2_check3.grid(column=2, row=0, sticky=tk.W) 

        #frame1_3     
        self.frame1_3 = ttk.LabelFrame(self.frame1, text='Resource Options',style='SgEC.TLabelframe')
        self.frame1_3.place(x=10,y=210,anchor="nw",width=480, height =90)
        self.F1_3_check_b = []
        self.F1_3_check = []
        for i in range(len(controller.default_e)):    
            v = tk.IntVar()
            c = ttk.Checkbutton(self.frame1_3, text=controller.default_e[i], variable=v,style='SgEC.TCheckbutton')            
            c.grid(column=i%5, row=i//5, sticky=tk.W)   
            self.F1_3_check_b.append(v)
            self.F1_3_check.append(c)               

        #frame1_4             
        self.frame1_4 = ttk.LabelFrame(self.frame1, text='Technology Options',style='SgEC.TLabelframe')
        self.frame1_4.place(x=10,y=70,anchor="nw",width=480, height =130)
        self.F1_4_check_b = []
        self.F1_4_check = []
        for i in range(len(controller.default_p)):
            v = tk.IntVar()
            c = ttk.Checkbutton(self.frame1_4, text=controller.default_p[i], variable=v,style='SgEC.TCheckbutton')            
            c.grid(column=i%5, row=i//5, sticky=tk.W)  
            self.F1_4_check_b.append(v)
            self.F1_4_check.append(c)             

        #frame2
        self.frame2 = ttk.LabelFrame(self.scrollable_frame,text='Selected Production',style='SgEC.TLabelframe')
        self.frame2.place(x=540,y=510,anchor="nw",width=700, height =340)
        self.F2_scrollable_frame = misc.ScrollableFrame(self.frame2,700, 10000, 310)
        self.frame2_1 = ttk.Frame(self.F2_scrollable_frame, style='SgEC.TFrame')
        self.frame2_1.place(x=0,y=0,anchor="nw",width=700, height =900) 
        self.F2_button1 = ttk.Button(self.frame2,text='Clear all',style='SgEC3.TButton',command = lambda: self.selected_production_clear(controller))   
        self.F2_button1.place(x=690,y=5,anchor="se",width=100)   

        self.green_h2(controller)
        self.blue_h2(controller)
        self.gray_h2(controller)

        #frame3
        self.frame3 = misc.FrameTreeButton(self.scrollable_frame, text='Techno-economic data of H2 production',width=600, height =300,search_c=lambda:self.search_default_h2p(controller),import_c=lambda:self.import_file_h2p(controller))
        self.frame3.place(x=20,y=860,anchor="nw") 
        self.F3_tree1=self.frame3.tree   
        self.F3_tree1.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.F3_tree1,200,100,self.revise_h2p,controller))                        

        #frame4
        self.frame4 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='H2 Cost')
        self.frame4.place(x=640,y=860,anchor="nw") 
        self.F4_tree1=self.frame4.tree                  

        self.F4_label1 = ttk.Label(self.frame4,text='Year1',style='SgEC2.TLabel')    
        self.F4_label1.place(x=150,y=5,anchor="se")                     
        self.year_1= tk.IntVar()
        self.year_1.set(2021)
        self.F4_entry1 = ttk.Entry(self.frame4,textvariable=self.year_1,font=self.c_style.f3)    
        self.F4_entry1.place(x=200,y=5,anchor="se",width=50)    
        self.F4_label3 = ttk.Label(self.frame4,text='Year2',style='SgEC2.TLabel')    
        self.F4_label3.place(x=300,y=5,anchor="se")                     
        self.year_2= tk.IntVar()
        self.year_2.set(2040)
        self.F4_entry3 = ttk.Entry(self.frame4,textvariable=self.year_2,font=self.c_style.f3)    
        self.F4_entry3.place(x=350,y=5,anchor="se",width=50)    
        self.F4_label2 = ttk.Label(self.frame4,text='Capacity',style='SgEC2.TLabel')    
        self.F4_label2.place(x=450,y=5,anchor="se")                     
        self.capacity= tk.IntVar()
        self.capacity.set(1000)
        self.F4_entry2 = ttk.Entry(self.frame4,textvariable=self.capacity,font=self.c_style.f3)    
        self.F4_entry2.place(x=500,y=5,anchor="se",width=50)  
        self.F4_button1 = ttk.Button(self.frame4,text='Calculate',style='SgEC3.TButton',command=lambda:self.h2_production_cost_cal(controller,recal_all=True))    
        self.F4_button1.place(x=595,y=5,anchor="se",width=80) 

        self.canvas_h2cost = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_h2cost.place(x=20,y=680,anchor="nw",width=1200, height =800)

        #frame5
        self.frame5 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Capital cost reduction of H2 production technologies'
        ,search_c=lambda:self.search_default_h2pcr(controller),import_c=lambda:self.import_file_h2pcr(controller))
        self.frame5.place(x=20,y=2000,anchor="nw") 
        self.F5_tree1=self.frame5.tree    
        self.F5_tree1.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.F5_tree1,200,100,self.revise_h2pcr,controller))                        

        #frame6
        self.frame6 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Feedstock consumption reduction of H2 production technologies'
        ,search_c=lambda:self.search_default_h2pei(controller),import_c=lambda:self.import_file_h2pei(controller))
        self.frame6.place(x=640,y=2000,anchor="nw") 
        self.F6_tree1=self.frame6.tree      
        self.F6_tree1.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.F6_tree1,200,100,self.revise_h2pei,controller))                        
      
        self.loading_from_project(controller)

    def loading_from_project(self,controller):
        for item in controller.user_production:
            self.create_frame_cb(item,controller)
        #update
        self.search_default_h2p(controller)                            
        self.update_production_country(controller)
        self.update_selected_production_pe(controller)
        #calculate
        self.h2_production_cost_cal(controller)       
        #update page
        self.update_production_country_pages(controller) 

    def refresh_cbb_energy(self,event,item,controller):
        
        temp = list(set(controller.ptoe.loc[item].tolist()))
        if np.nan in temp:
            temp.remove(np.nan) # remove NaN
        self.FM_cbb_energy['values']= temp
        self.FM_cbb_energy.delete(0, "end")

    def h2_production_cost_cal(self,controller,recal_all=False):       
        if recal_all == False:
            diff = list(set(controller.user_production_cost.index.tolist()).difference(set(controller.user_production)))
            controller.user_production_cost = controller.user_production_cost.drop(diff,axis=0)
            controller.user_production_cost_2 = controller.user_production_cost_2.drop(diff,axis=0)
            new_index = list(set(controller.user_production).difference(set(controller.user_production_cost.index.tolist())))
        else:
            diff = controller.user_production_cost.index.tolist()
            controller.user_production_cost = controller.user_production_cost.drop(diff,axis=0)
            controller.user_production_cost_2 = controller.user_production_cost_2.drop(diff,axis=0)      
            new_index = controller.user_production # recalculate all

        tpd,year_1,year_2 = int(self.capacity.get()),str(self.year_1.get()),str(self.year_2.get())
        # col_c, col_f, col_v, col_ct, col_cd, col_h2 = [],[],[],[],[],[]
        for cpe in new_index:
            (break_c,break_f,break_v,break_ct,break_cd,h2_cost), _ = self.h2_production_cost(controller,cpe,tpd,year_1)
            pd_series = pd.Series({'CAPEX':break_c,'FXOPEX':break_f,'VAOPEX':break_v,'CARBONT':break_ct,'CARBOND':break_cd,'H2COST':h2_cost},name =cpe)
            controller.user_production_cost = controller.user_production_cost.append(pd_series,ignore_index=False)
        # (col_c,col_f,col_v,col_ct,col_cd,col_h2), _ = self.h2_production_cost(controller,controller.user_production,tpd,year_1)

        controller.user_production_cost = controller.user_production_cost.round(2)
        tree.treeview_show(self.F4_tree1,controller.user_production_cost,200,100)
        controller.user_production_cost.to_csv(controller.user_dir_production+'user_h2pcost.csv')

        for cpe in new_index:
            (break_c,break_f,break_v,break_ct,break_cd,h2_cost), _ = self.h2_production_cost(controller,cpe,tpd,year_2)
            pd_series = pd.Series({'CAPEX':break_c,'FXOPEX':break_f,'VAOPEX':break_v,'CARBONT':break_ct,'CARBOND':break_cd,'H2COST':h2_cost},name =cpe)
            controller.user_production_cost_2 = controller.user_production_cost_2.append(pd_series,ignore_index=False)
        
        controller.user_production_cost_2 = controller.user_production_cost_2.round(2)
        controller.user_production_cost_2.to_csv(controller.user_dir_production +'user_h2pcost.csv')

        self.plot_h2cost(controller,year_1,year_2)

    def plot_h2cost(self,controller,year_1,year_2):
        try: 
            self.figure_h2cost.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  
        (a,n)=controller.user_production_cost.shape
        (b,m)=controller.user_production_cost_2.shape
        if a !=0 and b !=0:
            self.fig_h2cost = production.break_down_bar(controller.user_production_cost.iloc[:,0:n-1],controller.user_production_cost_2.iloc[:,0:m-1],year_1,year_2)
            self.fig_h2cost.savefig(controller.user_dir_production+'ProductionCostBreakdown.png',dpi=100,bbox_inches='tight')
            self.figure_h2cost=FigureCanvasTkAgg(self.fig_h2cost,self.canvas_h2cost)
            self.figure_h2cost.draw()
            self.figure_h2cost.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
            self.figure_h2cost.get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.fig_h2cost,'Breakdown'))

    def h2_production_cost(self,controller,cpe,tpd,year):      
        c_p_e = cpe.split('_')
        (c,p,e) = tuple(c_p_e)
        pe = p + '_' + e
        ce= c + '_' + e
        # c,p,e,pe,ce = misc.split_cpe(cpe)
        # print(c,pe,ce)
        coef = controller.user_h2p.loc[cpe,['capexp','fxopexp','feedp','powerp','eco2p','cco2p','MinC','MaxC','lt','sf','MinCF','MaxCF']]

        energyp = controller.user_energyp_all.loc[ce,year]
        electricity = controller.user_electricity.loc[c,year]
        ct = controller.user_ct.loc[c,year]
        co2ds = controller.user_co2ds.loc[c,year]
        cr = controller.user_h2pcr.loc[pe,year]
        ei = controller.user_h2pei.loc[pe,year]
        rate = controller.user_lf.loc[c,'rate']
        return production.production_cost(energyp,electricity,ct,co2ds,cr,ei,rate,tpd,coef)

    def revise_h2p(self,controller,row,column,new_value):
        controller.user_h2p.loc[row,column] = float(new_value)
        controller.user_h2p.to_csv(controller.user_dir_production+'user_h2p.csv')

    def revise_h2pcr(self,controller,row,column,new_value):
        controller.user_h2pcr.loc[row,column] = float(new_value)
        controller.user_h2pcr.to_csv(controller.user_dir_production+'user_h2pcr.csv')
    
    def revise_h2pei(self,controller,row,column,new_value):
        controller.user_h2pei.loc[row,column] = float(new_value)
        controller.user_h2pei.to_csv(controller.user_dir_production+'user_h2pei.csv')

    def search_default_h2p(self,controller):
        if controller.user_h2p.values != []:
            diff = list(set(controller.user_h2p.index.tolist()).difference(set(controller.user_production)))
            controller.user_h2p = controller.user_h2p.drop(diff,axis=0)    

        new_index = list(set(controller.user_production).difference(set(controller.user_h2p.index.tolist())))
        for i in new_index:
            (c,p,e)=tuple(i.split('_'))
            lf = controller.user_lf.loc[c,'lf']  # country c must be in the user data bank after user select countries
            lfnp = misc.get_lf_ndarray(controller.default_h2p.columns.tolist(),lf)
            try:
                teda = controller.default_h2p.loc[p+ '_'+ e]
                controller.user_h2p = controller.user_h2p.append(pd.Series(teda*lfnp,name=i),ignore_index=False)   
            except KeyError:
                controller.user_h2p = controller.user_h2p.append(pd.Series(name=i),ignore_index=False)   
                text =  i + ' is not in "H2 Production" data bank. Please provide"'
                messagebox.showinfo('Warning',text)    

        controller.user_h2p = misc.round_df(controller.user_h2p,2)
        tree.treeview_show(self.F3_tree1,controller.user_h2p,200,100)
        controller.user_h2p.to_csv(controller.user_dir_production+'user_h2p.csv')

    def search_default_h2pcr(self,controller):
        controller.user_h2pcr = misc.search_default(controller.user_h2pcr,controller.user_production_pe,controller.default_h2pcr,controller.user_t_s,1,'pe')
        controller.user_h2pcr = misc.round_df(controller.user_h2pcr,2)
        tree.treeview_show(self.F5_tree1,controller.user_h2pcr,200,100)
        controller.user_h2pcr.to_csv(controller.user_dir_production+'user_h2pcr.csv')

    def search_default_h2pei(self,controller):
        controller.user_h2pei = misc.search_default(controller.user_h2pei,controller.user_production_pe,controller.default_h2pei,controller.user_t_s,1,'pe')
        controller.user_h2pei = misc.round_df(controller.user_h2pei,2)
        tree.treeview_show(self.F6_tree1,controller.user_h2pei,200,100)
        controller.user_h2pei.to_csv(controller.user_dir_production+'user_h2pei.csv')

    def import_file_h2p(self,controller): 
        b,df = misc.import_file(controller.user_dir_production,'user_h2p.csv')
        controller.user_h2p = df if b == True else controller.user_h2p
        tree.treeview_show(self.F3_tree1,controller.user_h2p,200,100)

    def import_file_h2pcr(self,controller): 
        b,df = misc.import_file(controller.user_dir_production,'user_h2pcr.csv')
        controller.user_h2pcr = df if b == True else controller.user_h2pcr        
        tree.treeview_show(self.F3_tree1,controller.user_h2pcr,200,100)

    def import_file_h2pei(self,controller): 
        b,df = misc.import_file(controller.user_dir_production,'user_h2pei.csv')
        controller.user_h2pei = df if b == True else controller.user_h2pei
        tree.treeview_show(self.F3_tree1,controller.user_h2pei,200,100)

    def green_h2(self,controller):       
        if self.F1_2_check1_b.get():           
            for i in controller.greene:
                self.F1_3_check[i].state(['!disabled'])
                self.F1_3_check_b[i].set(1)  #self.F1_3_check[i].state(['selected'])
                
            for i in controller.greenp:
                self.F1_4_check[i].state(['!disabled'])
                self.F1_4_check_b[i].set(1) #self.F1_4_check[i].state(['selected'])                                
        else:
            for i in controller.greene:
                self.F1_3_check[i].state(['!selected'])
                self.F1_3_check_b[i].set(0)  #self.F1_3_check[i].state(['disabled'])
            for i in controller.greenp:
                self.F1_4_check[i].state(['!selected'])
                self.F1_4_check_b[i].set(0) #self.F1_4_check[i].state(['disabled'])                  
        self.green_blue_gray_h2()                
                
    def blue_h2(self,controller):        
        if self.F1_2_check2_b.get():
            for i in controller.bluee:
                self.F1_3_check[i].state(['!disabled'])
                self.F1_3_check_b[i].set(1)  #self.F1_3_check[i].state(['selected']) 
            for i in controller.bluep:
                self.F1_4_check[i].state(['!disabled'])
                self.F1_4_check_b[i].set(1) #self.F1_4_check[i].state(['selected'])                       
        else:
            for i in controller.bluee:
                self.F1_3_check[i].state(['!selected'])
                self.F1_3_check_b[i].set(0)  #self.F1_3_check[i].state(['disabled'])
            for i in controller.bluep:
                self.F1_4_check[i].state(['!selected'])
                self.F1_4_check_b[i].set(0) #self.F1_4_check[i].state(['disabled'])                    
        self.green_blue_gray_h2()
                
    def gray_h2(self,controller):  
        if self.F1_2_check3_b.get(): 
            for i in controller.graye:
                self.F1_3_check[i].state(['!disabled'])
                self.F1_3_check_b[i].set(1)  #self.F1_3_check[i].state(['selected']) 
            for i in controller.grayp:
                self.F1_4_check[i].state(['!disabled'])
                self.F1_4_check_b[i].set(1) #self.F1_4_check[i].state(['selected'])                             
        else:
            for i in controller.graye:
                self.F1_3_check[i].state(['!selected'])
                self.F1_3_check_b[i].set(0)  #self.F1_3_check[i].state(['disabled'])
            for i in controller.grayp:
                self.F1_4_check[i].state(['!selected'])
                self.F1_4_check_b[i].set(0) #self.F1_4_check[i].state(['disabled'])                                        
        self.green_blue_gray_h2()
        
    def green_blue_gray_h2(self):    
        if not self.F1_2_check1_b.get() and not self.F1_2_check2_b.get() and not self.F1_2_check3_b.get():
            pass
            # messagebox.showinfo('Warning','Select at least one! Green, Blue, Gray')

    def create_frame_cb(self,item,controller):
        i = len(self.selected_production_f)  
        f= ttk.Frame(self.frame2_1,style='SgEC.TFrame')
        v = tk.IntVar()
        c = ttk.Checkbutton(f, text=item, variable=v,style='SgEC.TCheckbutton')
        c.pack(side='left')  
        v.set(1)
        f.grid(column=i%2, row=i//2, sticky=tk.W)      
        b = ttk.Button(f, text='✕', style='SgEC2.TButton',width=1.5, command=lambda: self.selected_production_destroy(i,controller))#
        b.pack(side='left')     

        self.selected_production_f[item] = f  
        self.selected_production_cb_v[item] = v
                       
    def selected_production_add(self,event,item1,controller):
        p = 0
        e = 0
        for (index,val) in enumerate(self.F1_4_check_b):
            if val.get() == 1:
                p = 1
                break          
        for (index,val) in enumerate(self.F1_3_check_b):
            if val.get() == 1:
                e = 1
                break  
        if item1 is '' or p == 0 or e == 0:
            messagebox.showinfo('Warning','Please select at least one combination!')
            return
        ind = 0 
        fixitem = item1                    
        for (index,val) in enumerate(self.F1_4_check_b):
            if val.get() == 1:               
                fixitem2 = fixitem + '_' + controller.default_p[index]
                for (index2,val2) in enumerate(self.F1_3_check_b):
                    if val2.get() == 1 and controller.default_e[index2] in controller.ptoe.loc[controller.default_p[index]].tolist():
                        item = fixitem2 + '_' + controller.default_e[index2]
                        if item in controller.user_production:
                            continue     
                        ind = 1
                        self.create_frame_cb(item,controller)           
                        controller.user_production.append(item)
        if ind == 1:
            #update
            self.search_default_h2p(controller)                            
            self.update_production_country(controller)
            self.update_selected_production_pe(controller)
            #calculate
            self.h2_production_cost_cal(controller)
            #update page
            self.update_production_country_pages(controller)
        else: 
            messagebox.showinfo('Warning','All Exists! Please select new ones')

    def selected_production_destroy(self,ind,controller):    
        #update
        controller.user_production.pop(ind)    
        self.search_default_h2p(controller)    
        self.update_production_country(controller) 
        self.update_selected_production_pe(controller)
        #calculate
        self.h2_production_cost_cal(controller)
        #update page
        self.update_production_country_pages(controller)
        
        for key in self.selected_production_f:
            if self.selected_production_f[key].winfo_exists():    
                self.selected_production_f[key].destroy()                                         
        self.selected_production_f = {}   
        self.selected_production_cb_v = {}
        for item in controller.user_production:  
            self.create_frame_cb(item,controller)     

    def selected_production_clear(self,controller):  
        for key in self.selected_production_f:
            if self.selected_production_f[key].winfo_exists():    
                self.selected_production_f[key].destroy()             
        controller.user_production = []
        self.selected_production_f = {}   
        #update
        self.search_default_h2p(controller)    
        self.update_production_country(controller)
        self.update_selected_production_pe(controller)
        #calculate
        self.h2_production_cost_cal(controller)
        #update page
        self.update_production_country_pages(controller)

        try: 
            self.figure_h2cost.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  

    def update_selected_production_pe(self,controller):
        controller.user_production_pe = []
        selected = controller.user_production
        for (_,val) in enumerate(selected):
            (_,p,e) = val.split('_')
            p_e = p + '_' + e
            if p_e not in controller.user_production_pe:
                controller.user_production_pe.append(p_e)
        self.search_default_h2pcr(controller)
        self.search_default_h2pei(controller)
                
    def update_production_country(self,controller):
        controller.user_production_countries = []
        selected = controller.user_production
        for (_,val) in enumerate(selected):
            (c,_,_) = val.split('_')
            if c not in controller.user_production_countries:
                controller.user_production_countries.append(c)
    
    def update_production_country_pages(self,controller): #update information to other pages
        try:
            controller.tabs['H2_Transport'].F1_cbb1['values']=controller.user_production_countries 
        except KeyError:
            pass
        controller.update_steps_done()

"""
H2_Demand frame as Class
"""

class H2_Demand(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        self.scrollable_frame = misc.ScrollableFrame(self,1280, 3000, 750)

        self.selected_his_energy = {}
        self.canvas_sector = {}
        self.figure = {}
        self.fig = {}     
        self.proj_energy = {}
        self.h2_proj = {}
        self.coef = {}

        #frame1
        self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame1.place(x=20,y=10,anchor="nw",width=600, height =65)

        self.F1_lable1 = ttk.Label(self.frame1,text='Country',style='SgEC2.TLabel')    
        self.F1_lable1.place(x=10,y=0,anchor="nw")
        self.F1_cbb1 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.F1_cbb1.place(x=80,y=0,anchor="nw",width=120)         
        self.F1_cbb1.bind("<<ComboboxSelected>>",lambda event:self.update_plot(event,controller))
        self.F1_cbb1["values"]= controller.user_locations   
        self.selected_country = self.F1_cbb1.get()

        self.F1_button1 = ttk.Button(self.frame1,text='Plot',style='SgEC3.TButton',command = lambda :self.plot(controller))   
        self.F1_button1.place(x=220,y=0,anchor="nw", width = 60) 
        self.F1_button2 = ttk.Button(self.frame1,text='Add',style='SgEC3.TButton',command = lambda :self.selected_demand_add(controller))   
        self.F1_button2.place(x=300,y=0,anchor="nw", width = 60) 
        self.F1_button4 = ttk.Button(self.frame1,text='Import H2',style='SgEC3.TButton',command = lambda :self.import_file_h2de(controller))   
        self.F1_button4.place(x=480,y=0,anchor="nw", width = 80) 
        
        #frame2 
        self.frame2 = ttk.LabelFrame(self.scrollable_frame, text='Projection Settings',style='SgEC.TLabelframe')
        self.frame2.place(x=20,y=85,anchor="nw",width=600, height =255)

        self.F2_checkbutton = {}      
        self.F2_checkbutton_v = {}           
        for index,val in enumerate(controller.default_d):
            variab = tk.IntVar()
            label = ttk.Checkbutton(self.frame2, text='', variable=variab,command = lambda :self.update_setting(controller,val) ,style='SgEC.TCheckbutton')  
            label.place(x=10, y=32+index*25,anchor="nw")              
            self.F2_checkbutton[val] =label
            self.F2_checkbutton_v[val] =variab

        self.F2_tree = misc.Custom_Tree(self.frame2,style='SgEC.Treeview') 
        self.F2_tree.place(x=30,y=10,anchor="nw",width=550,height = 210)     
        self.F2_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.F2_tree,100,60,self.revise_setting,controller))  
        
        self.canvas_h2 = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_h2.place(x=20,y=350,anchor="nw",width=600, height =400)
        self.canvas_h2_selected = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_h2_selected.place(x=640,y=350,anchor="nw",width=600, height =400)

        self.canvas_sector['Power'] = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_sector['Power'].place(x=20,y=770,anchor="nw",width=600, height =400)        
        self.canvas_sector['Industry'] = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_sector['Industry'].place(x=640,y=770,anchor="nw",width=600, height =400)         
        self.canvas_sector['Transport'] = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_sector['Transport'].place(x=20,y=1190,anchor="nw",width=600, height =400)         
        self.canvas_sector['Domestic'] = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_sector['Domestic'].place(x=640,y=1190,anchor="nw",width=600, height =400)
        self.canvas_sector['Marine'] = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_sector['Marine'].place(x=20,y=1610,anchor="nw",width=600, height =400)        
        self.canvas_sector['Others'] = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_sector['Others'].place(x=640,y=1610,anchor="nw",width=600, height =400)

        #frame3
        self.frame3 = ttk.LabelFrame(self.scrollable_frame, text='Selected Demand',style='SgEC.TLabelframe')
        self.frame3.place(x=640,y=10,anchor="nw",width=600, height =330)
        self.F3_canvas = tk.Canvas(self.frame3)
        self.F3_scrollbar = ttk.Scrollbar(self.frame3, orient="vertical", command=self.F3_canvas.yview)
        self.F3_scrollable_frame = ttk.Frame(self.F3_canvas,width=600,height=600,style='SgEC.TFrame')#
        self.F3_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.F3_canvas.configure(
                scrollregion=self.F3_canvas.bbox("all")
            )
        )
        self.F3_canvas.create_window((0, 0), window=self.F3_scrollable_frame, anchor="nw")
        self.F3_canvas.configure(yscrollcommand=self.F3_scrollbar.set)
        self.F3_canvas.place(x=0,y=0,width=600,height=300)#
        self.F3_scrollbar.pack(side="right", fill="y")
        self.frame3_1 = ttk.Frame(self.F3_scrollable_frame,style='SgEC.TFrame')
        self.frame3_1.place(x=0,y=0,anchor="nw",width=600, height =600) 
        self.F3_button1 = ttk.Button(self.frame3,text='Clear all',style='SgEC3.TButton',command = lambda :self.selected_demand_clear(controller) )   
        self.F3_button1.place(x=595,y=5,anchor="se",width=100)     
               
        self.selected_demand_cb = {}
        self.selected_demand_cb_b = {}
        self.selected_demand_cb_v = {}
        self.selected_demand_f = {}    

        #frame4
        self.frame4 = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =400, text='Selected H2 demand')
        self.frame4.place(x=20,y=2100,anchor="nw") 
        self.tree1=self.frame4.tree          

        self.loading_from_project(controller)
    
    def loading_from_project(self,controller):
        for item in controller.user_demand:
            self.create_frame_cb(item,controller)
        #update
        tree.treeview_show(self.tree1,controller.user_h2de,200,100)
        self.plot_h2_selected(controller)
        self.update_demand_country(controller)        
        #update page
        self.update_demand_country_pages(controller)

    def create_frame_cb(self,item,controller):
        i = len(self.selected_demand_f)  
        f= ttk.Frame(self.frame3_1,style='SgEC.TFrame')
        v = tk.IntVar()
        c = ttk.Checkbutton(f, text=item, variable=v,style='SgEC.TCheckbutton')
        c.pack(side='left')
        v.set(1)
        f.grid(column=i%2, row=i//2, sticky=tk.W)      
        b = ttk.Button(f, text='✕', style='SgEC2.TButton',width=1.5, command=lambda: self.selected_demand_destroy(i,controller))#
        b.pack(side='left')     
        self.selected_demand_f[item] = f 
        self.selected_demand_cb_v[item] = v           

    def selected_demand_add(self,controller):
        self.selected_country = self.F1_cbb1.get()
        items = []
        for _,val in enumerate(controller.default_d):
            if self.F2_checkbutton_v[val].get():
                items.append(self.selected_country + '_' + val)
        if self.selected_country == '' or items == []:
            messagebox.showinfo('Warning','At least select one!')
            return

        for item in items:
            if item in controller.user_demand:    # update data            
                controller.user_h2de = controller.user_h2de.drop(item,axis=0)
                controller.user_h2de = controller.user_h2de.append(controller.user_h2de_all.loc[item],ignore_index=False)
            else:
                self.create_frame_cb(item,controller)
                controller.user_demand.append(item)    
                controller.user_h2de = controller.user_h2de.append(controller.user_h2de_all.loc[item],ignore_index=False)
        #update
        controller.user_h2de = controller.user_h2de.round(2)
        controller.user_h2de.to_csv(controller.user_dir_demand+'user_h2de.csv')
        tree.treeview_show(self.tree1,controller.user_h2de,200,100)
        #update
        self.plot_h2_selected(controller)
        self.update_demand_country(controller)
        # update page
        self.update_demand_country_pages(controller)
         
    def selected_demand_destroy(self,i,controller):    
        item = controller.user_demand[i]
        controller.user_demand.pop(i)  
        #update dataframe, table and plot
        controller.user_h2de = controller.user_h2de.drop(item,axis=0)
        controller.user_h2de = controller.user_h2de.round(2)
        controller.user_h2de.to_csv(controller.user_dir_demand+'user_h2de.csv')
        tree.treeview_show(self.tree1,controller.user_h2de,200,100)
        #update
        self.plot_h2_selected(controller)     
        self.update_demand_country(controller)
        # update page
        self.update_demand_country_pages(controller)

        for key in self.selected_demand_f:
            if self.selected_demand_f[key].winfo_exists():    
                self.selected_demand_f[key].destroy()                                         
        self.selected_demand_f = {}   
        self.selected_demand_cb_v = {}
        for item in controller.user_demand:  
            self.create_frame_cb(item,controller)

    def selected_demand_clear(self,controller):  
        for key in self.selected_demand_f:
            if self.selected_demand_f[key].winfo_exists():    
                self.selected_demand_f[key].destroy()             
        controller.user_demand = []
        self.selected_demand_f = {}          
        self.selected_demand_cb_v = {}
        #update dataframe, table and plot
        controller.user_h2de = controller.user_h2de.drop(controller.user_h2de.index,axis=0)
        controller.user_h2de = controller.user_h2de.round(2)
        controller.user_h2de.to_csv(controller.user_dir_demand+'user_h2de.csv')
        tree.treeview_show(self.tree1,controller.user_h2de,200,100)
        #update
        self.plot_h2_selected(controller)      
        self.update_demand_country(controller)
        # update page
        self.update_demand_country_pages(controller)

        try: 
            self.figure_h2_selected.get_tk_widget().pack_forget()
        except AttributeError: 
            pass         

    def rename_f(self,x):
        return self.F1_cbb1.get()+'_'+x

    def set_setting(self,controller):  
        self.selected_country = self.F1_cbb1.get()              
        items = [self.selected_country + '_' + i for i in controller.default_d]
        try:     
            self.selected_proj_set = controller.user_proj_set.loc[items]
        except KeyError:
            self.selected_proj_set = controller.default_proj_set
            self.selected_proj_set = self.selected_proj_set.rename(index=self.rename_f)
            controller.user_proj_set = controller.user_proj_set.append(self.selected_proj_set.loc[items],ignore_index=False)
            controller.user_proj_set.to_csv(controller.user_dir_demand+'user_proj_set.csv')
            
        tree.treeview_show(self.F2_tree,self.selected_proj_set.iloc[:,1:],100,60)
        for _,val in enumerate(controller.default_d):
            item = self.selected_country + '_' + val
            self.F2_checkbutton_v[val].set(self.selected_proj_set.loc[item,'Select'])

    def update_setting(self,controller,val):
        self.selected_country = self.F1_cbb1.get()
        item = self.selected_country + '_' + val
        self.selected_proj_set.loc[item,'Select'] = self.F2_checkbutton_v[val].get()
        controller.user_proj_set.loc[item,'Select'] = self.F2_checkbutton_v[val].get()
        controller.user_proj_set.to_csv(controller.user_dir_demand+'user_proj_set.csv')

    def revise_setting(self,controller,row,column,new_value):
        self.selected_proj_set.iloc[row,column+1] = float(new_value) # -2 because it starts with index as 1. +1 because the first column not shown.
        controller.user_proj_set.loc[self.selected_proj_set.index[row],self.selected_proj_set.columns[column-2+1]] = float(new_value)
        controller.user_proj_set.to_csv(controller.user_dir_demand+'user_proj_set.csv')

    def add_h2_proj_all(self,item,df,controller):
        if item not in controller.user_h2de_all.index:
            controller.user_h2de_all = controller.user_h2de_all.append(df,ignore_index=False)
        else: 
            controller.user_h2de_all = controller.user_h2de_all.drop(item,axis=0)
            controller.user_h2de_all = controller.user_h2de_all.append(df,ignore_index=False) 

        controller.user_h2de_all.to_csv(controller.user_dir_demand+'user_h2de_all.csv')
        
    def import_file_h2de(self,controller): 
        b,df = misc.import_file(controller.user_dir_demand,'user_h2de.csv')
        controller.user_h2de = df if b == True else controller.user_h2de
        controller.user_h2de = controller.user_h2de.round(2)
        tree.treeview_show(self.tree1,controller.user_h2de,200,100)

    def plot_h2de(self,controller):
        try: 
            self.figure_h2.get_tk_widget().pack_forget()
        except AttributeError: 
            pass     

        self.fig_h2 =  projection.plot_h2(self.h2_proj)
        self.figure_h2=FigureCanvasTkAgg(self.fig_h2,self.canvas_h2)
        self.figure_h2.draw()
        self.figure_h2.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
        self.figure_h2.get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.fig_h2,'H2Demand'))


    def plot_h2_selected(self,controller):
        try: 
            self.figure_h2_selected.get_tk_widget().pack_forget()
        except AttributeError: 
            pass 
        if controller.user_h2de.empty == False:
            self.fig_h2_selected =  projection.plot_h2_proj(controller.user_h2de)

            self.figure_h2_selected=FigureCanvasTkAgg(self.fig_h2_selected,self.canvas_h2_selected)
            self.figure_h2_selected.draw()
            self.figure_h2_selected.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
            self.figure_h2_selected.get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.fig_h2_selected,'H2Demand'))


    def update_plot(self,event,controller):  # Automatically carried out when country is selected.
        self.selected_country = self.F1_cbb1.get()
        self.search_default_his_energy(controller)
        self.set_setting(controller) 
        self.plot(controller)      

    def search_default_his_energy(self,controller):    
        for i in controller.default_d:
            if i != 'Others':
                text=self.selected_country +'_' + i
                self.selected_his_energy[i] = controller.default_his_energy.drop(controller.default_his_energy.index,axis=0)
                self.selected_his_energy[i] = self.selected_his_energy[i].append(controller.default_his_energy.loc[text],ignore_index=False)
                self.selected_his_energy[i] = self.selected_his_energy[i].dropna(axis=1,how='any')  
            else:
                self.selected_his_energy['Others'] = pd.DataFrame(columns=['cd']) 
                self.selected_his_energy['Others'] = self.selected_his_energy['Others'].set_index('cd',inplace=True)

    def plot(self,controller):
        for _,val in enumerate(controller.default_d):
            try: 
                self.figure[val].get_tk_widget().pack_forget()
            except KeyError or AttributeError: 
                pass  

            if self.F2_checkbutton_v[val].get():
                item = self.selected_country + '_' + val
                title = 'Energy Consumption' if val != "Power" else 'Electricity Consumption'
                self.method,self.base_year,self.base,self.rate,self.dt,self.tm,self.k,self.ratio = tuple(self.selected_proj_set.loc[item][2:])
        
                self.proj_energy[val], self.h2_proj[val],self.coef[val] = projection.sector_proj(item,controller.user_b_y,controller.user_e_y,self.selected_his_energy[val],self.method,self.base_year,self.base,self.rate,self.dt,self.tm,self.k,self.ratio)              
                self.fig[val] = projection.plot_proj(self.selected_his_energy[val],self.proj_energy[val], self.h2_proj[val] ,self.selected_country + ', '+ val + " Sector, " + title,self.coef[val])  
                
                self.figure[val]=FigureCanvasTkAgg(self.fig[val],self.canvas_sector[val])
                self.figure[val].draw()
                self.figure[val].get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
                self.figure[val].get_tk_widget().bind('<Button-3>', lambda event,fig=self.fig[val] :misc.save_fig(event,fig,'H2Demand'))

                self.add_h2_proj_all(item,self.h2_proj[val],controller)

        self.plot_h2de(controller)

    def update_demand_country(self,controller):
        controller.user_demand_countries = []
        selected = controller.user_h2de.index.tolist()
        for (_,val) in enumerate(selected):
            (c,_) = val.split('_')
            if c not in controller.user_demand_countries:
                controller.user_demand_countries.append(c)

    def update_demand_country_pages(self,controller):
        try:
            controller.tabs['H2_Transport'].F1_cbb2['values']=controller.user_demand_countries
        except KeyError:
            pass
        controller.update_steps_done()

"""
H2_Transport frame as Class
"""

class H2_Transport(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        self.scrollable_frame = misc.ScrollableFrame(self,1280, 4000, 750)

        #frame1   
        self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='H2 Transport',style='SgEC.TLabelframe')
        self.frame1.place(x=20,y=10,anchor="nw",width=900,height =300)
        self.F1_lable1 = ttk.Label(self.frame1,text='Production Country',style='SgEC2.TLabel')    
        self.F1_lable1.place(x=10,y=5,anchor="nw")    
        self.F1_cbb1 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.F1_cbb1.place(x=10,y=35,anchor="nw",width=100)             
        self.F1_cbb1.bind("<<ComboboxSelected>>",lambda event:self.update_available_p_e(event,controller))    
        self.F1_cbb1["values"]= controller.user_production_countries        
        self.F1_button1 = ttk.Button(self.frame1,text='Add',style='SgEC3.TButton',command=lambda:self.selected_transport_add(controller))   
        self.F1_button1.place(x=110,y=35,anchor="nw",width=50)     
        
        self.F1_lable2 = ttk.Label(self.frame1,text='Demand Country',style='SgEC2.TLabel')    
        self.F1_lable2.place(x=200,y=5,anchor="nw")    
        self.F1_cbb2 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.F1_cbb2.place(x=200,y=35,anchor="nw",width=100)         
        self.F1_cbb2["values"]= controller.user_demand_countries                       
        self.F1_button2 = ttk.Button(self.frame1,text='Add',style='SgEC3.TButton',command=lambda:self.selected_transport_add(controller))   
        self.F1_button2.place(x=300,y=35,anchor="nw",width=50)     

        self.F1_cbb3 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.F1_cbb3.place(x=10,y=80,anchor="nw",width=150)  

        self.selected_transport_cb = {}
        self.selected_transport_cb_b = {}
        self.selected_transport_cb_v = {}
        self.selected_transport_f = {}
        self.selected_export_t = []
        self.selected_import_t = []

        #frame1_1             
        self.frame1_1 = ttk.LabelFrame(self.frame1, text='Transmission',style='SgEC.TLabelframe')
        self.frame1_1.place(x=370,y=10,anchor="nw",width=170, height=100)
        self.F1_1_check_b = []
        self.F1_1_check = []
        for i in range(len(controller.default_trans_i)):
            self.F1_1_check_b.append(i)
            self.F1_1_check.append(i)       
            self.F1_1_check_b[i] = tk.IntVar()
            self.F1_1_check_b[i].set(1)
            self.F1_1_check[i] = ttk.Checkbutton(self.frame1_1, text=controller.default_trans_i[i], variable=self.F1_1_check_b[i],style='SgEC.TCheckbutton')            
            self.F1_1_check[i].grid(column=i%2, row=i//2, sticky=tk.W)       
        self.F1_1_button = ttk.Button(self.frame1_1,text='All',style='SgEC3.TButton',command=lambda:self.select_all(controller,self.F1_1_check,self.F1_1_check_b))    
        self.F1_1_button.place(x=165,y=5,anchor="se",width=30) 

        #frame1_3             
        self.frame1_3 = ttk.LabelFrame(self.frame1, text='Distribution',style='SgEC.TLabelframe')
        self.frame1_3.place(x=540,y=10,anchor="nw",width=170, height=100)
        self.F1_3_check_b = []
        self.F1_3_check = []
        for i in range(len(controller.default_dist_i)):
            self.F1_3_check_b.append(i)
            self.F1_3_check.append(i)       
            self.F1_3_check_b[i] = tk.IntVar()
            self.F1_3_check_b[i].set(1)
            self.F1_3_check[i] = ttk.Checkbutton(self.frame1_3, text=controller.default_dist_i[i], variable=self.F1_3_check_b[i],style='SgEC.TCheckbutton')            
            self.F1_3_check[i].grid(column=i%2, row=i//2, sticky=tk.W)       
        self.F1_3_button = ttk.Button(self.frame1_3,text='All',style='SgEC3.TButton',command=lambda:self.select_all(controller,self.F1_3_check,self.F1_3_check_b))    
        self.F1_3_button.place(x=165,y=5,anchor="se",width=30) 

        #frame1_4             
        self.frame1_4 = ttk.LabelFrame(self.frame1, text='Application',style='SgEC.TLabelframe')
        self.frame1_4.place(x=710,y=10,anchor="nw",width=170, height=100)
        self.F1_4_check_b = []
        self.F1_4_check = []
        for i in range(len(controller.default_endu_i)):
            self.F1_4_check_b.append(i)
            self.F1_4_check.append(i)       
            self.F1_4_check_b[i] = tk.IntVar()
            self.F1_4_check_b[i].set(1)
            self.F1_4_check[i] = ttk.Checkbutton(self.frame1_4, text=controller.default_endu_i[i], variable=self.F1_4_check_b[i],style='SgEC.TCheckbutton')            
            self.F1_4_check[i].grid(column=i%2, row=i//2, sticky=tk.W)       
        self.F1_4_button = ttk.Button(self.frame1_4,text='All',style='SgEC3.TButton',command=lambda:self.select_all(controller,self.F1_4_check,self.F1_4_check_b))    
        self.F1_4_button.place(x=165,y=5,anchor="se",width=30) 

        #frame1_2
        self.frame1_2 = ttk.LabelFrame(self.frame1,text='Selected',style='SgEC.TLabelframe')
        self.frame1_2.place(x=10,y=125,anchor="nw",width=880, height =145)

        self.F1_2_canvas = tk.Canvas(self.frame1_2)
        self.F1_2_scrollbar = ttk.Scrollbar(self.frame1_2, orient="vertical", command=self.F1_2_canvas.yview)
        self.F1_2_scrollable_frame = ttk.Frame(self.F1_2_canvas,width=880,height=400,style='SgEC.TFrame')#
        self.F1_2_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.F1_2_canvas.configure(
                scrollregion=self.F1_2_canvas.bbox("all")
            )
        )
        self.F1_2_canvas.create_window((0, 0), window=self.F1_2_scrollable_frame, anchor="nw")
        self.F1_2_canvas.configure(yscrollcommand=self.F1_2_scrollbar.set)
        self.F1_2_canvas.place(x=0,y=0,width=880,height=115)#
        self.F1_2_scrollbar.pack(side="right", fill="y")

        self.frame1_2_1 = ttk.Frame(self.F1_2_scrollable_frame, style='SgEC.TFrame')
        self.frame1_2_1.place(x=0,y=0,anchor="nw",width=880, height =400) 

        self.F1_2_button1 = ttk.Button(self.frame1_2,text='Clear all',style='SgEC3.TButton',command = lambda: self.selected_transport_clear(controller))   
        self.F1_2_button1.place(x=875,y=5,anchor="se",width=100)   
 
        #frame2
        self.frame2 = misc.FrameTreeButton(self.scrollable_frame,width=300, height =300, text='Distance',search_c=lambda:self.search_default_dd(controller),import_c=lambda:self.import_file_dd(controller))
        self.frame2.place(x=940,y=10,anchor="nw") 
        self.F2_tree1=self.frame2.tree
        self.F2_tree1.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.F2_tree1,100,100,self.revise_dd,controller))                        

        #frame3
        self.frame3 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of exporting terminal',search_c=lambda:self.search_default_et(controller),import_c=lambda:self.import_file_et(controller))
        self.frame3.place(x=20,y=330,anchor="nw") 
        self.F3_tree1=self.frame3.tree

        #frame4
        self.frame4 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of importing terminal',search_c=lambda:self.search_default_it(controller),import_c=lambda:self.import_file_it(controller))
        self.frame4.place(x=640,y=330,anchor="nw") 
        self.F4_tree1=self.frame4.tree

        #frame5
        self.frame5 = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =300, text='Transport Cost Breakdown')
        self.frame5.place(x=20,y=650,anchor="nw") 
        self.F5_tree1 = self.frame5.tree

        self.F5_button1 = ttk.Button(self.frame5,text='Calculate',style='SgEC3.TButton',command=lambda:self.transport_calculate(controller))#    
        self.F5_button1.place(x=1215,y=5,anchor="se",width=80) 

        self.F5_label1 = ttk.Label(self.frame5,text='Year_1',style='SgEC2.TLabel')    
        self.F5_label1.place(x=625,y=5,anchor="se")         
        self.year_1= tk.IntVar()
        self.year_1.set(2021)            
        self.F5_entry1 = ttk.Entry(self.frame5,textvariable=self.year_1,font=self.c_style.f3)    
        self.F5_entry1.place(x=675,y=5,anchor="se",width=50) 
        self.F5_label2 = ttk.Label(self.frame5,text='Capacity_1',style='SgEC2.TLabel')    
        self.F5_label2.place(x=775,y=5,anchor="se")         
        self.capacity_1= tk.IntVar()
        self.capacity_1.set(1000)            
        self.F5_entry2 = ttk.Entry(self.frame5,textvariable=self.capacity_1,font=self.c_style.f3)    
        self.F5_entry2.place(x=825,y=5,anchor="se",width=50)    
        self.F5_label3 = ttk.Label(self.frame5,text='Year_2',style='SgEC2.TLabel')    
        self.F5_label3.place(x=925,y=5,anchor="se")         
        self.year_2= tk.IntVar()
        self.year_2.set(2040)            
        self.F5_entry3 = ttk.Entry(self.frame5,textvariable=self.year_2,font=self.c_style.f3)    
        self.F5_entry3.place(x=975,y=5,anchor="se",width=50) 
        self.F5_label4 = ttk.Label(self.frame5,text='Capacity_2',style='SgEC2.TLabel')    
        self.F5_label4.place(x=1075,y=5,anchor="se")         
        self.capacity_2= tk.IntVar()
        self.capacity_2.set(1000)            
        self.F5_entry4 = ttk.Entry(self.frame5,textvariable=self.capacity_2,font=self.c_style.f3)    
        self.F5_entry4.place(x=1125,y=5,anchor="se",width=50)    

        self.canvas_h2cost = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_h2cost.place(x=20,y=980,anchor="nw",width=1200, height =800)
        self.canvas2_h2cost = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas2_h2cost.place(x=20,y=1800,anchor="nw",width=1200, height =800)

        #frame10
        self.frame10 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of terminal',search_c=lambda:self.search_default_terminal(controller),import_c=lambda:self.import_file_terminal(controller))
        self.frame10.place(x=20,y=3000,anchor="nw") 
        self.F10_tree1=self.frame10.tree   

        #frame6
        self.frame6 = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of storage',style='SgEC.TLabelframe',search_c=lambda:self.search_default_storage(controller),import_c=lambda:self.import_file_storage(controller))
        self.frame6.place(x=640,y=3000,anchor="nw") 
        self.F6_tree1=self.frame6.tree 

        #frame7
        self.frame7 = misc.FrameTreeButton(self.scrollable_frame,width=400, height =300, text='Transmission',search_c=lambda:self.search_default_trans(controller),import_c=lambda:self.import_file_trans(controller))
        self.frame7.place(x=20,y=3320,anchor="nw") 
        self.F7_tree1=self.frame7.tree 

        #frame8
        self.frame8 = misc.FrameTreeButton(self.scrollable_frame,width=400, height =300, text='Distribution',search_c=lambda:self.search_default_dist(controller),import_c=lambda:self.import_file_dist(controller))
        self.frame8.place(x=420,y=3320,anchor="nw") 
        self.F8_tree1=self.frame8.tree   

        #frame9
        self.frame9 = misc.FrameTreeButton(self.scrollable_frame,width=400, height =300, text='End Use',search_c=lambda:self.search_default_endu(controller),import_c=lambda:self.import_file_endu(controller))
        self.frame9.place(x=820,y=3320,anchor="nw") 
        self.F9_tree1= self.frame9.tree  

        self.loading_from_project(controller)

    def loading_from_project(self,controller):
        for item in controller.user_transport:
            self.create_frame_cb(item,controller)
        #update
        self.update_terminal_storage_etc(controller)
        self.update_terminal_et_it(controller)
        #update
        self.search_default_dd(controller)
        #
        controller.update_steps_done()
        self.transport_calculate(controller)

    def select_all(self,controller,widget,widget_v):
        for index,_ in enumerate(widget_v):
            if widget_v[index].get() == 1:
                widget[index].state(['!selected'])
                widget_v[index].set(0)   
            else: 
                widget[index].state(['selected'])
                widget_v[index].set(1)

    def update_available_p_e(self,event,controller):
        self.available_p_e = []
        p_country = self.F1_cbb1.get()
        for item in controller.user_production:
            if p_country in item:
                item = item.split('_')
                item2 = item[1] + '_' + item[2]  
                self.available_p_e.append(item2)          

        self.F1_cbb3['values']=self.available_p_e

    def transport_calculate(self,controller):
        # col_p1,col_et1,col_t1,col_it1,col_d1,col_eu1,col_p2,col_et2,col_t2,col_it2,col_d2,col_eu2,col, = [],[],[],[],[],[],[],[],[],[],[],[],[]
        user_data = (controller.default_path,controller.default_endu,controller.default_dist,controller.default_trans,controller.default_terminal,controller.default_storage)

        diff = list(set(controller.user_transport_cost.index.tolist()).difference(set(controller.user_transport)))
        controller.user_transport_cost = controller.user_transport_cost.drop(diff,axis=0)
        new_index = list(set(controller.user_transport).difference(set(controller.user_transport_cost.index.tolist())))        
        
        tpd_1,tpd_2,year_1,year_2 = int(self.capacity_1.get()),int(self.capacity_2.get()),str(self.year_1.get()),str(self.year_2.get())

        for ccc in new_index:
            c_p_e_i_ii_iii_cc = ccc.split('_')
            (c,p,e,i,ii,iii,cc) = tuple(c_p_e_i_ii_iii_cc)
            
            c_ep = controller.user_electricity.loc[c,year_1]
            cc_ep = controller.user_electricity.loc[cc,year_1]
            c_ct = controller.user_ct.loc[c,year_1]
            cc_ct = controller.user_ct.loc[cc,year_1]
            c_lf = controller.user_lf.loc[c][0]
            cc_lf = controller.user_lf.loc[cc][0]
            c_rate = controller.user_lf.loc[c][1]
            cc_rate = controller.user_lf.loc[cc][1]
            temp= c+'_'+cc
            if i == 'LH2S' or  i == 'MCHS' or i == 'LNH3S':
                dt=controller.user_dd.loc[temp][2]
            elif i == 'CH70P':
                dt=controller.user_dd.loc[temp][0]   

            p_tpd, _ = transport.mass_flow(i_t_d_u=[i,ii,iii],demand=int(tpd_1),dt=dt,dd=20,sps=14,spd=14,user_data=user_data)
            cpe = c + '_' + p + '_' + e
            (_,_,_,_,_,h2_cost),_ = controller.tabs['H2_Production'].h2_production_cost(controller,cpe,p_tpd,year_1)

            _,_,cost,(break_p1,break_et1,break_t1,break_it1,break_d1,break_eu1),(break_p2,break_et2,break_t2,break_it2,break_d2,break_eu2) = transport.main_fun(i_t_d_u=[i,ii,iii],demand=int(tpd_1),
            dt=dt,dd=20,lfs=c_lf,lfd=cc_lf,ufs=0.95,ufd=0.95,sps=14,spd=14,drs=c_rate,drd=cc_rate,eps=c_ep,epd=cc_ep,gefs=0.42,gefd=0.42,
            effps=0.45,effpd=0.45,h2p=h2_cost,hef=0,cts=c_ct/100,ctd=cc_ct/100,fpt=0.115,fps=0.0368,user_data=user_data)

            pd_series = pd.Series({'Production':break_p1,'ExportT':break_et1,'Transmission':break_t1,'ImportT':break_it1,'Distribution':break_d1,'EndUser':break_eu1
            ,'Production1':break_p2,'ExportT1':break_et2,'Transmission1':break_t2,'ImportT1':break_it2,'Distribution1':break_d2,'EndUser1':break_eu2},name=ccc)
            
            controller.user_transport_cost = controller.user_transport_cost.append(pd_series, ignore_index = False)

        controller.user_transport_cost = controller.user_transport_cost.round(2)
        tree.treeview_show(self.F5_tree1,controller.user_transport_cost,500,100)
        controller.user_transport_cost.to_csv(controller.user_dir_transport+'user_h2transportcost.csv')
        self.plot_h2cost(controller)
           
    def plot_h2cost(self,controller):
        try: 
            self.figure_h2cost.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  
        if controller.user_transport_cost.shape[0] != 0:
            self.fig_h2cost = transport_figure.break_down_bar(controller.user_transport_cost.iloc[:,0:6],title='Landed Cost Breakdown by Entities')
            self.fig_h2cost.savefig(controller.user_dir_transport+'TransportCostBreakdown.png',dpi=100,bbox_inches='tight')
            self.figure_h2cost=FigureCanvasTkAgg(self.fig_h2cost,self.canvas_h2cost)
            self.figure_h2cost.draw()
            self.figure_h2cost.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
            self.figure_h2cost.get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.fig_h2cost,'Breakdown'))


        # self.fig_h2cost2 = transport_figure.break_down_bar(controller.user_transport_cost.iloc[:,6:12])
        # self.fig_h2cost2.savefig(controller.user_dir_transport+'TransportCostBreakdown2.png',dpi=100,bbox_inches='tight')
        # self.figure_h2cost2=FigureCanvasTkAgg(self.fig_h2cost2,self.canvas2_h2cost)
        # self.figure_h2cost2.draw()
        # self.figure_h2cost2.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)

    def create_frame_cb(self,item,controller):
        i = len(self.selected_transport_f)  
        f= ttk.Frame(self.frame1_2_1,style='SgEC.TFrame')
        v = tk.IntVar()
        c = ttk.Checkbutton(f, text=item, variable=v,style='SgEC.TCheckbutton')
        c.pack(side='left')
        v.set(1)
        f.grid(column=i%1, row=i//1, sticky=tk.W)      
        b = ttk.Button(f, text='✕', style='SgEC2.TButton',width=1.5, command=lambda:self.selected_transport_destroy(i,controller))#
        b.pack(side='left')     

        self.selected_transport_f[item] = f  # add frame, which includes checkbox and button. For clear action.
        self.selected_transport_cb_v[item] = v      

    def selected_transport_add(self,controller,event=None):
        production_c =self.F1_cbb1.get()
        tech_e = self.F1_cbb3.get()
        demand_c =self.F1_cbb2.get()  
        t = 0
        d = 0
        u = 0
        for (_,val) in enumerate(self.F1_1_check_b):
            if val.get() == 1:
                t = 1
                break          
        for (_,val) in enumerate(self.F1_3_check_b):
            if val.get() == 1:
                d = 1
                break  
        for (_,val) in enumerate(self.F1_4_check_b):
            if val.get() == 1:
                u = 1
                break         
        if production_c is '' or tech_e is ''  or demand_c is '' or t == 0 or d == 0 or u == 0:
            messagebox.showinfo('Warning','Please select at least one combination!')
            return
        ind = 0 
        for (index1,val1) in enumerate(self.F1_1_check_b):
            for (index2,val2) in enumerate(self.F1_3_check_b):
                for (index3,val3) in enumerate(self.F1_4_check_b):        
                    if val1.get() == 1 and val2.get() == 1 and val3.get() == 1:
                            item = production_c +'_' + tech_e + '_' + controller.default_trans_i[index1] +'_' + controller.default_dist_i[index2]+'_' + controller.default_endu_i[index3] +'_' + demand_c
                            
                            i_ii_iii = controller.default_trans_i[index1] +'_' + controller.default_dist_i[index2]+'_' + controller.default_endu_i[index3]

                            if i_ii_iii in controller.default_path.index.tolist():
                                if item in controller.user_transport:                
                                    pass                    
                                else:     
                                    self.create_frame_cb(item,controller)
                                    controller.user_transport.append(item)
                                    ind = 1
             
        if ind ==1:
            self.update_terminal_storage_etc(controller)
            self.update_terminal_et_it(controller)
        #update
        self.search_default_dd(controller)
        #
        controller.update_steps_done()

        self.transport_calculate(controller)
        
    def selected_transport_destroy(self,i,controller):    
        # item = controller.user_transport[i] # which one to destroy
        controller.user_transport.pop(i)  

        self.search_default_dd(controller)
        self.update_terminal_et_it(controller)
        self.update_terminal_storage_etc(controller)
        #
        controller.update_steps_done()
        self.transport_calculate(controller)

        for key in self.selected_transport_f:
            if self.selected_transport_f[key].winfo_exists():    
                self.selected_transport_f[key].destroy()                                         
        self.selected_transport_f = {}  
        self.selected_transport_cb_v = {}
        for items in controller.user_transport:  
            self.create_frame_cb(items,controller)

    def selected_transport_clear(self,controller):  
        for key in self.selected_transport_f:
            if self.selected_transport_f[key].winfo_exists():    
                self.selected_transport_f[key].destroy()           
        
        controller.user_transport = []
        self.selected_transport_f = {}          
        self.selected_transport_cb_v = {}
        
        #update 
        self.search_default_dd(controller)
        self.update_terminal_et_it(controller)
        self.update_terminal_storage_etc(controller)
        #
        controller.update_steps_done()
        self.transport_calculate(controller)

        try: 
            self.figure_h2cost.get_tk_widget().pack_forget()
            self.figure_h2cost2.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  

    def update_terminal_et_it(self,controller):
        self.selected_export_t = []
        self.selected_import_t = []

        for item in controller.user_transport:
            (c,_,_,i,_,_,cc)=tuple(item.split('_'))
            for k in controller.et_dict[i]:
                self.selected_export_t.append(c + '_' + k)
            for k in controller.it_dict[i]:
                self.selected_import_t.append(cc + '_' + k)

        self.search_default_et(controller)
        self.search_default_it(controller)        

    def update_terminal_storage_etc(self,controller):
        controller.user_path_iii = []
        for item in controller.user_transport:
            (_,_,_,i,ii,iii,_)=tuple(item.split('_'))
            i_ii_iii = i + '_' + ii + '_' + iii
            if i_ii_iii not in controller.user_path_iii:
                controller.user_path_iii.append(i_ii_iii)

        self.search_default_path(controller)

        controller.user_terminal_i_ii = misc.remove_none( np.unique(controller.user_path.iloc[:,[0,2,3,5,7,8]].values.flatten()) )
        controller.user_storage_i = misc.remove_none( np.unique(controller.user_path.iloc[:,[1,6]].values.flatten()) )
        controller.user_trans_i = misc.remove_none( np.unique(controller.user_path.iloc[:,[4]].values.flatten()) )
        controller.user_dist_i = misc.remove_none( np.unique(controller.user_path.iloc[:,[9]].values.flatten()) )
        endu = controller.user_path.iloc[:,[9]].values + '_' + controller.user_path.iloc[:,[10]].values
        controller.user_endu_i_ii = misc.remove_none( np.unique(endu.flatten()) )
        self.search_default_terminal(controller)
        self.search_default_storage(controller)
        self.search_default_trans(controller)
        self.search_default_dist(controller)
        self.search_default_endu(controller)

    def revise_dd(self,controller,row,column,new_value):
        controller.user_dd.loc[row,column] = float(new_value)
        controller.user_dd.to_csv(controller.user_dir_transport+'user_dd.csv')
    def revise_et(self,controller,row,column,new_value):
        controller.user_et.loc[row,column] = float(new_value)
        controller.user_et.to_csv(controller.user_dir_transport+'user_et.csv')
    def revise_it(self,controller,row,column,new_value):
        controller.user_it.loc[row,column] = float(new_value)
        controller.user_it.to_csv(controller.user_dir_transport+'user_it.csv')

    def revise_terminal(self,controller,row,column,new_value):
        controller.user_terminal.loc[row,column] = float(new_value)
        controller.user_terminal.to_csv(controller.user_dir_transport+'user_terminal.csv')
    def revise_storage(self,controller,row,column,new_value):
        controller.user_storage.loc[row,column] = float(new_value)
        controller.user_storage.to_csv(controller.user_dir_transport+'user_storage.csv')
    def revise_trans(self,controller,row,column,new_value):
        controller.user_tran.loc[row,column] = float(new_value)
        controller.user_tran.to_csv(controller.user_dir_transport+'user_tran.csv')
    def revise_dist(self,controller,row,column,new_value):
        controller.user_dist.loc[row,column] = float(new_value)
        controller.user_dist.to_csv(controller.user_dir_transport+'user_dist.csv')
    def revise_endu(self,controller,row,column,new_value):
        controller.user_endu.loc[row,column] = float(new_value)
        controller.user_endu.to_csv(controller.user_dir_transport+'user_endu.csv')

    def search_default_dd(self,controller):
        self.cc_list = []
        for production in controller.user_production_countries:
            for demand in controller.user_demand_countries:
                cc = production + '_' + demand
                self.cc_list.append(cc)

        controller.user_dd = misc.search_default(controller.user_dd,self.cc_list,controller.default_dd,['pipe','road','ship'],[0,0,0],'cc')      
        tree.treeview_show(self.F2_tree1,controller.user_dd,200,100)
        controller.user_dd.to_csv(controller.user_dir_transport+'user_dd.csv')

    def search_default_et(self,controller): 
        if controller.user_et.values != []:
            diff = list(set(controller.user_et.index.tolist()).difference(set(self.selected_export_t)))
            controller.user_et = controller.user_et.drop(diff,axis=0)    
        new_index = list(set(self.selected_export_t).difference(set(controller.user_et.index.tolist())))
        for n in new_index:
            (c,i,ii,iii)=tuple(n.split('_'))
            i_ii_iii = i + '_' + ii + '_' + iii
            lf = controller.user_lf.loc[c,'lf']  # country c must be in the user data bank after user select countries
            lfnp = misc.get_lf_ndarray(controller.default_et.columns.tolist(),lf)
            try:
                teda = controller.default_et.loc[i_ii_iii]
                controller.user_et = controller.user_et.append(pd.Series(teda*lfnp,name=n),ignore_index=False)   
            except KeyError:
                controller.user_et = controller.user_et.append(pd.Series(name=n),ignore_index=False)   
                text =  n + ' is not in "Terminal" data bank. Please provide"'
                messagebox.showinfo('Warning',text)    
  
        tree.treeview_show(self.F3_tree1,controller.user_et,300,100)
        controller.user_et.to_csv(controller.user_dir_transport+'user_et.csv')

    def search_default_it(self,controller):
        if controller.user_it.values != []:
            diff = list(set(controller.user_it.index.tolist()).difference(set(self.selected_import_t)))
            controller.user_it = controller.user_it.drop(diff,axis=0)    

        new_index = list(set(self.selected_import_t).difference(set(controller.user_it.index.tolist())))
        for n in new_index:
            (c,i,ii,iii)=tuple(n.split('_'))
            i_ii_iii = i + '_' + ii + '_' + iii
            lf = controller.user_lf.loc[c,'lf']  # country c must be in the user data bank after user select countries
            lfnp = misc.get_lf_ndarray(controller.default_et.columns.tolist(),lf)
            try:
                teda = controller.default_it.loc[i_ii_iii]
                controller.user_it = controller.user_it.append(pd.Series(teda*lfnp,name=n),ignore_index=False)   
            except KeyError:
                controller.user_it = controller.user_it.append(pd.Series(name=n),ignore_index=False)   
                text =  n + ' is not in "Terminal" data bank. Please provide"'
                messagebox.showinfo('Warning',text)    

        # controller.user_it = misc.search_default(controller.user_it,self.selected_import_t,controller.default_it2,controller.default_it2.columns.tolist(),0,'ci')      
        tree.treeview_show(self.F4_tree1,controller.user_it,300,100)
        controller.user_it.to_csv(controller.user_dir_transport+'user_it.csv')

    def search_default_path(self,controller):
        controller.user_path = misc.search_default(controller.user_path,controller.user_path_iii,controller.default_path,controller.default_path.columns.tolist(),0,'i_ii_iii')      
        controller.user_path.to_csv(controller.user_dir_transport+'user_path.csv')

    def search_default_terminal(self,controller):
        controller.user_terminal = misc.search_default(controller.user_terminal,controller.user_terminal_i_ii,controller.default_terminal,controller.default_terminal.columns.tolist(),0,'i_ii')      
        tree.treeview_show(self.F10_tree1,controller.user_terminal,100,100)
        controller.user_terminal.to_csv(controller.user_dir_transport+'user_terminal.csv')

    def search_default_storage(self,controller):
        controller.user_storage = misc.search_default(controller.user_storage,controller.user_storage_i,controller.default_storage,controller.default_storage.columns.tolist(),0,'i')      
        tree.treeview_show(self.F6_tree1,controller.user_storage,100,100)
        controller.user_storage.to_csv(controller.user_dir_transport+'user_storage.csv')

    def search_default_trans(self,controller):
        controller.user_trans = misc.search_default(controller.user_trans,controller.user_trans_i,controller.default_trans,controller.default_trans.columns.tolist(),0,'i')      
        tree.treeview_show(self.F7_tree1,controller.user_trans,100,100)
        controller.user_trans.to_csv(controller.user_dir_transport+'user_trans.csv')

    def search_default_dist(self,controller):
        controller.user_dist = misc.search_default(controller.user_dist,controller.user_dist_i,controller.default_dist,controller.default_dist.columns.tolist(),0,'i')      
        tree.treeview_show(self.F8_tree1,controller.user_dist,100,100)
        controller.user_dist.to_csv(controller.user_dir_transport+'user_dist.csv')

    def search_default_endu(self,controller):
        controller.user_endu = misc.search_default(controller.user_endu,controller.user_endu_i_ii,controller.default_endu,controller.default_endu.columns.tolist(),0,'i_ii')      
        tree.treeview_show(self.F9_tree1,controller.user_endu,100,100)
        controller.user_endu.to_csv(controller.user_dir_transport+'user_endu.csv')

    def import_file_dd(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_dd.csv')
        controller.user_dd = df if b == True else controller.user_dd
        tree.treeview_show(self.F2_tree1,controller.user_dd,200,100)

    def import_file_et(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_et.csv')
        controller.user_et = df if b == True else controller.user_et
        tree.treeview_show(self.F3_tree1,controller.user_et,300,100)

    def import_file_it(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_it.csv')
        controller.user_it = df if b == True else controller.user_it        
        tree.treeview_show(self.F4_tree1,controller.user_it,300,100)

    def import_file_terminal(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_terminal.csv')
        controller.user_terminal = df if b == True else controller.user_terminal
        tree.treeview_show(self.F10_tree1,controller.user_terminal,100,100)

    def import_file_storage(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_storage.csv')
        controller.user_storage= df if b == True else controller.user_storage
        tree.treeview_show(self.F6_tree1,controller.user_storage,100,100)

    def import_file_trans(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_trans.csv')
        controller.user_trans= df if b == True else controller.user_trans
        tree.treeview_show(self.F7_tree1,controller.user_trans,100,100)

    def import_file_dist(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_dist.csv')
        controller.user_dist= df if b == True else controller.user_dist
        tree.treeview_show(self.F8_tree1,controller.user_dist,100,100)

    def import_file_endu(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_endu.csv')
        controller.user_endu = df if b == True else controller.user_endu
        tree.treeview_show(self.F9_tree1,controller.user_endu,100,100)

"""
Optimization frame as Class
"""

class Optimization(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')        

        #Create Tab Control
        self.tabControl = ttk.Notebook(self,style='SgEC2.TNotebook')
        self.tab1 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        self.tabControl.add(self.tab1, text='Test')
        # self.tab2 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        # self.tabControl.add(self.tab2, text='Multiple Period')
        # self.tab3 = ttk.Frame(self.tabControl,style='SgEC.TFrame')
        # self.tabControl.add(self.tab3, text='H2 Supply Chain')
        self.tabControl.pack(expand=1, fill="both")

        self.create_tab1(controller)
        # self.create_tab2(controller)
        # self.create_tab3(controller)


    def create_tab1(self, controller):
        self.scrollable_frame = misc.ScrollableFrame(self,1280, 2000, 750)
        self.F1_label = ttk.Label(self.scrollable_frame,text='TAC:',style='SgEC2.TLabel')    
        self.F1_label.place(x=10,y=20,anchor="nw")         
        self.F1_tac= tk.StringVar()
        self.F1_entry = ttk.Entry(self.scrollable_frame,textvariable=self.F1_tac,font=self.c_style.f3)    
        self.F1_entry.place(x=70,y=20,anchor="nw",width=80) 
          
        self.F1_button=ttk.Button(self.scrollable_frame, text='Test',style='SgEC1.TButton',command= lambda:self.run_(controller))
        self.F1_button.place(x=10,y=80,anchor="nw",width=140)

    def run_(self,controller):
        TAC = gamspy.run_gams("H2SC.gms")
        self.F1_tac.set(TAC)

    # def create_tab1(self, controller):
    #     #tab1
    #     self.T1_canvas = tk.Canvas(self.tab1)
    #     self.T1_scrollbar = ttk.Scrollbar(self.tab1, orient="vertical", command=self.T1_canvas.yview)
    #     self.T1_scrollable_frame = ttk.Frame(self.T1_canvas,width=1280,height=1500,style='SgEC.TLabelframe')
    #     self.T1_scrollable_frame.bind(
    #         "<Configure>",
    #         lambda e: self.T1_canvas.configure(
    #             scrollregion=self.T1_canvas.bbox("all")
    #         )
    #     )
    #     self.T1_canvas.create_window((0, 0), window=self.T1_scrollable_frame, anchor="nw")
    #     self.T1_canvas.configure(yscrollcommand=self.T1_scrollbar.set)
    #     self.T1_canvas.place(x=0,y=0,width=1280,height=750)#
    #     self.T1_scrollbar.pack(side="right", fill="y")

    # def create_tab2(self, controller):
    #     #tab2
    #     self.T2_canvas = tk.Canvas(self.tab2)
    #     self.T2_scrollbar = ttk.Scrollbar(self.tab2, orient="vertical", command=self.T2_canvas.yview)
    #     self.T2_scrollable_frame = ttk.Frame(self.T2_canvas,width=1280,height=1500,style='SgEC.TLabelframe')
    #     self.T2_scrollable_frame.bind(
    #         "<Configure>",
    #         lambda e: self.T2_canvas.configure(
    #             scrollregion=self.T2_canvas.bbox("all")
    #         )
    #     )
    #     self.T2_canvas.create_window((0, 0), window=self.T2_scrollable_frame, anchor="nw")
    #     self.T2_canvas.configure(yscrollcommand=self.T2_scrollbar.set)
    #     self.T2_canvas.place(x=0,y=0,width=1280,height=750)#
    #     self.T2_scrollbar.pack(side="right", fill="y")

    #     #frame1     
    #     self.frame1 = ttk.LabelFrame(self.T2_scrollable_frame, text='Model Setting',style='SgEC.TLabelframe')
    #     self.frame1.place(x=20,y=10,anchor="nw",width=350, height =180)
    #     #frame1_1
    #     self.frame1_1 = ttk.LabelFrame(self.frame1, text='GAMS Setting',style='SgEC.TLabelframe')
    #     self.frame1_1.place(x=10,y=0,anchor="nw",width=160, height =150)
    #     self.F1_1_radio_b = tk.IntVar()
    #     self.F1_1_radio = ttk.Radiobutton(self.frame1_1, text="MILP", value=0,variable=self.F1_1_radio_b,style='SgEC.TRadiobutton')
    #     self.F1_1_radio.place(x=10,y=5,anchor="nw")         
    #     self.F1_1_radio = ttk.Radiobutton(self.frame1_1, text="MINLP", value=1,variable=self.F1_1_radio_b,style='SgEC.TRadiobutton')
    #     self.F1_1_radio.place(x=80,y=5,anchor="nw")         
    #     self.F1_1_label = ttk.Label(self.frame1_1,text='Time:',style='SgEC2.TLabel')    
    #     self.F1_1_label.place(x=10,y=60,anchor="w")         
    #     self.F1_1_time= tk.StringVar()
    #     self.F1_1_time.set('8 Hours')
    #     self.F1_1_entry = ttk.Entry(self.frame1_1,textvariable=self.F1_1_time,font=self.c_style.f3)    
    #     self.F1_1_entry.place(x=70,y=60,anchor="w",width=80) 
    #     #frame1_2
    #     self.frame1_2 = ttk.LabelFrame(self.frame1, text='OBJECTIVE',style='SgEC.TLabelframe')
    #     self.frame1_2.place(x=180,y=0,anchor="nw",width=160, height =150)             
    #     self.F1_2_button1=ttk.Button(self.frame1_2, text='Cost',style='SgEC1.TButton')
    #     self.F1_2_button1.place(x=80,y=5,anchor="n",width=140)        
    #     self.F1_2_button2=ttk.Button(self.frame1_2, text='CO2 Emission',style='SgEC1.TButton')
    #     self.F1_2_button2.place(x=80,y=45,anchor="n",width=140)       
    #     self.F1_2_button3=ttk.Button(self.frame1_2, text='Multi-Obj',style='SgEC1.TButton')
    #     self.F1_2_button3.place(x=80,y=85,anchor="n",width=140)

    # def create_tab3(self, controller):
        # self.T1_canvas1 = tk.Canvas(self.tab3)
        # self.T1_canvas1.place(x=10,y=10,anchor="nw",width=1000, height =600)
        # try: 
        #     self.T1_canvas1.get_tk_widget().pack_forget()
        # except AttributeError: 
        #     pass  
        # self.result_fig1= result.test_bar()
        # self.result1=FigureCanvasTkAgg(self.result_fig1,self.T1_canvas1)
        # self.result1.draw()
        # self.result1.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)    
        # toolbar=NavigationToolbar2Tk(self.result1,self.T1_canvas1)   
        # toolbar.update()
        # self.result1._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=1)

if __name__ == "__main__":        
    app = AppGUI('User','User')
    app.mainloop()