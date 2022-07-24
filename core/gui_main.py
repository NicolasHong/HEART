#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Define Main Interface and frames.
"""



from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard 
import tkinter as tk
from tkinter.constants import FALSE
import tkinter.font as tkFont
from tkinter import Widget, ttk
from tkinter import messagebox
from tkinter import scrolledtext
import math
import re
import webbrowser
import datetime
import time
from collections import defaultdict
import os
import sys
import zipfile
import pathlib
from multiprocessing import Process
import time
# Third Party
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from gams import *
from sqlalchemy import values

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))

# Local
from core import result
from core import gui_help
from core import gui_tool
from core import tree
from core import electrolysis as we
from core import custom
from core import projection
from core import production
from core import transport
from core import transport_figure
from core import miscellaneous as misc
from core import gamspy
from core import result_figure 

docs_dir = BASE_DIR / "docs"
docs_dir_figure = docs_dir / "figure"
docs_dir_default = docs_dir / "default"
docs_dir_default_basic = docs_dir_default /"basic_information"
docs_dir_default_production = docs_dir_default/"h2_production"
docs_dir_default_demand = docs_dir_default /"h2_demand"
docs_dir_default_transport = docs_dir_default /"h2_transport" 
docs_dir_default_optimization = docs_dir_default / "optimization" 

user_home = pathlib.Path(os.path.expanduser('~')) # find user_home dir
docs_dir_user =  user_home / "HEART"  # add a file named HEART
try:
    os.mkdir(docs_dir_user)
except FileExistsError:
    pass
try:
    os.mkdir(docs_dir_user/"User") # add a default file named User, if no one login. 
except FileExistsError:
    pass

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

        self.w, self.h = self.winfo_screenwidth(),self.winfo_screenheight() # self.w, self.h = tk.Tk.maxsize(self)

        self.geometry("{}x{}".format(self.w,self.h))# self.geometry("1280x800+100+0") #1920x1080
        self.update()
        self.title('HEART')   #u'H\u2082ERO'
        self.config(bg='white')
        # self.resizable(width=False, height=False)  
        self.protocol('WM_DELETE_WINDOW', self.exit) #
        self.state('zoomed')
        self.user_id, self.id_type = args   
        self.user_dir = docs_dir_user / self.user_id       
        self.user_dir_basic, self.user_dir_production, self.user_dir_demand, self.user_dir_transport, self.user_dir_optimization,self.user_dir_tool = misc.create_dir(self.user_dir)
        self.initialization()  
        self.update_idletasks() 
        self.update()   
        self.bind("<Configure>",lambda event:self.resize(event))
        self.bind_all("<MouseWheel>", lambda event:self.on_mousewheel(event))
        
    def resize(self,event):
        if event.widget != self:
            return
        if (self.w == self.winfo_width() and self.h == self.winfo_height()) or self.winfo_width() ==1 or self.winfo_height()==1:
            return
        self.w=self.winfo_width()
        self.h=self.winfo_height()
        self.tabControl.place(x=0,y=40,anchor="nw",width=self.w,height=self.h-40)#width=min(self.w,1280),height=min(self.h-40,760)
        for p in list(self.tabs):
            self.tabs[p].scrollable_frame.refresh_canvas(self.w,self.h-40-10)
            self.update()

    def on_mousewheel(self,event):
        try:    
            parent = event.widget.nametowidget(event.widget.winfo_parent())
            try:
                event.widget.yview_scroll(-1*int(event.delta/120), "units")
            except AttributeError:
                try:
                    parent.yview_scroll(-1*int(event.delta/120), "units")
                except AttributeError:
                    parent_parent = parent.nametowidget(parent.winfo_parent())
                    try:
                        parent_parent.yview_scroll(-1*int(event.delta/120), "units")
                    except AttributeError:
                        pass
        except AttributeError:
            pass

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
        self.filemenu_s_new.add_command(label='H2 Production',command= lambda: self.new_project('H2_Production'))
        self.filemenu_s_new.add_command(label='H2 Demand',command=lambda:self.new_project('H2_Demand'))
        self.filemenu_s_new.add_command(label='H2 Transport',command=lambda:self.new_project('H2_Transport'))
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
        self.helpmenu.add_command(label='H2SC Structure',command = lambda :self.help('H2SC_Structure'))
        self.helpmenu.add_command(label='Tool Framework',command = lambda :self.help('Tool_Framework'))        
        self.helpmenu.add_command(label='Tutorial',command = lambda :self.help('Tutorial'))
        self.helpmenu.add_command(label='Abbreviations',command = lambda :self.help('Abbreviations')) 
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

        # self.title1 = ttk.Label(self,text = 'H',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        # self.title1.place(x=10,y=20,anchor="w")     
        # self.title2 = ttk.Label(self,text = 'E',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        # self.title2.place(x=151,y=20,anchor="w")  
        # self.title3 = ttk.Label(self,text = 'A',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        # self.title3.place(x=286,y=20,anchor="w")  
        # self.title4 = ttk.Label(self,text = 'R',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        # self.title4.place(x=485,y=20,anchor="w")    
        # self.title5 = ttk.Label(self,text = 'T',style='SgEC1_r.TLabel')   #  u'SgEC H\u2080ERO'
        # self.title5.place(x=620,y=20,anchor="w")    

        # self.logo_image_file = tk.PhotoImage(file=docs_dir_figure / "Logo.png") 
        # self.logo = ttk.Label(self,image=self.logo_image_file)  #, bd=0height=40,width=280,bg='white',
        # self.logo.place(x=1280,y=20,anchor="e")

    # @misc.logit
    def create_tab_control(self):                
        self.tabControl = ttk.Notebook(self,style='SgEC1.TNotebook')     # Create Tab Control 
        self.tabs = {}
        self.tabControl.place(x=0,y=40,anchor="nw",width=self.winfo_width(),height=self.winfo_height()-40)
        self.update()
        # self.tabControl.place(x=0,y=40,anchor="nw",relwidth=1,relheight=1)

    # @misc.logit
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

    # @misc.logit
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
        # self.title1.destroy()
        # self.title2.destroy()
        # self.title3.destroy()
        # self.title4.destroy()
        # self.title5.destroy()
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
                misc.rewrite_txt(self.user_dir / 'ProjectType.txt','This is a project of ' +'"' + self.project +'"')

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
        # self.steps_done = []
        # if self.user_locations != [] and self.user_t.size != 0 and 0 not in self.steps_done:
        #     self.steps_done.append(0)
        # if self.user_production != [] and 1 not in self.steps_done:
        #     self.steps_done.append(1)
        # if self.user_demand != [] and 2 not in self.steps_done:
        #     self.steps_done.append(2)
        # if self.user_hsc != [] and 3 not in self.steps_done:
        #     self.steps_done.append(3)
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
            content = misc.read_txt(self.user_dir / "ProjectType.txt")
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

        filename = tk.filedialog.asksaveasfilename(title='Save Entire Project', initialfile=self.user_id,filetypes=[('ZIP','.zip'),('TAR','.tar'),('TAR.GZ','.tar.gz')], defaultextension='*.zip' ) #,initialdir=initialdir, initialfile=initialfile, 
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

    def help(self,tab): 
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
                  
        self.help_root.tabControl.select(self.help_root.tabs[tab])
        
        self.help_root.mainloop()
    
    def about_nus(self):
        webbrowser.open("http://www.nus.edu.sg/", new=0)

    def about_sgec(self):
        webbrowser.open("https://sgec.sg/", new=0)

    def about_exxon(self):
        webbrowser.open("https://www.exxonmobilchemical.com/en/", new=0)


    def load_default(self): #loading default data from Default File, named as default_X. 
        #default set
        self.default_c,self.default_g,self.default_p,self.default_e,self.default_i,self.default_t,self.default_d,self.default_e_ng,self.default_e_coal,self.default_e_biomass,self.default_e_lcoe = misc.read_set(docs_dir_default_basic / 'DefaultSets.xlsx')                           
        self.ptoe = misc.read_excel(docs_dir_default_basic / 'PtoE.xlsx')  
        self.default_clocation = misc.read_excel(docs_dir_default_basic / 'DefaultCLocation.xlsx')  
        self.default_gcountry=misc.read_excel(docs_dir_default_basic / 'DefaultGCountry.xlsx')
        self.default_b_y=int(self.default_t[0])
        self.default_e_y=int(self.default_t[-1])
        self.default_t=np.arange(self.default_b_y,self.default_e_y+1,1)
        self.default_t_s = [str(i) for i in self.default_t]
        # default electricity, energy, co2ds, lf, dd, etc
        self.default_ps = misc.read_excel(docs_dir_default_basic / 'DefaultPS.xlsx', index=2)  
        self.attributes = list(set([i[1] for i in self.default_ps.index.tolist()]))
        
        #default production technologies
        self.default_we = misc.read_excel(docs_dir_default_production / 'DefaultWE.xlsx')       
        self.default_h2p_tedp = misc.read_excel(docs_dir_default_production / 'DefaultH2P_TEDP.xlsx',index=3)
        
        #default demand, historical energy data, projection setting
        self.default_his_energy = misc.read_excel(docs_dir_default_demand / 'DefaultHISEnergy.xlsx',index=2)  
        self.default_proj_set = misc.read_excel(docs_dir_default_demand / 'DefaultProjectSetting.xlsx')

        #default transport related data
        self.default_terminalpath =  misc.read_excel(docs_dir_default_transport / 'DefaultTerminalPath.xlsx')
        self.tp_dict = misc.i_ii_dict(self.default_terminalpath.index.tolist())
        
        self.default_dd = misc.read_excel(docs_dir_default_transport / 'DefaultDD.xlsx', method=2,index=2)    

        self.default_delivery = misc.read_excel(docs_dir_default_transport / 'DefaultDelivery.xlsx')
        self.default_delivery_i = self.default_delivery.index.tolist()

        self.default_pathway = misc.read_excel(docs_dir_default_transport / 'DefaultPathway.xlsx') # for gui_tool
        self.default_path = misc.read_excel(docs_dir_default_transport / 'DefaultPath.xlsx')
        self.default_h2e_tede= misc.read_excel(docs_dir_default_transport / 'DefaultH2E_TEDE.xlsx') 
        self.default_end_i = list(np.unique(self.default_path.iloc[:,10].values))     
        self.e_dict = misc.i_ii_dict(self.default_h2e_tede.index.tolist())

        self.default_h2t_tedt=misc.read_excel(docs_dir_default_transport / 'DefaultH2T_TEDT.xlsx')
        self.default_h2t_tedt_g = self.default_h2t_tedt.rename_axis('location_form_form')
        self.default_h2s_teds=misc.read_excel(docs_dir_default_transport / 'DefaultH2S_TEDS.xlsx')
        self.default_h2s_teds_g = self.default_h2s_teds.rename_axis('location_form')
        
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
        # resource, utility, etc 
        self.user_ps = misc.read_csv(self.user_dir_basic / 'user_ps.csv',default = self.default_ps, index=2)
        default1 = pd.DataFrame(columns=['location','abbr.'])
        default1.set_index(['location','abbr.'],inplace=True)
        self.user_pr = misc.read_csv(self.user_dir_basic / 'user_pr.csv',default = default1, index=2)

        # country set
        self.user_locations = list(set([i[0] for i in self.user_ps.index.tolist()])) 
        self.user_gcountry = misc.read_csv(self.user_dir_basic / 'user_gcountry.csv',default = self.default_gcountry)
        self.user_countries = list(set(self.user_gcountry.loc[:,'country']))
        self.user_clocation = defaultdict(list)

        # time set
        if self.user_pr.columns.tolist() != []:
            self.user_b_y = int(self.user_pr.columns.tolist()[0])
            self.user_e_y = int(self.user_pr.columns.tolist()[-1]) 
        else:
            self.user_b_y = 2021
            self.user_e_y = 2050
        self.user_t=np.arange(self.user_b_y,self.user_e_y+1,1)
        self.user_t_s=[str(i) for i in self.user_t]
        
    def h2_production_data(self):
        #user production technologies
        self.user_we =  misc.read_csv(self.user_dir_production / 'user_we.csv',default = self.default_we)
        default1 = pd.DataFrame(columns=['location','production','energy','form'] + self.default_h2p_tedp.columns.tolist())
        default1.set_index(['location','production','energy','form'],inplace=True)
        default2 = pd.DataFrame(columns=['location','production','energy','form'])
        default2.set_index(['location','production','energy','form'],inplace=True)
        self.user_h2p_tedp =  misc.read_csv(self.user_dir_production / 'user_h2p_tedp.csv',default = default1,index=4)
        self.user_h2p_crfp =  misc.read_csv(self.user_dir_production / 'user_h2p_crfp.csv',default = default2,index=4)    
        self.user_h2p_efp = misc.read_csv(self.user_dir_production / 'user_h2p_efp.csv',default = default2,index=4)

        self.user_production = self.user_h2p_tedp.index.tolist()      
        self.user_production_locations = []  

        self.user_production_cost = pd.DataFrame(columns=['location','production','energy','form','CAPEX','FXOPEX','VAOPEX','CARBONT','CARBOND','H2COST'])
        self.user_production_cost.set_index(['location','production','energy','form'],inplace=True)
        self.user_production_cost_2 = pd.DataFrame(columns=['location','production','energy','form','CAPEX','FXOPEX','VAOPEX','CARBONT','CARBOND','H2COST'])
        self.user_production_cost_2.set_index(['location','production','energy','form'],inplace=True)   
        
    def h2_demand_data(self):    
        #user demand
        default1 = pd.DataFrame(columns=['location'])
        default1.set_index('location',inplace=True)
        default2 = pd.DataFrame(columns=['country','sector'])
        default2.set_index(['country','sector'],inplace=True)
        self.user_h2de = misc.read_csv(self.user_dir_demand / 'user_h2de.csv',default = default1 ) # only selected 
        self.user_h2de_c = misc.read_csv(self.user_dir_demand / 'user_h2de_c.csv',default = default2, index=2) # only selected 
        self.user_h2de_c_all = misc.read_csv(self.user_dir_demand / 'user_h2de_c_all.csv',default = default2, index=2) # all

        default3 = pd.DataFrame(columns=['country','sector'])
        default3.set_index(['country','sector'],inplace=True)         
        self.user_proj_set = misc.read_csv(self.user_dir_demand / 'user_proj_set.csv',default = default3, index=2) #

        self.user_demand = self.user_h2de.index.tolist()
        self.user_demand_locations = []

    def h2_transport_data(self):   
        #user transport 

        self.user_dd = misc.read_csv(self.user_dir_transport / 'user_dd.csv',default = self.default_dd)    
        self.user_dd_gg = self.user_dd.index.tolist()
        
        self.user_dd_ggi_dict = defaultdict(int)
        if self.user_dd_gg != []:
            df = misc.read_csv(self.user_dir_transport / 'user_dd_dict.csv',default = self.default_dd)    
            for key in df.to_dict('index')[0]:
                self.user_dd_ggi_dict[key] = df.to_dict('index')[0][key]
 
        self.user_delivery = misc.read_csv(self.user_dir_transport / 'user_delivery.csv',default = self.default_delivery) 
        self.user_delivery_i = self.user_delivery.index.tolist()
        
        self.user_delivery_i_dict = defaultdict(int)
        if self.user_delivery_i != []:
            df = misc.read_csv(self.user_dir_transport / 'user_delivery_dict.csv',default = self.default_delivery)    
            for key in df.to_dict('index')[0]:
                self.user_delivery_i_dict[key] = df.to_dict('index')[0][key]
        
        self.user_h2t_tedt= misc.read_csv(self.user_dir_transport / 'user_h2t_tedt.csv',default = self.default_h2t_tedt_g)  
        self.user_gtii = self.user_h2t_tedt.index.tolist()
        
        self.user_gtii_dict = defaultdict(int)
        if self.user_gtii != []:
            df = misc.read_csv(self.user_dir_transport / 'user_h2t_tedt_dict.csv',default = self.default_h2t_tedt_g)    
            for key in df.to_dict('index')[0]:
                self.user_gtii_dict[key] = df.to_dict('index')[0][key]
    
        self.user_h2s_teds = misc.read_csv(self.user_dir_transport / 'user_h2s_teds.csv',default = self.default_h2s_teds_g) 
        self.user_gsi = self.user_h2s_teds.index.tolist()
        
        self.user_gsi_dict = defaultdict(int)
        if self.user_gsi != []:
            df = misc.read_csv(self.user_dir_transport / 'user_h2s_teds_dict.csv',default = self.default_h2s_teds_g)    
            for key in df.to_dict('index')[0]:
                self.user_gsi_dict[key] = df.to_dict('index')[0][key]

        self.user_h2e_tede= misc.read_csv(self.user_dir_transport / 'user_h2e_tede.csv',default = self.default_h2e_tede) 
        self.user_geii = self.user_h2e_tede.index.tolist()
        
        self.user_geii_dict = defaultdict(int)
        if self.user_geii != []:
            df = misc.read_csv(self.user_dir_transport / 'user_h2e_tede_dict.csv',default = self.default_h2e_tede)    
            for key in df.to_dict('index')[0]:
                self.user_geii_dict[key] = df.to_dict('index')[0][key]

        default = pd.DataFrame(columns=['location'])
        default.set_index(['location'],inplace=True)
        self.user_gd_dict = defaultdict(int)
        if self.user_geii != []:
            df = misc.read_csv(self.user_dir_transport / 'user_h2e_location_dict.csv',default=default)    
            for key in df.to_dict('index')[0]:
                self.user_gd_dict[key] = df.to_dict('index')[0][key]

        default1 = pd.DataFrame(columns=['location_form_form'])
        default1.set_index(['location_form_form'],inplace=True)
        default2 = pd.DataFrame(columns=['location_form'])
        default2.set_index(['location_form'],inplace=True)
        
        self.user_h2t_crft= misc.read_csv(self.user_dir_transport / 'user_h2t_crft.csv',default = default1)  
        self.user_h2t_eft= misc.read_csv(self.user_dir_transport / 'user_h2t_eft.csv',default = default1)  
        self.user_h2e_crfe= misc.read_csv(self.user_dir_transport / 'user_h2e_crfe.csv',default = default1) 
        self.user_h2e_mcfe= misc.read_csv(self.user_dir_transport / 'user_h2e_mcfe.csv',default = default1)        
        self.user_h2s_crfs = misc.read_csv(self.user_dir_transport / 'user_h2s_crfs.csv',default = default2) 
   
        default1 = pd.DataFrame(columns=['HSC','P','T1_In','T1_Out','T2_In','T2_Out','T3_In','T3_Out','T4_In','T4_Out','E_In','E_Out',
        'P_x','T1_In_x','T1_Out_x','T2_In_x','T2_Out_x','T3_In_x','T3_Out_x','T4_In_x','T4_Out_x','E_In_x','E_Out_x',
        'P_e','T1_In_e','T1_Out_e','T2_In_e','T2_Out_e','T3_In_e','T3_Out_e','T4_In_e','T4_Out_e','E_In_e','E_Out_e'])
        default1.set_index('HSC',inplace=True)
        self.user_hsc_cost = misc.read_csv(self.user_dir_transport / 'user_hsc_cost.csv',default = default1) 
        # self.user_hsc = self.user_hsc_cost.index.tolist()
        self.user_hsc = misc.read_csv(self.user_dir_transport / 'user_hsc.csv',default=default1).index.tolist() 
        default2 = pd.DataFrame(columns=['location'])
        default2.set_index('location',inplace=True)
        self.user_h2ip = misc.read_csv(self.user_dir_transport / 'user_h2ip.csv',default=default2) 
        self.user_h2ie = misc.read_csv(self.user_dir_transport / 'user_h2ie.csv',default=default2)

    def optimization_data(self):
        default1 = pd.DataFrame(columns=['case','TC','TCO2','TBD1','TBD2','TBD3','TBD4'])
        default1.set_index('case',inplace=True)
        default2 = pd.DataFrame(columns=['case','location','production','energy','form'])
        default2.set_index(['case','location','production','energy','form'],inplace=True)
        default3 = pd.DataFrame(columns=['case','location','form'])
        default3.set_index(['case','location','form'],inplace=True)
        default4 = pd.DataFrame(columns=['case','location'])
        default4.set_index(['case','location'],inplace=True)
        default5 = pd.DataFrame(columns=['case','location','location2','form'])
        default5.set_index(['case','location','location2','form'],inplace=True) 
        default6 = pd.DataFrame(columns=['case','location','location2','form','form2'])
        default6.set_index(['case','location','location2','form','form2'],inplace=True) 
        default7 = pd.DataFrame(columns=['case','country'])
        default7.set_index(['case','country'],inplace=True) 

        self.user_result = misc.read_csv(self.user_dir_optimization / 'user_result.csv',default=default1) 
        self.user_case = self.user_result.index.tolist()       
        self.user_result_cgp= misc.read_csv(self.user_dir_optimization / 'user_result_cgp.csv',default=default3,index=3)
        self.user_result_cgta = misc.read_csv(self.user_dir_optimization / 'user_result_cgta.csv',default=default3,index=3)
        self.user_result_cgtb = misc.read_csv(self.user_dir_optimization / 'user_result_cgtb.csv',default=default3,index=3)
        self.user_result_cgu = misc.read_csv(self.user_dir_optimization / 'user_result_cgu.csv',default=default3,index=3)
        
        self.user_result_c2gp = misc.read_csv(self.user_dir_optimization / 'user_result_c2gp.csv',default=default3,index=3)
        self.user_result_c2gta = misc.read_csv(self.user_dir_optimization / 'user_result_c2gta.csv',default=default3,index=3)
        self.user_result_c2gtb = misc.read_csv(self.user_dir_optimization / 'user_result_c2gtb.csv',default=default3,index=3)
        self.user_result_c2gu = misc.read_csv(self.user_dir_optimization / 'user_result_c2gu.csv',default=default3,index=3)
        
        self.user_result_prt = misc.read_csv(self.user_dir_optimization / 'user_result_prt.csv',default=default2,index=5)
        self.user_result_prn = misc.read_csv(self.user_dir_optimization / 'user_result_prn.csv',default=default2,index=5)

        self.user_result_crt = misc.read_csv(self.user_dir_optimization / 'user_result_crt.csv',default=default4,index=2)
        self.user_result_invt = misc.read_csv(self.user_dir_optimization / 'user_result_invt.csv',default=default4,index=2)
        self.user_result_invtc = misc.read_csv(self.user_dir_optimization / 'user_result_invtc.csv',default=default7,index=2)

        self.user_result_dtt = misc.read_csv(self.user_dir_optimization / 'user_result_dtt.csv',default=default5,index=4)
        self.user_result_dtd = misc.read_csv(self.user_dir_optimization / 'user_result_dtd.csv',default=default6,index=5)
"""
Welcome_Page frame as Class
"""

class Welcome(ttk.Frame):

    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
        
        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(), parent.winfo_height()-10, parent.winfo_height()-10)
        self.update()

        self.lable2 = ttk.Label(self.scrollable_frame,text='About HEART...',style='SgEC1.TLabel')    # + u'H\u2082ERO...'
        self.lable2.place(x=320,y=40,anchor="n")    
        self.framework_file = tk.PhotoImage(file=docs_dir_figure /'Framework2.png') 
        self.framework = ttk.Label(self.scrollable_frame,image=self.framework_file)  #, bd=0height=40,width=280,bg='white',
        self.framework.place(x=320,y=80,anchor="n")

        self.lable1 = ttk.Label(self.scrollable_frame,text='H2SC Structure...',style='SgEC1.TLabel')    
        self.lable1.place(x=960,y=40,anchor="n")     
        # self.lable1.place(relx=320/1280,y=40,anchor="n")       
        self.structure_file = tk.PhotoImage(file=docs_dir_figure /'Structure2.png') 
        self.structure = ttk.Label(self.scrollable_frame,image=self.structure_file)  #, bd=0height=40,width=280,bg='white',
        self.structure.place(x=960,y=80,anchor="n")

        self.structure.bind('<Button-1>',lambda event:controller.help('H2SC_Structure'))
        self.framework.bind('<Button-1>',lambda event:controller.help('Tool_Framework'))

        self.lable3 = ttk.Label(self.scrollable_frame,text="What's New?",style='SgEC1.TLabel')    
        self.lable3.place(x=320,y=450,anchor="n")    

        whatsnew='The major updates in this version:' + '\n' + \
            'See our published paper: Hydrogen Economy Assessment & Resource Tool (HEART): A python-based tool for ASEAN H2 roadmap study, International Journal of Hydrogen Energy, 2022, 47(52), 21897-21907.' + '\n' + \
            'https://www.sciencedirect.com/science/article/pii/S0360319922020286' + '\n' +\
            '  ' + '\n'+ '\n'+ \
            '  '
        self.news = scrolledtext.ScrolledText(self.scrollable_frame,font=self.c_style.f3)    
        self.news.place(x=120,y=500,anchor="nw",height=200,width=450)  
        self.news.insert('end',whatsnew)
        self.news["state"] = 'disable'

        self.lable4 = ttk.Label(self.scrollable_frame,text='Getting Started...',style='SgEC1.TLabel')    
        self.lable4.place(x=960,y=450,anchor="n")    

        self.button1 = ttk.Button(self.scrollable_frame,text='H2 Production',style='SgEC4.TButton',command= lambda: controller.new_project('H2_Production'))    
        self.button1.place(x=750,y=500,anchor="nw",width=200)   
        self.button2 = ttk.Button(self.scrollable_frame,text='H2 Demand',style='SgEC4.TButton',command=lambda:controller.new_project('H2_Demand'))    
        self.button2.place(x=980,y=500,anchor="nw",width=200)   
        self.button3 = ttk.Button(self.scrollable_frame,text='H2 Transport',style='SgEC4.TButton',command=lambda:controller.new_project('H2_Transport'))    
        self.button3.place(x=750,y=550,anchor="nw",width=200)   
        self.button4 = ttk.Button(self.scrollable_frame,text='Optimization',style='SgEC4.TButton',command=lambda:controller.new_project('Optimization'))    
        self.button4.place(x=980,y=550,anchor="nw",width=200)   
        self.button5 = ttk.Button(self.scrollable_frame,text='Turn to Tutorial',style='SgEC4.TButton',command = lambda:controller.help('Tutorial'))    
        self.button5.place(x=750,y=600,anchor="nw",width=200)   
        self.button6 = ttk.Button(self.scrollable_frame,text='Turn to Abbreviation',style='SgEC4.TButton',command= lambda:controller.help('Abbreviations'))    
        self.button6.place(x=980,y=600,anchor="nw",width=200)           
        self.button7 = ttk.Button(self.scrollable_frame,text='Documents',style='SgEC4.TButton')    
        self.button7.place(x=750,y=650,anchor="nw",width=200)   
        self.button8 = ttk.Button(self.scrollable_frame,text='Support',style='SgEC4.TButton')    
        self.button8.place(x=980,y=650,anchor="nw",width=200)          

"""
Basic_Information frame as Class
"""

class Basic_Information(ttk.Frame):
    def __init__(self, parent, controller): #parent: where to put this Frame, controller: who is controlling this Frame
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self, width, parent.winfo_width(), 1200, parent.winfo_height()-10)
        self.update()

        # Main Frame
        self.frame_main = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=300, height =400)
        
        self.FM_label_be_y = ttk.Label(self.frame_main,text='Analysis Years:',style='SgEC2.TLabel')    
        self.FM_label_be_y.place(x=20,y=5,anchor="nw")                     
        self.analysis_years = tk.StringVar()
        self.analysis_years.set(str(controller.user_b_y) +'-'+ str(controller.user_e_y))
        self.FM_entry_be_y = ttk.Entry(self.frame_main,textvariable=self.analysis_years,font=self.c_style.f3)    
        self.FM_entry_be_y.place(x=160,y=5,anchor="nw",width=120)       
        self.FM_entry_be_y.bind('<Return>', lambda event:self.update_t(event,controller))    
        
        self.FM_lable1 = ttk.Label(self.frame_main,text='Country:',style='SgEC2.TLabel')    
        self.FM_lable1.place(x=20,y=45,anchor="nw")    
        self.FM_cbb_country = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox') 
        self.FM_cbb_country["values"]=controller.default_c
        self.FM_cbb_country.place(x=120,y=45,anchor="nw",width=160)     
        self.FM_cbb_country.bind("<<ComboboxSelected>>",lambda event:self.refresh_cbb_location(item=self.FM_cbb_country.get(),controller=controller))
        
        self.FM_lable_location = ttk.Label(self.frame_main,text='Location:',style='SgEC2.TLabel')    
        self.FM_lable_location.place(x=20,y=85,anchor="nw")    
        self.FM_cbb_location = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox') 
        self.FM_cbb_location.place(x=120,y=85,anchor="nw",width=160)     
        self.FM_cbb_location.bind("<<ComboboxSelected>>",lambda event:self.user_locations_add(location=self.FM_cbb_location.get(),country=self.FM_cbb_country.get(),controller=controller))
        self.FM_cbb_location.bind('<Return>', lambda event:self.user_locations_add(location=self.FM_cbb_location.get(),country=self.FM_cbb_country.get(),controller=controller))   
      
        self.FM_button_add = ttk.Button(self.frame_main,text='Add',style='SgEC3.TButton',command= lambda :self.user_locations_add(location=self.FM_cbb_location.get(),country=self.FM_cbb_country.get(),controller=controller))    
        self.FM_button_add.place(x=20,y=125,anchor="nw",width=60)
        self.FM_button_delete = ttk.Button(self.frame_main,text='Delete',style='SgEC3.TButton',command= lambda :self.user_locations_delete(controller))    
        self.FM_button_delete.place(x=90,y=125,anchor="nw",width=80)
        self.FM_button_deleteall = ttk.Button(self.frame_main,text='Delete All',style='SgEC3.TButton',command= lambda :self.user_locations_clear(controller))    
        self.FM_button_deleteall.place(x=180,y=125,anchor="nw",width=100)

        self.FM_frame_gc = misc.FrameTreeButton(self.frame_main,width=260,height=200,text='Locations') 
        self.FM_frame_gc.place(x=20,y=170,anchor="nw") 
        self.FMGC_tree = self.FM_frame_gc.tree
        self.FMGC_tree.bind('<<TreeviewSelect>>',lambda event:self.FM_tree_cg_selected(event,controller))  

        self.display_option = tk.IntVar()
        self.display_option.set(2)
        self.FM_rb_1 = ttk.Radiobutton(self.frame_main, text='Selected', variable=self.display_option,value=1,style='SgEC.TCheckbutton')
        self.FM_rb_1.place(x=120,y=165,anchor="nw") 
        self.FM_rb_2 = ttk.Radiobutton(self.frame_main, text='All', variable=self.display_option,value=2,style='SgEC.TCheckbutton')
        self.FM_rb_2.place(x=220,y=165,anchor="nw") 
        self.FM_rb_2.bind('<Button-1>', lambda event:self.refresh_tables(controller,selected=None))   

        #frame projection setting
        self.frame_ps = misc.FrameTreeButton(self.scrollable_frame,width=900,height=400,text='Projection Settings (Editable)',x_tree=False,fun_2_n='Import',fun_2=lambda:self.import_file_ps(controller),
            box_width_1 = 100, box_width_2 =100,fun_1_n='Project',fun_1=lambda:self.re_project(controller)) 
        self.frame_ps.place(x=340,y=10,anchor="nw") 
        self.FPS_tree = self.frame_ps.tree
        self.FPS_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FPS_tree,[100,100,300],100,self.revise_ps,controller,index=2))    
        self.frame_ps.box_1.bind("<<ComboboxSelected>>",lambda event:self.refresh_FPS(controller))
        self.frame_ps.box_2.bind("<<ComboboxSelected>>",lambda event:self.refresh_FPS(controller))

        self.frame_pr = misc.FrameTreeButton(self.scrollable_frame,width=600,height=400,text='Projection Results (Editable)',fun_2_n='Import',fun_2=lambda:self.import_file_pr(controller),
            box_width_1 = 100, box_width_2 =100,fun_1_n='Plot',fun_1=lambda:self.plot_pr(controller) ) 
        self.frame_pr.place(x=20,y=430,anchor="nw") 
        self.FPR_tree = self.frame_pr.tree
        self.FPR_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FPR_tree,100,100,self.revise_pr,controller,index=2))    
        self.frame_pr.box_1.bind("<<ComboboxSelected>>",lambda event:self.refresh_FPR(controller))
        self.frame_pr.box_2.bind("<<ComboboxSelected>>",lambda event:self.refresh_FPR(controller))

        self.canvas=tk.Canvas(self.scrollable_frame)
        self.canvas.place(x=640,y=430,anchor="nw",width=600, height =400)

        self.loading_from_project(controller)

    def loading_from_project(self,controller):
        self.update_box(controller)
        tree.treeview_show(self.FMGC_tree,controller.user_gcountry,150,150)
        #update clocation
        self.update_clocation(controller)
        #update table to show all
        self.refresh_tables(controller)
        self.update_attribute(controller)
        #update page
        self.update_user_locations_pages(controller)

    def refresh_cbb_location(self,item,controller):
        self.FM_cbb_location.delete(0, "end")
        temp = list(set(controller.default_clocation.loc[item].tolist()))
        if np.nan in temp:
            temp.remove(np.nan) # remove NaN
        self.FM_cbb_location['values']= temp

    def refresh_FPS(self,controller):
        l = self.frame_ps.box_1.get()
        abbr = self.frame_ps.box_2.get()
        if l == 'location' and abbr == 'abbr.':
            return         
        if l != 'location' and abbr != 'abbr.':
            df = controller.user_ps.loc[(l,abbr),:].to_frame().T
        elif l == 'location':
            df = controller.user_ps.loc[pd.IndexSlice[:,abbr],:]
        elif abbr == 'abbr.':
            df = controller.user_ps.loc[pd.IndexSlice[l,:],:]
        
        tree.treeview_show(self.FPS_tree,df,[100,100,300],100)
        
    def refresh_FPR(self,controller):
        l = self.frame_pr.box_1.get()
        abbr = self.frame_pr.box_2.get()
        if l == 'location' and abbr == 'abbr.':
            return       
        if l != 'location' and abbr != 'abbr.':
            df = controller.user_pr.loc[(l,abbr),:].to_frame().T
        elif l == 'location':
            df = controller.user_pr.loc[pd.IndexSlice[:,abbr],:]
        elif abbr == 'abbr.':
            df = controller.user_pr.loc[pd.IndexSlice[l,:],:]
        
        tree.treeview_show(self.FPR_tree,df,100,100)

    def re_project(self,controller):
        selected = tree.treeview_current_selection(self.FPS_tree,value=True,index=2)
        if selected == []:
            messagebox.showinfo('Warning','Please select rows for re-projection!')
            return
        df = controller.user_ps.loc[selected,:]
        new_projection = projection.projection(df,controller.user_t_s)
        
        controller.user_pr = controller.user_pr.drop(selected,axis=0)
        controller.user_pr = controller.user_pr.append(new_projection,ignore_index=False)
        controller.user_pr = controller.user_pr.sort_index(axis=1)
        controller.user_pr.to_csv(controller.user_dir_basic/'user_pr.csv') 
        tree.treeview_show(self.FPR_tree,controller.user_pr,100,100,selected)

    def plot_pr(self,controller):
        selected = tree.treeview_current_selection(self.FPR_tree,value=True,index=2)
        if selected == []:
            messagebox.showinfo('Warning','Please select rows for plotting!')
            return
        df = controller.user_pr.loc[selected,:].sort_index(axis=1)
        
        try: 
            self.canvas_attached.get_tk_widget().pack_forget()
        except AttributeError: 
            pass
        ylabel = self.frame_pr.box_2.get()
        fig= result_figure.curve_year([df],xlabel='Year',ylabel=ylabel)
        self.canvas_attached=FigureCanvasTkAgg(fig,self.canvas)
        self.canvas_attached.draw()
        self.canvas_attached.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)    
        self.canvas_attached._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=1)
        # self.canvas_attached._tkcanvas
        self.canvas_attached.get_tk_widget().bind('<Button-1>', lambda event:misc.save_fig(event,fig,controller.user_dir,'projection.png'))
        self.canvas_attached.get_tk_widget().configure(scrollregion=(0,0,0,400))

    def update_box(self,controller):
        self.frame_ps.box_1['values'] = ['location'] + controller.user_locations
        self.frame_ps.box_2['values'] = ['abbr.'] + controller.attributes
        self.frame_ps.box_1.set('location')
        self.frame_ps.box_2.set('abbr.')  
        self.frame_pr.box_1['values'] = ['location'] + controller.user_locations
        self.frame_pr.box_2['values'] = ['abbr.'] + controller.attributes   
        self.frame_pr.box_1.set('location')
        self.frame_pr.box_2.set('abbr.')

    def update_data(self,controller):
        # update user_ps first
        controller.user_ps = misc.find_default(controller.user_ps,controller.user_locations,controller.user_gcountry,controller.default_ps)
        # update user_pr 
        new_projection = projection.projection(controller.user_ps,controller.user_t_s)
        controller.user_pr = misc.find_default(controller.user_pr,controller.user_locations,controller.user_gcountry,new_projection)
        controller.user_pr = controller.user_pr.sort_index(axis=1)
        # save
        self.save_to_csv(controller)

    def revise_ps(self,controller,row_val,col_val,new_value):
        controller.user_ps.loc[row_val,col_val] = float(new_value)
        controller.user_ps.to_csv(controller.user_dir_basic/'user_ps.csv')

    def revise_pr(self,controller,row_val,col_val,new_value):
        controller.user_pr.loc[row_val,col_val] = float(new_value)
        controller.user_pr.to_csv(controller.user_dir_basic/'user_pr.csv')  

    def import_file_ps(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_ps.csv',index=2)
        controller.user_ps = df if b == True else controller.user_ps
        tree.treeview_show(self.FPS_tree,controller.user_ps,[100,100,300],100)

    def import_file_pr(self,controller): 
        b,df = misc.import_file(controller.user_dir_basic,'user_pr.csv',index=2)
        controller.user_pr = df if b == True else controller.user_pr
        controller.user_pr = controller.user_pr.sort_index(axis=1)
        tree.treeview_show(self.FPR_tree,controller.user_pr,100,100)

    def user_locations_add(self,location,country,controller):
        if location == '' or country == '':
            messagebox.showinfo('Warning','Not completed!')
            return 
        if location in controller.user_locations:
            messagebox.showinfo('Warning','Exists! Please select another one')
            return
        if location not in controller.default_g:
            if country not in controller.user_countries:
                messagebox.showinfo('Warning',location + ' is not in Databank! Default data is adopted. Please check and revise!')
            else:
                messagebox.showinfo('Warning',location + ' is not in Databank! Default data as location in the same country is adopted. Please check and revise!')
        
        self.FM_cbb_location.delete(0, "end") 
        controller.user_locations.append(location)
        controller.user_gcountry.loc[location] = country
        tree.treeview_show(self.FMGC_tree,controller.user_gcountry,150,150)
        controller.user_gcountry.to_csv(controller.user_dir_basic/'user_gcountry.csv')
        controller.user_countries = list(set(controller.user_gcountry.loc[:,'country']))
        
        controller.user_clocation[country].append(location)
        #update data
        self.update_box(controller)
        self.update_data(controller)
        #update table to show new location 
        self.refresh_tables(controller,selected=[location])
        self.update_attribute(controller)
        #update page
        self.update_user_locations_pages(controller)    

    def user_locations_delete(self,controller):
        selected = tree.treeview_current_selection(self.FMGC_tree,value=True)
        selected.reverse()
        for i in selected:
            controller.user_locations.remove(i)
        to_drop =list(set(controller.user_gcountry.index.tolist()).difference(set(controller.user_locations)))
        controller.user_gcountry= controller.user_gcountry.drop(index=to_drop)
        tree.treeview_show(self.FMGC_tree,controller.user_gcountry,150,150)
        controller.user_gcountry.to_csv(controller.user_dir_basic/'user_gcountry.csv')
        controller.user_countries = list(set(controller.user_gcountry.loc[:,'country']))
        # update clocation
        self.update_clocation(controller)
        #update data
        self.update_box(controller)
        self.update_data(controller)
        #update table to show all
        self.refresh_tables(controller)
        self.update_attribute(controller)
        #update page
        self.update_user_locations_pages(controller)        

    def user_locations_clear(self,controller):
        controller.user_locations = []
        controller.user_gcountry= controller.user_gcountry.drop(index=controller.user_gcountry.index)
        tree.treeview_show(self.FMGC_tree,controller.user_gcountry,150,150)
        controller.user_gcountry.to_csv(controller.user_dir_basic/'user_gcountry.csv')
        controller.user_countries = list(set(controller.user_gcountry.loc[:,'country']))
        # update clocation
        controller.user_clocation = defaultdict(list)
        ##update data
        self.update_box(controller)
        self.update_data(controller)
        #update table to show all
        self.refresh_tables(controller)
        self.update_attribute(controller)
        #update page
        self.update_user_locations_pages(controller)  

    def update_attribute(self,controller):
        pass
          
    def FM_tree_cg_selected(self,event,controller):
        if self.display_option.get() == 2:
            pass
        else:
            self.refresh_tables(controller,selected=tree.treeview_current_selection(self.FMGC_tree,value=True))

    def update_clocation(self,controller):
        controller.user_clocation = defaultdict(list)
        for country in controller.user_countries:
            for location in controller.user_locations:
                if controller.user_gcountry.loc[location,'country'] == country:
                    controller.user_clocation[country].append(location)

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
            controller.user_pr = controller.user_pr.loc[:,controller.user_t_s]
            controller.user_pr = controller.user_pr.sort_index(axis=1)

        if to_add != []:
            controller.user_pr = controller.user_pr.drop(to_drop,axis=1)
            new_projection = projection.projection(controller.user_ps,to_add)
            new = controller.user_pr.columns.tolist() + to_add
            controller.user_pr = controller.user_pr.reindex(columns=new)
            controller.user_pr.loc[:,to_add]=new_projection.loc[:,to_add]
            controller.user_pr = controller.user_pr.sort_index(axis=1)   
  
        self.save_to_csv(controller)
        self.refresh_tables(controller)

        self.update_user_locations_pages(controller)

    def save_to_csv(self,controller):
        controller.user_ps.to_csv(controller.user_dir_basic/'user_ps.csv') 
        controller.user_pr.to_csv(controller.user_dir_basic/'user_pr.csv') 

    def refresh_tables(self,controller,selected=None):
        tree.treeview_show(self.FPS_tree,controller.user_ps,[100,100,300],100,selected)
        tree.treeview_show(self.FPR_tree,controller.user_pr,100,100,selected)
        
    #### Need to update data in other pages
    def update_user_locations_pages(self,controller):
        try:
            controller.tabs['H2_Production'].FM_cbb_location["values"]= controller.user_locations
        except KeyError:
            pass
        try:
            for i in controller.tabs['H2_Transport'].FM_cbb_tg:
                controller.tabs['H2_Transport'].FM_cbb_tg[i]["values"]= controller.user_locations
        except KeyError: # KeyError if 'H2_Transport' tab does not exists. 
            pass
        try:
            controller.tabs['H2_Demand'].FM_cbb["values"]= controller.user_countries   
        except KeyError:
            pass
        try:
            controller.tabs['H2_Transport'].FM_cbb_t["values"]= controller.user_t_s
            controller.tabs['H2_Transport'].FM_cbb_t.current(0)
        except KeyError:
            pass
        try:
            controller.tabs['H2_Production'].FC_cbb_year1["values"]= controller.user_t_s
            controller.tabs['H2_Production'].FC_cbb_year1.current(0)
            controller.tabs['H2_Production'].FC_cbb_year2["values"]= controller.user_t_s
            controller.tabs['H2_Production'].FC_cbb_year2.current(0)
        except KeyError:
            pass
        
        if controller.user_locations != [] and controller.user_t.size != 0 and 0 not in controller.steps_done:
            controller.steps_done.append(0)
        if (controller.user_locations == [] or controller.user_t.size == 0) and 0 in controller.steps_done:
            controller.steps_done.remove(0)
        controller.update_steps_done()

"""
H2_Production frame as Class
"""

class H2_Production(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
        
        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self, width, parent.winfo_width(), 2000, parent.winfo_height()-10)
        self.update()
        #main frame
        self.frame_main = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=1220,height=340)
        self.FM_lable_location = ttk.Label(self.frame_main ,text='Location',style='SgEC2.TLabel')    
        self.FM_lable_location.place(x=10,y=5,anchor="nw")    
        self.FM_cbb_location = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_location.place(x=10,y=35,anchor="nw",width=120)          
        self.FM_cbb_location["values"]= controller.user_locations       
       
        self.FM_lable_technology = ttk.Label(self.frame_main ,text='Technology',style='SgEC2.TLabel')    
        self.FM_lable_technology .place(x=140,y=5,anchor="nw")    
        self.FM_cbb_technology = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_technology.place(x=140,y=35,anchor="nw",width=120)          
        self.FM_cbb_technology["values"]= controller.default_p     
        self.FM_cbb_technology.bind("<<ComboboxSelected>>",lambda event:self.refresh_cbb_energy(item=self.FM_cbb_technology.get(),controller=controller))
        # Cannot have two function for same operation

        self.FM_lable_energy = ttk.Label(self.frame_main ,text='Energy',style='SgEC2.TLabel')    
        self.FM_lable_energy.place(x=270,y=5,anchor="nw")    
        self.FM_cbb_energy  = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_energy.place(x=270,y=35,anchor="nw",width=80)          
           
        self.FM_lable_form = ttk.Label(self.frame_main ,text='H2 form',style='SgEC2.TLabel')    
        self.FM_lable_form.place(x=360,y=5,anchor="nw")    
        self.FM_cbb_form  = ttk.Combobox(self.frame_main ,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_form.place(x=360,y=35,anchor="nw",width=80)          
        self.FM_cbb_form["values"]= ['CH20P'] 
        
        self.FM_button_add = ttk.Button(self.frame_main ,text='Add',style='SgEC3.TButton',command=lambda:self.user_production_add(self.FM_cbb_location.get(),self.FM_cbb_technology.get(),self.FM_cbb_energy.get(),self.FM_cbb_form.get(),controller=controller))   
        self.FM_button_add.place(x=470,y=35,anchor="nw",width=80)     
        self.FM_button_delete = ttk.Button(self.frame_main ,text='Delete',style='SgEC3.TButton',command=lambda:self.user_production_delete(controller=controller))   
        self.FM_button_delete.place(x=570,y=35,anchor="nw",width=80)     
        self.FM_button_clear = ttk.Button(self.frame_main ,text='Delete All',style='SgEC3.TButton',command=lambda:self.user_production_clear(controller=controller))   
        self.FM_button_clear.place(x=670,y=35,anchor="nw",width=100)     

        self.FM_frame_gpei = misc.FrameTreeButton(self.frame_main,width=400,height=310,text='Selected Production') 
        self.FM_frame_gpei.place(x=800,y=0,anchor="nw") 
        self.FMGPEI_tree = self.FM_frame_gpei.tree
        self.FMGPEI_tree.bind('<<TreeviewSelect>>',lambda event:self.FMGPEI_tree_selected(controller))    

        # self.display_option = tk.IntVar()
        # self.display_option.set(3)
        # self.FM_rb_1 = ttk.Radiobutton(self.frame_main, text='Single', variable=self.display_option,value=1,style='SgEC.TCheckbutton')
        # self.FM_rb_1.place(x=800,y=270,anchor="nw") 
        # self.FM_rb_2 = ttk.Radiobutton(self.frame_main, text='Multiple', variable=self.display_option,value=2,style='SgEC.TCheckbutton')
        # self.FM_rb_2.place(x=920,y=270,anchor="nw") 
        # self.FM_rb_3 = ttk.Radiobutton(self.frame_main, text='Display All', variable=self.display_option,value=3,style='SgEC.TCheckbutton')
        # self.FM_rb_3.place(x=1050,y=270,anchor="nw") 
        # self.FM_rb_3.bind('<Button-1>', lambda event:self.refresh_tables(controller,selected=None))   

        self.FM_frame_ted = ttk.LabelFrame(self.frame_main, text='Data for current selection',style='SgEC.TLabelframe')
        self.FM_frame_ted.place(x=10,y=70,anchor="nw",width=780, height =230)
        self.FM_FTEDP_scrollable_frame = misc.ScrollableFrame(self.FM_frame_ted,780, 780, 600, 200)
        self.FM_FTEDP_frame = ttk.Frame(self.FM_FTEDP_scrollable_frame,style='SgEC.TFrame')
        self.FM_FTEDP_frame.place(x=0,y=0,anchor="nw",width=780, height =600) 

        self.labels = {}
        self.entry = {}
        self.entry_var = {}
        self.terms= {'ref':'Reference capacity, TPD',
        'capex':'Captial cost for reference capacity, Million $',
        'sf':'Scalling factor of capital cost',
        'fxopex':'Fixed operating cost factor (of capital cost)',
        'elhv':'Efficiency LHV, %',
        'power':'Power consumption, kWh/kg H2',
        'eco2':'Emitted CO2, kg CO2/kg H2',
        'cco2':'Capttured CO2, kg CO2/kg H2',
        'lt':'Plant lifetime, year',
        'minc':'Minimum capacity, TPD',
        'maxc':'Maximum capacity, TPD',
        'mincf':'Minimum operating capacity factor',
        'maxcf':'Minimum operating capacity factor',
        'pl':'Piecewise linearization sections',
        'year':'Reference year',
        '%/year-l-c':'Capital cost reduction factor (linear)', 
        '%/year-n-c':'Capital cost reduction factor (non-linear)',
        '%/year-l-p':'Efficiency improvement factor (linear)', 
        '%/year-n-p':'Efficiency improvement factor (non-linear)',   
        }
        self.FM_FTEDP_scrollable_frame.configure(height =5+30*len(self.terms))
        self.FM_FTEDP_frame.configure(height =5+30*len(self.terms))
        i = 0
        for term in self.terms:
            name = self.terms[term] + ' (' +  term  +')'
            label = ttk.Label(self.FM_FTEDP_frame,text=name,style='SgEC2.TLabel')  
            label.place(x=10,y=5 + i*30,anchor="nw")    

            var = tk.StringVar()
            entry = ttk.Entry(self.FM_FTEDP_frame,textvariable=var,font=self.c_style.f3, width=10)      
            entry.place(x=650,y=5 + i*30,anchor="nw") 
            i = i + 1
            entry.bind('<Return>', lambda event,term=term:self.revise_h2p_tedp_current(controller,term))    
            self.labels[term] = label
            self.entry[term] = entry 
            self.entry_var[term] = var
        
        #frame TEDP
        self.frame_TEDP = misc.FrameTreeButton(self.scrollable_frame, text='Techno-economic data of H2 production',width=1220,height =300,fun_2_n='Import',fun_2=lambda:self.import_file_h2p(controller))
        self.frame_TEDP.place(x=20,y=360,anchor="nw") 
        self.FTEDP_tree=self.frame_TEDP.tree   
        self.FTEDP_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FTEDP_tree,[100,100,60,60],100,self.revise_h2p_tedp,controller,index=4))                        

        #frame CRFP cost reducation factor of prodcution
        self.frame_CRFP = misc.FrameTreeButton(self.scrollable_frame,width=600,height =150, text='Capital cost reduction factor of H2 production technologies',fun_2_n='Import',fun_2=lambda:self.import_file_h2pcr(controller))
        self.frame_CRFP.place(x=20,y=680,anchor="nw") 
        self.FCRFP_tree=self.frame_CRFP.tree    
        self.FCRFP_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.frame_CRFP.tree,[100,100,60,60],100,self.revise_h2p_crfp,controller,index=4))                        

        #frame EFP efficiency factor of production
        self.frame_EFP = misc.FrameTreeButton(self.scrollable_frame,width=600,height=150,text='Efficiency factor of H2 production technologies',fun_2_n='Import',fun_2=lambda:self.import_file_h2pei(controller))
        self.frame_EFP.place(x=640,y=680,anchor="nw") 
        self.FEFP_tree=self.frame_EFP.tree      
        self.FEFP_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FEFP_tree,[100,100,60,60],100,self.revise_h2p_efp,controller,index=4))                        

        #frame Cost
        self.frame_cost = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='H2 Cost')
        self.frame_cost.place(x=20,y=850,anchor="nw") 
        self.FC_tree=self.frame_cost.tree                  

        self.FC_cbb_year1 = ttk.Combobox(self.frame_cost,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FC_cbb_year1.place(x=200,y=5,anchor="se",width=80)          
        self.FC_cbb_year1["values"]= controller.user_t_s  
        self.FC_cbb_year1.current(0)
        self.FC_cbb_year2 = ttk.Combobox(self.frame_cost,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FC_cbb_year2.place(x=300,y=5,anchor="se",width=80)          
        self.FC_cbb_year2["values"]= controller.user_t_s  
        self.FC_cbb_year2.current(0)
        self.FC_label_capacity = ttk.Label(self.frame_cost,text='Capacity',style='SgEC2.TLabel')    
        self.FC_label_capacity.place(x=450,y=5,anchor="se")                     
        self.capacity= tk.IntVar()
        self.capacity.set(1000)
        self.FC_entry_capacity = ttk.Entry(self.frame_cost,textvariable=self.capacity,font=self.c_style.f3)    
        self.FC_entry_capacity.place(x=500,y=5,anchor="se",width=50)  
        self.FC_button = ttk.Button(self.frame_cost,text='Calculate',style='SgEC3.TButton',command=lambda:self.h2_production_cost_cal(controller,recal_all=True))    
        self.FC_button.place(x=595,y=5,anchor="se",width=80) 

        # Canvas for display
        self.canvas_h2cost = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_h2cost.place(x=20,y=1170,anchor="nw",width=1220, height =800)

        self.loading_from_project(controller)

    def loading_from_project(self,controller):
        tree.treeview_show(self.FMGPEI_tree,misc.tuple_list_to_df(controller.user_production,['location','production','energy','form']),[100,100,100,100],100)                          
        self.update_production_location(controller)        
        self.refresh_tables(controller)
        #calculate
        self.h2_production_cost_cal(controller)
        #update page
        self.update_production_location_pages(controller)

    def refresh_cbb_energy(self,item,controller):
        temp = list(set(controller.ptoe.loc[item].tolist()))
        if np.nan in temp:
            temp.remove(np.nan) # remove NaN
        self.FM_cbb_energy['values']= temp    
        self.FM_cbb_energy.current(0)   
        
    def FMGPEI_tree_selected(self,controller):
        selected = tree.treeview_current_selection(self.FMGPEI_tree,value=True,index=4)
        if len(selected)==1:
            (g,p,e,i)=selected[0]
            self.refresh_ted_current(location=g,technology=p,energy=e,form=i,controller=controller)
        
    def refresh_ted_current(self,location,technology,energy,form,controller):
        if location == '' or technology == '' or energy =='' or form =='':
            for term in self.terms:
                self.entry_var[term].set('')             
            return         
        self.current_gpei = (location, technology, energy, form)
        if self.current_gpei in controller.user_production:
            self.current_ted = controller.user_h2p_tedp.loc[self.current_gpei]
        else:
            (g,p,e,i)=self.current_gpei
            lf = controller.user_pr.loc[(g,'LF'),controller.user_pr.columns[0]]  # country c must be in the user data bank after user select countries
            lfnp = misc.get_lf_ndarray(controller.default_h2p_tedp.columns.tolist(),lf)
            try:
                teda = controller.default_h2p_tedp.loc[(p,e,i)]
                self.current_ted = pd.Series(teda*lfnp,name=self.current_gpei)  
            except KeyError:
                text =  self.current_gpei + ' is not in "H2 Production" data bank. Please provide"'
                messagebox.showinfo('Warning',text)                        

        for term in self.terms:
            self.entry_var[term].set(str(self.current_ted[term])) 

    def user_production_add(self,location,technology,energy,form,controller):
        if location == '' or technology == '' or energy =='' or form =='':
            messagebox.showinfo('Warning','Not completed!')
            return 
        self.current_gpei = (location, technology, energy, form)
        if self.current_gpei in controller.user_production:
            messagebox.showinfo('Warning','Exists! Please select another one')
            return
        # self.FM_cbb_location.delete(0, "end") ## readonly cannot be deleted
        controller.user_production.append(self.current_gpei)          
        tree.treeview_show(self.FMGPEI_tree,misc.tuple_list_to_df(controller.user_production,['location','production','energy','form']),[100,100,100,100],100)
        #update
        self.search_default_h2p_tedp(controller)                            
        self.update_production_location(controller)
        self.proj_crfp_efp(controller)
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        #calculate
        self.h2_production_cost_cal(controller)
        #update page
        self.update_production_location_pages(controller)
        #update current ted display
        self.refresh_ted_current(location,technology,energy,form,controller=controller)

    def user_production_delete(self,controller):
        selected = tree.treeview_current_selection(self.FMGPEI_tree,value=True,index=4)
        selected.reverse()
        for i in selected:
            controller.user_production.remove(i)
        tree.treeview_show(self.FMGPEI_tree,misc.tuple_list_to_df(controller.user_production,['location','production','energy','form']),[100,100,100,100],100)
        #update
        self.search_default_h2p_tedp(controller)                            
        self.update_production_location(controller)
        self.proj_crfp_efp(controller)
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        #calculate
        self.h2_production_cost_cal(controller)
        #update page
        self.update_production_location_pages(controller)
        #update current ted display
        self.refresh_ted_current('','','','',controller=controller)
    
    def user_production_clear(self,controller):
        controller.user_production = []
        tree.treeview_show(self.FMGPEI_tree,misc.tuple_list_to_df(controller.user_production,['location','production','energy','form']),[100,100,100,100],100)
        #update
        self.search_default_h2p_tedp(controller)                            
        self.update_production_location(controller)
        self.proj_crfp_efp(controller)
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        #calculate
        self.h2_production_cost_cal(controller)
        #update page
        self.update_production_location_pages(controller)
        #update current ted display
        self.refresh_ted_current('','','','',controller=controller)
    
        try: 
            self.figure_h2cost.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  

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

        tpd,year_1,year_2 = int(self.capacity.get()),self.FC_cbb_year1.get(),self.FC_cbb_year2.get()
        # col_c, col_f, col_v, col_ct, col_cd, col_h2 = [],[],[],[],[],[]
        for gpei in new_index:
            (break_c,break_f,break_v,break_ct,break_cd,h2_cost), _ = self.h2_production_cost(controller,gpei,tpd,year_1)
            pd_series = pd.Series({'CAPEX':break_c,'FXOPEX':break_f,'VAOPEX':break_v,'CARBONT':break_ct,'CARBOND':break_cd,'H2COST':h2_cost},name = gpei)
            controller.user_production_cost = controller.user_production_cost.append(pd_series,ignore_index=False)
        # (col_c,col_f,col_v,col_ct,col_cd,col_h2), _ = self.h2_production_cost(controller,controller.user_production,tpd,year_1)

        controller.user_production_cost = controller.user_production_cost.round(2)
        tree.treeview_show(self.FC_tree,controller.user_production_cost,[100,100,60,60],100)
        controller.user_production_cost.to_csv(controller.user_dir_production/'user_h2pcost.csv')

        for gpei in new_index:
            (break_c,break_f,break_v,break_ct,break_cd,h2_cost), _ = self.h2_production_cost(controller,gpei,tpd,year_2)
            pd_series = pd.Series({'CAPEX':break_c,'FXOPEX':break_f,'VAOPEX':break_v,'CARBONT':break_ct,'CARBOND':break_cd,'H2COST':h2_cost},name = gpei)
            controller.user_production_cost_2 = controller.user_production_cost_2.append(pd_series,ignore_index=False)
        
        controller.user_production_cost_2 = controller.user_production_cost_2.round(2)
        controller.user_production_cost_2.to_csv(controller.user_dir_production /'user_h2pcost2.csv')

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
            self.figure_h2cost=FigureCanvasTkAgg(self.fig_h2cost,self.canvas_h2cost)
            self.figure_h2cost.draw()
            self.figure_h2cost.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
            self.figure_h2cost.get_tk_widget().bind('<Button-1>', lambda event:misc.save_fig(event,self.fig_h2cost,controller.user_dir,'breakdown'))
            self.figure_h2cost.get_tk_widget().configure(scrollregion=(0,0,0,800))

    def h2_production_cost(self,controller,gpei,tpd,year):      
        (g,p,e,i) =gpei
        coef = controller.user_h2p_tedp.loc[gpei,['ref','capex','fxopex','elhv','power','eco2','cco2','minc','maxc','lt','sf','mincf','maxcf']]
        energyp = controller.user_pr.loc[(g,e),year]
        electricity = controller.user_pr.loc[(g,'GridP'),year]
        ct = controller.user_pr.loc[(g,'CT'),year]
        co2ds = controller.user_pr.loc[(g,'CO2DS'),year]
        cr = controller.user_h2p_crfp.loc[(g,p,e,i),year]
        ef = controller.user_h2p_efp.loc[(g,p,e,i),year]
        rate = controller.user_pr.loc[(g,'Rate'),year]       
        energyghg = controller.user_pr.loc[(g, e +'-GHG'),year]
        return production.production_cost(energyp,electricity,ct,co2ds,cr,ef,rate,tpd,energyghg,coef)

    def revise_h2p_tedp_current(self,controller,term):
        controller.user_h2p_tedp.loc[self.current_gpei,term] = float(self.entry_var[term].get())
        controller.user_h2p_tedp.to_csv(controller.user_dir_production/'user_h2p_tedp.csv')
        self.refresh_tables(controller)
        self.check_crfp_efp(controller,self.current_gpei,term)
        
    def revise_h2p_tedp(self,controller,row_val,col_val,new_value):
        controller.user_h2p_tedp.loc[row_val,col_val] = float(new_value)
        controller.user_h2p_tedp.to_csv(controller.user_dir_production/'user_h2p_tedp.csv')
        self.check_crfp_efp(controller,row_val,col_val)

    def revise_h2p_crfp(self,controller,row_val,col_val,new_value):
        controller.user_h2p_crfp.loc[row_val,col_val] = float(new_value)
        controller.user_h2p_crfp.to_csv(controller.user_dir_production/'user_h2p_crfp.csv')
    
    def revise_h2p_efp(self,controller,row_val,col_val,new_value):
        controller.user_h2p_efp.loc[row_val,col_val] = float(new_value)
        controller.user_h2p_efp.to_csv(controller.user_dir_production/'user_h2p_efp.csv')

    def search_default_h2p_tedp(self,controller):
        if controller.user_h2p_tedp.empty != True:
            diff = list(set(controller.user_h2p_tedp.index.tolist()).difference(set(controller.user_production)))
            controller.user_h2p_tedp = controller.user_h2p_tedp.drop(diff,axis=0)    

        new_index = list(set(controller.user_production).difference(set(controller.user_h2p_tedp.index.tolist())))
        for item in new_index:
            (g,p,e,i)= item
            lf = controller.user_pr.loc[(g,'LF'),controller.user_pr.columns[0]] # country c must be in the user data bank after user select countries
            lfnp = misc.get_lf_ndarray(controller.default_h2p_tedp.columns.tolist(),lf)
            try:
                teda = controller.default_h2p_tedp.loc[(p,e,i)].values
                controller.user_h2p_tedp = controller.user_h2p_tedp.append(pd.Series(teda*lfnp,name=item,index=controller.default_h2p_tedp.columns),ignore_index=False)   
            except KeyError:
                controller.user_h2p_tedp = controller.user_h2p_tedp.append(pd.Series(name=item),ignore_index=False)   
                text =  item + ' is not in "H2 Production" data bank. Please provide"'
                messagebox.showinfo('Warning',text)    

        controller.user_h2p_tedp = misc.round_df(controller.user_h2p_tedp,3)

    def check_crfp_efp(self,controller,item,col_val):
        if col_val == 'year':
            self.re_proj_crfp(controller,[item])
            self.re_proj_efp(controller,[item])
        if col_val == '%/year-l-c' or col_val == '%/year-n-c':
            self.re_proj_crfp(controller,[item])
        if col_val == '%/year-l-p' or col_val == '%/year-n-p':
            self.re_proj_efp(controller,[item])

    def re_proj_crfp(self,controller,item):
        controller.user_h2p_crfp = controller.user_h2p_crfp.drop(item,axis=0) 
        new_projection_crfp = projection.projection2(controller.user_h2p_tedp.loc[item,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
        controller.user_h2p_crfp = controller.user_h2p_crfp.append(new_projection_crfp,ignore_index=False) 
        controller.user_h2p_crfp = controller.user_h2p_crfp.sort_index(axis=1)
        controller.user_h2p_crfp = misc.round_df(controller.user_h2p_crfp,2)
        controller.user_h2p_crfp.to_csv(controller.user_dir_production/'user_h2p_crfp.csv') 
        self.refresh_tables(controller)

    def re_proj_efp(self,controller,item):
        controller.user_h2p_efp = controller.user_h2p_efp.drop(item,axis=0) 
        new_projection_efp = projection.projection2(controller.user_h2p_tedp.loc[item,['year','%/year-l-p','%/year-n-p']],controller.user_t_s)
        controller.user_h2p_efp = controller.user_h2p_efp.append(new_projection_efp,ignore_index=False) 
        controller.user_h2p_efp = controller.user_h2p_efp.sort_index(axis=1)
        controller.user_h2p_efp = misc.round_df(controller.user_h2p_efp,2)
        controller.user_h2p_efp.to_csv(controller.user_dir_production/'user_h2p_efp.csv') 
        self.refresh_tables(controller)

    def proj_crfp_efp(self,controller):

        if controller.user_h2p_crfp.empty != True:
            diff = list(set(controller.user_h2p_crfp.index.tolist()).difference(set(controller.user_production)))
            controller.user_h2p_crfp = controller.user_h2p_crfp.drop(diff,axis=0) 
            controller.user_h2p_efp = controller.user_h2p_efp.drop(diff,axis=0)  

        new_index = list(set(controller.user_production).difference(set(controller.user_h2p_crfp.index.tolist())))
        if new_index !=[]:
            new_projection_crfp = projection.projection2(controller.user_h2p_tedp.loc[new_index,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
            new_projection_efp = projection.projection2(controller.user_h2p_tedp.loc[new_index,['year','%/year-l-p','%/year-n-p']],controller.user_t_s)
            controller.user_h2p_crfp = controller.user_h2p_crfp.append(new_projection_crfp,ignore_index=False) 
            controller.user_h2p_crfp = controller.user_h2p_crfp.sort_index(axis=1)
            controller.user_h2p_crfp = misc.round_df(controller.user_h2p_crfp,2)

            controller.user_h2p_efp = controller.user_h2p_efp.append(new_projection_efp,ignore_index=False)  
            controller.user_h2p_efp = controller.user_h2p_efp.sort_index(axis=1)
            controller.user_h2p_efp = misc.round_df(controller.user_h2p_efp,2)
        
    def import_file_h2p(self,controller): 
        b,df = misc.import_file(controller.user_dir_production,'user_h2p_tedp.csv',index=4)
        controller.user_h2p_tedp = df if b == True else controller.user_h2p_tedp
        tree.treeview_show(self.FTEDP_tree,controller.user_h2p_tedp,[100,100,60,60],100)

    def import_file_h2pcr(self,controller): 
        b,df = misc.import_file(controller.user_dir_production,'user_h2p_crfp.csv',index=4)
        controller.user_h2p_crfp = df if b == True else controller.user_h2p_crfp        
        tree.treeview_show(self.FCRFP_tree,controller.user_h2p_crfp,[100,100,60,60],100)

    def import_file_h2pei(self,controller): 
        b,df = misc.import_file(controller.user_dir_production,'user_h2p_efp.csv',index=4)
        controller.user_h2p_efp = df if b == True else controller.user_h2p_efp
        tree.treeview_show(self.FEFP_tree,controller.user_h2p_efp,[100,100,60,60],100)
             
    def update_production_location(self,controller):
        controller.user_production_locations = []
        for (_,val) in enumerate(controller.user_production):
            (g,_,_,_) = val
            controller.user_production_locations.append(g)
        controller.user_production_locations = list(set(controller.user_production_locations))   

    def refresh_tables(self,controller,selected=None):
        tree.treeview_show(self.FCRFP_tree,controller.user_h2p_crfp,[100,100,60,60],100,selected)
        tree.treeview_show(self.FEFP_tree,controller.user_h2p_efp,[100,100,60,60],100,selected)
        tree.treeview_show(self.FTEDP_tree,controller.user_h2p_tedp,[100,100,60,60],100,selected)
        tree.treeview_show(self.FC_tree,controller.user_production_cost,[100,100,60,60],100)

    def save_to_csv(self,controller):
        controller.user_h2p_efp.to_csv(controller.user_dir_production/'user_h2p_efp.csv')
        controller.user_h2p_crfp.to_csv(controller.user_dir_production/'user_h2p_crfp.csv')
        controller.user_h2p_tedp.to_csv(controller.user_dir_production/'user_h2p_tedp.csv')

    def update_production_location_pages(self,controller): #update information to other pages
        try:
            controller.tabs['H2_Transport'].FM_cbb_pg['values']= controller.user_production_locations 
        except KeyError:
            pass
        if controller.user_production != [] and 1 not in controller.steps_done:
            controller.steps_done.append(1)
        if controller.user_production == [] and 1 in controller.steps_done:
            controller.steps_done.remove(1)
        controller.update_steps_done()

"""
H2_Demand frame as Class
"""

class H2_Demand(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self, width, parent.winfo_width(), 2000, parent.winfo_height()-10)

        self.selected_his_energy = {}
        self.canvas_sector = {}
        self.figure = {}
        self.fig = {}     
        self.proj_energy = {}
        self.h2_proj = {}
        self.coef = {}

        #Frame Main
        self.frame_main = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=1220, height =500)

        self.FM_lable = ttk.Label(self.frame_main,text='Country',style='SgEC2.TLabel')    
        self.FM_lable.place(x=10,y=0,anchor="nw")
        self.FM_cbb = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb.place(x=80,y=0,anchor="nw",width=120)         
        self.FM_cbb.bind("<<ComboboxSelected>>",lambda event:self.update_plot(event,controller))
        self.FM_cbb["values"]= controller.user_countries   
        self.selected_country = self.FM_cbb.get()

        self.FM_button_plot = ttk.Button(self.frame_main,text='Plot',style='SgEC3.TButton',command = lambda :self.plot_project(controller))   
        self.FM_button_plot.place(x=220,y=0,anchor="nw", width = 80) 
        self.FM_button_add = ttk.Button(self.frame_main,text='Add',style='SgEC3.TButton',command = lambda :self.user_demand_add(controller))   
        self.FM_button_add.place(x=320,y=0,anchor="nw", width = 80) 
        self.FM_button_delete = ttk.Button(self.frame_main,text='Delete',style='SgEC3.TButton',command = lambda :self.user_demand_delete(controller))   
        self.FM_button_delete.place(x=420,y=0,anchor="nw", width = 80) 
        self.FM_button_clear = ttk.Button(self.frame_main,text='Delete All',style='SgEC3.TButton',command = lambda :self.user_demand_clear(controller) )   
        self.FM_button_clear.place(x=520,y=0,anchor="nw",width=100)    

        self.FM_frame_gd = misc.FrameTreeButton(self.frame_main,width=200,height=450,text='Selected Demand') 
        self.FM_frame_gd.place(x=1000,y=0,anchor="nw") 
        self.FM_tree_gd = self.FM_frame_gd.tree

        self.FM_frame_current = ttk.LabelFrame(self.frame_main, text='Projection Setting for Current Country-Sector',style='SgEC.TLabelframe')
        self.FM_frame_current.place(x=20,y=40,anchor="nw",width=960, height =160)
        
        self.labels = {}
        self.entry = {}
        self.entry_var = {}
        self.terms= {'method':'Projection method',
        'year':'Reference Year',
        'base':'Reference demand',
        'rate':'Increasing rate',
        'dt':'Time to reach 50% target',
        'tm':'Time from 10% to 90% target',
        'K':'Target penetration',
        'ratio':'H2 to end use'
        }

        i = 0
        for term in self.terms:
            name = self.terms[term] + ' (' +  term  +')'
            label = ttk.Label(self.FM_frame_current,text=name,style='SgEC2.TLabel')  
            label.place(x=10+i%2*480,y=5 + i//2*30,anchor="nw")    

            var = tk.StringVar()
            entry = ttk.Entry(self.FM_frame_current,textvariable=var,font=self.c_style.f3, width=10)      
            entry.place(x=10+350+i%2*480,y=5 + i//2*30,anchor="nw") 
            i = i + 1
            entry.bind('<Return>', lambda event,term=term:self.revise_setting_current(controller,term))    
            self.labels[term] = label
            self.entry[term] = entry 
            self.entry_var[term] = var
        
        self.FM_frame_settting = ttk.LabelFrame(self.frame_main, text='Projection Settings by Sectors',style='SgEC.TLabelframe')
        self.FM_frame_settting.place(x=20,y=210,anchor="nw",width=530, height =240)
        
        self.FMFS_checkbutton = {}      
        self.FMFS_checkbutton_v = {}           
        for index,val in enumerate(controller.default_d):
            variab = tk.IntVar()
            label = ttk.Checkbutton(self.FM_frame_settting, text='', variable=variab,command = lambda :self.update_setting(controller,val) ,style='SgEC.TCheckbutton')  
            label.place(x=10, y=22+index*25,anchor="nw")              
            self.FMFS_checkbutton[val] =label
            self.FMFS_checkbutton_v[val] =variab
        self.FMFS_tree = misc.Custom_Tree(self.FM_frame_settting,style='SgEC.Treeview') 
        self.FMFS_tree.place(x=30,y=0,anchor="nw",width=500,height = 210)     
        self.FMFS_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FMFS_tree,[100,100],60,self.revise_setting,controller,index=2))  
        self.FMFS_tree.bind('<<TreeviewSelect>>',lambda event:self.FMFS_tree_selected(controller))    

        self.FM_frame_percentage = misc.FrameTreeButton(self.frame_main,width=420,height=240,text='Percentage') 
        self.FM_frame_percentage.place(x=560,y=210,anchor="nw") 
        self.FMFP_tree = self.FM_frame_percentage.tree
        self.FMFP_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FMFP_tree,100,100,self.revise_percentage,controller,index=2))  
        
        self.frame_demand = ttk.LabelFrame(self.scrollable_frame, text='H2 Demand Projections for Country-Sectors',style='SgEC.TLabelframe')
        self.frame_demand.place(x=20,y=510,anchor="nw",width=600, height =450)
        self.FD_scrollable_frame = misc.ScrollableFrame(self.frame_demand,600, 600, 3000, 420)      
        self.FD_frame = ttk.Frame(self.FD_scrollable_frame,style='SgEC.TFrame')
        self.FD_frame.place(x=0,y=0,anchor="nw",width=600, height =4000) 

        self.canvas_h2 = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_h2.place(x=0,y=0,anchor="nw",width=600, height =400)

        self.canvas_sector['Power'] = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_sector['Power'].place(x=0,y=420,anchor="nw",width=600, height =400)        
        self.canvas_sector['Industry'] = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_sector['Industry'].place(x=0,y=840,anchor="nw",width=600, height =400)         
        self.canvas_sector['Transport'] = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_sector['Transport'].place(x=0,y=1260,anchor="nw",width=600, height =400)         
        self.canvas_sector['Domestic'] = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_sector['Domestic'].place(x=0,y=1680,anchor="nw",width=600, height =400)
        self.canvas_sector['Marine'] = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_sector['Marine'].place(x=0,y=2100,anchor="nw",width=600, height =400)        
        self.canvas_sector['Others'] = tk.Canvas(self.FD_frame,bg='white')
        self.canvas_sector['Others'].place(x=0,y=2520,anchor="nw",width=600, height =400)

        self.frame_demand_selected = ttk.LabelFrame(self.scrollable_frame, text='Selected Demand',style='SgEC.TLabelframe')
        self.frame_demand_selected.place(x=640,y=510,anchor="nw",width=600, height =450)
        self.FDS_scrollable_frame = misc.ScrollableFrame(self.frame_demand_selected,600, 600, 420, 420)
        self.FDS_frame = ttk.Frame(self.FDS_scrollable_frame,style='SgEC.TFrame')
        self.FDS_frame.place(x=0,y=0,anchor="nw",width=600, height =1000) 

        self.canvas_h2_selected = tk.Canvas(self.FDS_scrollable_frame,bg='white')
        self.canvas_h2_selected.place(x=0,y=0,anchor="nw",width=600, height =400)
        self.canvas_h2_selected_c = tk.Canvas(self.FDS_scrollable_frame,bg='white')
        self.canvas_h2_selected_c.place(x=0,y=420,anchor="nw",width=600, height =400)

        #frame demand
        self.frame_g_demand = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =400, text='H2 demand, by location',fun_2_n='Import',fun_2=lambda:self.import_file_h2de(controller))
        self.frame_g_demand.place(x=20,y=1000,anchor="nw") 
        self.FGD_tree=self.frame_g_demand.tree   

        #frame demand
        self.frame_c_demand = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =400, text='H2 demand, by country and sector')
        self.frame_c_demand.place(x=20,y=1400,anchor="nw") 
        self.FCD_tree=self.frame_c_demand.tree          

        self.loading_from_project(controller)
    
    def loading_from_project(self,controller):
        self.refresh_tables(controller)
        #update
        self.plot_h2_selected(controller)
        self.update_demand_locations(controller)        
        #update page
        self.update_demand_locations_pages(controller)

    def user_demand_add(self,controller):
        self.selected_country = self.FM_cbb.get()
        items = []
        for _,val in enumerate(controller.default_d):
            if self.FMFS_checkbutton_v[val].get():
                items.append((self.selected_country, val))
        if self.selected_country == '':
            messagebox.showinfo('Warning','At least select one country!')
            return
        if items == []:
            messagebox.showinfo('Warning','At least select one sector!')
            return
        if np.all(self.current_per.values == 0):
            messagebox.showinfo('Warning','At least assign percentage value for one location!')
            return

        for location in self.current_per.columns.tolist():
            col = ['location']
            col.extend(controller.user_t_s)
            new =pd.DataFrame(columns=col)
            new.set_index('location',inplace=True)   
            new = new.append(pd.Series(name=location))
            new.loc[location]=0
            if location in controller.user_demand:
                controller.user_h2de = controller.user_h2de.drop(location,axis=0)
                controller.user_demand.remove(location)
           
            k = 0 
            for item in items:
                if self.current_per.loc[item,location] !=0:
                    k = 1 #If demand is 
                    new.loc[location] = new.loc[location].values + controller.user_h2de_c_all.loc[item].values * self.current_per.loc[item,location]
            # if k == 1:
            if not np.all(new.values==0):
                controller.user_h2de = controller.user_h2de.append(new,ignore_index=False)
                controller.user_demand.append(location)
      
        controller.user_h2de = misc.round_df(controller.user_h2de,2)
        #update
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        #update
        self.plot_h2_selected(controller)
        self.update_demand_locations(controller)
        # update page
        self.update_demand_locations_pages(controller)
         
    def user_demand_delete(self,controller):    
        selected = tree.treeview_current_selection(self.FM_tree_gd,value=True)
        selected.reverse()
        for i in selected:
            controller.user_h2de = controller.user_h2de.drop(i,axis=0)
            controller.user_demand.remove(i)
        #update
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        #update
        self.plot_h2_selected(controller)     
        self.update_demand_locations(controller)
        # update page
        self.update_demand_locations_pages(controller)

    def user_demand_clear(self,controller):         
        controller.user_h2de = controller.user_h2de.drop(controller.user_h2de.index,axis=0)
        controller.user_demand = []
        #update
        self.refresh_tables(controller)
        self.save_to_csv(controller)        
        #update
        self.plot_h2_selected(controller)      
        self.update_demand_locations(controller)
        # update page
        self.update_demand_locations_pages(controller)

        try: 
            self.figure_h2_selected.get_tk_widget().pack_forget()
        except AttributeError: 
            pass         

    def FMFS_tree_selected(self,controller):
        selected = tree.treeview_current_selection(self.FMFS_tree,value=True,index=2)
        if len(selected)==1:
            (c,d)=selected[0]
            self.refresh_setting_current(country=c,sector=d,controller=controller)
        
    def refresh_setting_current(self,country,sector,controller):
        if country == '' or sector == '':
            for term in self.terms:
                self.entry_var[term].set('')             
            return         
        self.current_cd = (country, sector)
        self.current_setting = self.selected_proj_set.loc[self.current_cd]

        for term in self.terms:
            self.entry_var[term].set(str(self.current_setting[term])) 

    def revise_setting_current(self,controller,term):
        self.selected_proj_set.loc[self.current_cd,term] = float(self.entry_var[term].get())
        controller.user_proj_set.loc[self.current_cd,term] = float(self.entry_var[term].get())
        controller.user_proj_set.to_csv(controller.user_dir_demand/'user_proj_set.csv')
        tree.treeview_show(self.FMFS_tree,self.selected_proj_set.iloc[:,1:],[100,100],60,sort_col=False)

    def set_setting(self,controller):  
        self.selected_country = self.FM_cbb.get()              
        items = [(self.selected_country, i) for i in controller.default_d]
        try:
            self.selected_proj_set = controller.user_proj_set.loc[items]
            
        except KeyError:
            self.selected_proj_set = pd.DataFrame(controller.default_proj_set.values,index=pd.MultiIndex.from_product([[self.selected_country],controller.default_proj_set.index], 
                names=['country', 'sector']),columns = controller.default_proj_set.columns)
            controller.user_proj_set = controller.user_proj_set.append(self.selected_proj_set.loc[items],ignore_index=False)
            controller.user_proj_set.to_csv(controller.user_dir_demand/'user_proj_set.csv')
                   
        for _,val in enumerate(controller.default_d):
            item = (self.selected_country, val)
            self.FMFS_checkbutton_v[val].set(int(self.selected_proj_set.loc[item,'select']))

        tree.treeview_show(self.FMFS_tree,self.selected_proj_set.iloc[:,1:],[100,100],60,sort_col=False)

    def set_percentage(self,controller):
        col = ['country','sector']
        col.extend(controller.user_clocation[self.selected_country])
        self.current_per =pd.DataFrame(columns=col)
        self.current_per.set_index(['country','sector'],inplace=True)      

        for _,val in enumerate(controller.default_d):
            item = (self.selected_country, val)

            number = len(controller.user_clocation[self.selected_country])
            if self.selected_proj_set.loc[item,'select'] != 0:
                # new = pd.Series({i:1/number for i in controller.user_clocation[self.selected_country]},name=item)  
                new = pd.Series({i:0 for i in controller.user_clocation[self.selected_country]},name=item)  
            else:
                new = pd.Series({i:0 for i in controller.user_clocation[self.selected_country]},name=item)  
            self.current_per = self.current_per.append(new,ignore_index=False)

        self.current_per = self.current_per.round(2)
        tree.treeview_show(self.FMFP_tree,self.current_per,100,100,sort_col=False)

    def update_setting(self,controller,val):
        self.selected_country = self.FM_cbb.get()
        item = (self.selected_country, val)
        self.selected_proj_set.loc[item,'select'] = self.FMFS_checkbutton_v[val].get()
        controller.user_proj_set.loc[item,'select'] = self.FMFS_checkbutton_v[val].get()
        controller.user_proj_set.to_csv(controller.user_dir_demand/'user_proj_set.csv')

    def revise_setting(self,controller,row_val,col_val,new_value):
        self.selected_proj_set.loc[row_val,col_val] = float(new_value) 
        controller.user_proj_set.loc[row_val,col_val] = float(new_value)
        controller.user_proj_set.to_csv(controller.user_dir_demand/'user_proj_set.csv')

    def revise_percentage(self,controller,row_val,col_val,new_value):
        self.current_per.loc[row_val,col_val] = float(new_value)
        
    def add_h2_proj_all(self,item,df,controller):
        try: 
            controller.user_h2de_c_all = controller.user_h2de_c_all.drop(item,axis=0)
        except KeyError:
            pass
        controller.user_h2de_c_all = controller.user_h2de_c_all.append(df,ignore_index=False) 
        controller.user_h2de_c_all = misc.round_df(controller.user_h2de_c_all,2)
        controller.user_h2de_c_all.to_csv(controller.user_dir_demand/'user_h2de_c_all.csv')
        tree.treeview_show(self.FCD_tree,controller.user_h2de_c_all,[100,100],100)
        
    def import_file_h2de(self,controller): 
        b,df = misc.import_file(controller.user_dir_demand,'user_h2de.csv')
        controller.user_h2de = df if b == True else controller.user_h2de
        controller.user_h2de =  misc.round_df(controller.user_h2de,2)
        tree.treeview_show(self.FGD_tree,controller.user_h2de,200,100)

    def plot_h2de(self,controller):
        try: 
            self.figure_h2.get_tk_widget().pack_forget()
        except AttributeError: 
            pass     

        self.fig_h2 =  projection.plot_h2(self.h2_proj)
        self.figure_h2=FigureCanvasTkAgg(self.fig_h2,self.canvas_h2)
        self.figure_h2.draw()
        self.figure_h2.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
        self.figure_h2.get_tk_widget().bind('<Button-1>', lambda event:misc.save_fig(event,self.fig_h2,controller.user_dir,'H2Demand'))
        self.figure_h2.get_tk_widget().configure(scrollregion=(0,0,0,400))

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
            self.figure_h2_selected.get_tk_widget().bind('<Button-1>', lambda event:misc.save_fig(event,self.fig_h2_selected,controller.user_dir,'H2Demand'))
            self.figure_h2_selected.get_tk_widget().configure(scrollregion=(0,0,0,400))

    def update_plot(self,event,controller):  # Automatically carried out when country is selected.
        self.selected_country = self.FM_cbb.get()
        self.search_default_his_energy(controller)
        self.set_setting(controller) 
        self.set_percentage(controller)
        self.plot_project(controller)      

    def search_default_his_energy(self,controller):    
        for i in controller.default_d:
            if i != 'Others':
                text=(self.selected_country,i)
                self.selected_his_energy[i] = controller.default_his_energy.drop(controller.default_his_energy.index,axis=0)
                self.selected_his_energy[i] = self.selected_his_energy[i].append(controller.default_his_energy.loc[text],ignore_index=False)
                self.selected_his_energy[i] = self.selected_his_energy[i].dropna(axis=1,how='any')  
            else:
                self.selected_his_energy['Others'] = pd.DataFrame(columns=['country','sector']) 
                self.selected_his_energy['Others'] = self.selected_his_energy['Others'].set_index('country','sector',inplace=True)

    def plot_project(self,controller):

        for _,val in enumerate(controller.default_d):
            try: 
                self.figure[val].get_tk_widget().pack_forget()
            except KeyError or AttributeError: 
                pass  
            # plt.clf()
            if self.FMFS_checkbutton_v[val].get():
                item = (self.selected_country, val)
                title = 'Energy Consumption' if val != "Power" else 'Electricity Consumption'
                self.method,self.base_year,self.base,self.rate,self.dt,self.tm,self.k,self.ratio = tuple(self.selected_proj_set.loc[item][1:])
        
                self.proj_energy[val], self.h2_proj[val],self.coef[val] = projection.sector_proj(item,controller.user_b_y,controller.user_e_y,self.selected_his_energy[val],self.method,self.base_year,self.base,self.rate,self.dt,self.tm,self.k,self.ratio)              
                self.fig[val] = projection.plot_proj(self.selected_his_energy[val],self.proj_energy[val], self.h2_proj[val] ,self.selected_country + ', '+ val + " Sector, " + title,self.coef[val])  
                
                self.figure[val]=FigureCanvasTkAgg(self.fig[val],self.canvas_sector[val])
                self.figure[val].draw()
                self.figure[val].get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
                self.figure[val].get_tk_widget().bind('<Button-1>', lambda event,fig=self.fig[val] :misc.save_fig(event,fig,controller.user_dir,'H2Demand'))
                self.add_h2_proj_all(item,self.h2_proj[val],controller)
                # plt.close(self.fig[val])

        self.plot_h2de(controller)

    def update_demand_locations(self,controller):
        controller.user_demand_locations = []
        selected = controller.user_h2de.index.tolist()
        controller.user_demand_locations = selected

    def refresh_tables(self,controller,selected=None):
        tree.treeview_show(self.FM_tree_gd,misc.list_to_df(controller.user_demand,'location'),200,100)  
        tree.treeview_show(self.FGD_tree,controller.user_h2de,200,100)
        
    def save_to_csv(self,controller):
        controller.user_h2de.to_csv(controller.user_dir_demand/'user_h2de.csv')        

    def update_demand_locations_pages(self,controller):
        try:
            controller.tabs['H2_Transport'].FM_cbb_dg['values']=controller.user_demand_locations
        except KeyError:
            pass
        if controller.user_demand != [] and 2 not in controller.steps_done:
            controller.steps_done.append(2)
        if controller.user_demand == [] and 2 in controller.steps_done:
            controller.steps_done.remove(2)
        controller.update_steps_done()

"""
H2_Transport frame as Class
"""

class H2_Transport(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self, width, parent.winfo_width(), 3500, parent.winfo_height()-10)

        #frame main   
        self.frame_main = ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=1220,height =600)

        self.FM_canvas= tk.Canvas(self.frame_main,highlightthickness=0,borderwidth=0,bg = 'white')#
        self.FM_canvas.place(x=0,y=0,width=1210,height=300)#
        self.FM_canvas.configure(scrollregion=(0,0,0,300))

        self.FM_label_pg = ttk.Label(self.frame_main,text='Production',style='SgEC2.TLabel')    
        self.FM_label_pg.place(x=10,y=5,anchor="nw")    
        self.FM_cbb_pg_var = tk.IntVar()
        self.FM_cbb_pg_var.set(1)
        self.FM_cbb_pg_cb = ttk.Checkbutton(self.frame_main, text='', variable=self.FM_cbb_pg_var,onvalue=1,offvalue=0,style='SgEC.TCheckbutton',command = lambda:self.production_switch(controller))  
        self.FM_cbb_pg_cb.place(x=110, y=5,anchor="nw")              
        self.FM_cbb_pg = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_pg.place(x=10,y=35,anchor="nw",width=120)        
        self.FM_cbb_pg["values"]= controller.user_production_locations
        self.FM_cbb_pg.bind("<<ComboboxSelected>>",lambda event:self.update_after_pg(controller))    
        # self.FM_cbb_p = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        # self.FM_cbb_p.place(x=10,y=65,anchor="nw",width=120)  
        self.FM_cbb_pi = ttk.Combobox(self.frame_main,font=self.c_style.f5,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_pi.place(x=10+120+10,y=60,anchor="nw",width=60)        
        self.FM_cbb_pi.bind("<<ComboboxSelected>>",lambda event:self.update_after_pi(controller))   
        self.FM_entry_p_dtt_var = tk.StringVar()
        self.FM_entry_p_dtt_var.set('km')
        self.FM_entry_p_dtt = ttk.Entry(self.frame_main,textvariable=self.FM_entry_p_dtt_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_p_dtt.place(x=10+120+10,y=15,anchor="nw",width=60) 
    
        self.FM_entry_p_cost_out_var = tk.StringVar()
        self.FM_entry_p_cost_out_var.set('')
        self.FM_entry_p_cost_out = ttk.Entry(self.frame_main,textvariable=self.FM_entry_p_cost_out_var,font=self.c_style.f5,justify=tk.RIGHT,style='SgEC1.TEntry')    #  
        self.FM_entry_p_cost_out.place(x=10+120-50,y=160,anchor="nw",width=60) 
        self.FM_entry_p_cost_out.bind("<Return>",lambda event:self.entry_enter(controller,self.FM_entry_p_cost_out_var))
        self.FM_entry_p_ef_out_var = tk.StringVar()
        self.FM_entry_p_ef_out_var.set('')
        self.FM_entry_p_ef_out = ttk.Entry(self.frame_main,textvariable=self.FM_entry_p_ef_out_var,font=self.c_style.f5,justify=tk.RIGHT,style='SgEC1.TEntry')      
        self.FM_entry_p_ef_out.place(x=10+120-50,y=190,anchor="nw",width=60) 
        self.FM_entry_p_ef_out.bind("<Return>",lambda event:self.entry_enter(controller,self.FM_entry_p_ef_out_var))
        self.FM_entry_p_x_out_var = tk.StringVar()
        self.FM_entry_p_x_out_var.set('')
        self.FM_entry_p_x_out = ttk.Entry(self.frame_main,textvariable=self.FM_entry_p_x_out_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_p_x_out.place(x=10+120-50,y=220,anchor="nw",width=60) 

        self.FM_label_unit = ttk.Label(self.frame_main,text='H2 Equivalent',style='SgEC6.TLabel')    
        self.FM_label_unit.place(x=10,y=130,anchor="nw")    
        self.FM_cb_h2eq_var = tk.IntVar() 
        self.FM_cb_h2eq_var.set(1)
        self.FM_cb_h2eq = ttk.Checkbutton(self.frame_main, text='', variable=self.FM_cb_h2eq_var,onvalue=1,offvalue=0,style='SgEC.TCheckbutton')  
        self.FM_cb_h2eq.place(x=110, y=130,anchor="nw")              
        self.FM_label_cost = ttk.Label(self.frame_main,text='$/kg',style='SgEC6.TLabel')    
        self.FM_label_cost.place(x=10,y=160,anchor="nw")     
        self.FM_label_ef = ttk.Label(self.frame_main,text='kg'+ u'CO\u2082' +'/kg',style='SgEC6.TLabel')    
        self.FM_label_ef.place(x=10,y=190,anchor="nw")    
        self.FM_label_x = ttk.Label(self.frame_main,text='TPD, t/d',style='SgEC6.TLabel')    
        self.FM_label_x.place(x=10,y=220,anchor="nw")    

        self.FM_label_tg = {}
        self.FM_cbb_tg ={}
        self.FM_cbb_ti ={}        
        self.FM_entry_dtt_var = {}
        self.FM_entry_dtt = {}
        self.FM_entry_label_in = {}
        self.FM_entry_cost_in_var = {}
        self.FM_entry_cost_in = {}
        self.FM_entry_ef_in_var = {}
        self.FM_entry_ef_in = {}
        self.FM_entry_x_in_var = {}
        self.FM_entry_x_in = {}
        self.FM_entry_label_out = {}
        self.FM_entry_cost_out_var = {}
        self.FM_entry_cost_out = {}
        self.FM_entry_ef_out_var = {}
        self.FM_entry_ef_out = {}
        self.FM_entry_x_out_var = {}
        self.FM_entry_x_out = {}
        self.FM_label_stt = {}
        self.FM_entry_stt = {}
        self.FM_entry_stt_var = {}
        self.FM_cb_rental = {}
        self.FM_cb_rental_var = {}
        self.FM_entry_rental = {}
        self.FM_entry_rental_var = {}

        self.add_terminal_cbb(controller)
        
        self.FM_label_dg = ttk.Label(self.frame_main,text='Demand',style='SgEC2.TLabel')    
        self.FM_label_dg.place(x=1010,y=5,anchor="nw")    
        self.FM_cbb_dg = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_dg.place(x=1010,y=35,anchor="nw",width=120) #,height=30        
        # self.FM_cbb_dg["values"]= controller.user_demand_locations 
        self.FM_cbb_dg.bind("<<ComboboxSelected>>",lambda event:self.update_after_dg(controller))
        self.FM_cbb_di = ttk.Combobox(self.frame_main,font=self.c_style.f5,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_di.place(x=1010+120+10,y=60,anchor="nw",width=60)        
        self.FM_cbb_di["values"]= controller.default_end_i
        self.FM_cbb_t = ttk.Combobox(self.frame_main,font=self.c_style.f5,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_t.place(x=1010+120+10,y=5,anchor="nw",width=60)        
        self.FM_cbb_t["values"]= controller.user_t_s
        self.FM_cbb_t.current(0)
        self.FM_cbb_t.bind("<<ComboboxSelected>>",lambda event:self.update_after_t(controller))
        
        self.FM_line_tg = self.FM_canvas.create_line(110,50,1010,50,arrow=tk.LAST,width=3)
        self.FM_line_dg = self.FM_canvas.create_line(1110,50,1150,50,1150,60,arrow=tk.LAST,width=3)

        self.FM_entry_e_label_in = ttk.Label(self.frame_main,text='In',style='SgEC6.TLabel')    
        self.FM_entry_e_label_in.place(x=1010-10,y=130,anchor="nw")    
        self.FM_entry_e_cost_in_var = tk.StringVar()
        self.FM_entry_e_cost_in_var.set('')
        self.FM_entry_e_cost_in = ttk.Entry(self.frame_main,textvariable=self.FM_entry_e_cost_in_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_e_cost_in.place(x=1010-10,y=160,anchor="nw",width=60) 
        self.FM_entry_e_ef_in_var = tk.StringVar()
        self.FM_entry_e_ef_in_var.set('')
        self.FM_entry_e_ef_in = ttk.Entry(self.frame_main,textvariable=self.FM_entry_e_ef_in_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_e_ef_in.place(x=1010-10,y=190,anchor="nw",width=60) 
        self.FM_entry_e_x_in_var = tk.StringVar()
        self.FM_entry_e_x_in_var.set('')
        self.FM_entry_e_x_in = ttk.Entry(self.frame_main,textvariable=self.FM_entry_e_x_in_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_e_x_in.place(x=1010-10,y=220,anchor="nw",width=60) 
        self.FM_entry_e_label_out = ttk.Label(self.frame_main,text='Out',style='SgEC6.TLabel')    
        self.FM_entry_e_label_out.place(x=1010+120-50,y=130,anchor="nw")    
        self.FM_entry_e_cost_out_var = tk.StringVar()
        self.FM_entry_e_cost_out_var.set('')
        self.FM_entry_e_cost_out = ttk.Entry(self.frame_main,textvariable=self.FM_entry_e_cost_out_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_e_cost_out.place(x=1010+120-50,y=160,anchor="nw",width=60) 
        self.FM_entry_e_ef_out_var = tk.StringVar()
        self.FM_entry_e_ef_out_var.set('')
        self.FM_entry_e_ef_out = ttk.Entry(self.frame_main,textvariable=self.FM_entry_e_ef_out_var,font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_e_ef_out.place(x=1010+120-50,y=190,anchor="nw",width=60) 
        self.FM_entry_e_x_out_var = tk.StringVar()
        self.FM_entry_e_x_out_var.set('')
        self.FM_entry_e_x_out = ttk.Entry(self.frame_main,textvariable=self.FM_entry_e_x_out_var,font=self.c_style.f5,justify=tk.RIGHT,style='SgEC1.TEntry')      
        self.FM_entry_e_x_out.place(x=1010+120-50,y=220,anchor="nw",width=60) 
        self.FM_entry_e_x_out.bind("<Return>",lambda event:self.entry_enter(controller,self.FM_entry_e_x_out_var))
        self.FM_button_add_t = ttk.Button(self.frame_main,text='Add Terminal',style='SgEC3.TButton',command=lambda:self.add_terminal_cbb(controller))   
        self.FM_button_add_t.place(x=80,y=260,anchor="nw",width=140) 
        self.FM_button_delete_t = ttk.Button(self.frame_main,text='Delete Terminal',style='SgEC3.TButton',command=lambda:self.delete_terminal_cbb(controller))   
        self.FM_button_delete_t.place(x=250,y=260,anchor="nw",width=140) 

        self.FM_button_add_sc = ttk.Button(self.frame_main,text='Add HSC',style='SgEC3.TButton',command=lambda:self.user_hsc_add(controller))   
        self.FM_button_add_sc.place(x=600,y=260,anchor="nw",width=100) 
        self.FM_button_delete_sc = ttk.Button(self.frame_main,text='Delete HSC',style='SgEC3.TButton',command=lambda:self.user_hsc_delete(controller))   
        self.FM_button_delete_sc.place(x=710,y=260,anchor="nw",width=120) 
        self.FM_button_clear_sc = ttk.Button(self.frame_main,text='Delete All',style='SgEC3.TButton',command=lambda:self.user_hsc_clear(controller))   
        self.FM_button_clear_sc.place(x=840,y=260,anchor="nw",width=120) 
        self.FM_button_calculate_sc = ttk.Button(self.frame_main,text='Update HSC',style='SgEC3.TButton',command=lambda:self.user_hsc_update(controller))   
        self.FM_button_calculate_sc.place(x=970,y=260,anchor="nw",width=120) 
        self.FM_button_refresh_sc = ttk.Button(self.frame_main,text='New',style='SgEC3.TButton',command=lambda:self.hsc_new(controller))   
        self.FM_button_refresh_sc.place(x=1100,y=260,anchor="nw",width=100) 

        self.FM_frame_hsc = misc.FrameTreeButton(self.frame_main,width=600,height=250,text='Selected HSC') 
        self.FM_frame_hsc.place(x=600,y=310,anchor="nw") 
        self.FMHSC_tree = self.FM_frame_hsc.tree
        self.FMHSC_tree.bind('<<TreeviewSelect>>',lambda event:self.FMHSC_tree_selected(controller))    

        self.display_option = tk.IntVar()
        self.display_option.set(3)
        self.FM_rb_1 = ttk.Radiobutton(self.frame_main, text='Single', variable=self.display_option,value=1,style='SgEC.TCheckbutton')
        self.FM_rb_1.place(x=800,y=305,anchor="nw") 
        self.FM_rb_2 = ttk.Radiobutton(self.frame_main, text='Multiple', variable=self.display_option,value=2,style='SgEC.TCheckbutton')
        self.FM_rb_2.place(x=900,y=305,anchor="nw") 
        self.FM_rb_3 = ttk.Radiobutton(self.frame_main, text='Display All', variable=self.display_option,value=3,style='SgEC.TCheckbutton')
        self.FM_rb_3.place(x=1000,y=305,anchor="nw") 
        self.FM_rb_3.bind('<Button-1>', lambda event:self.refresh_tables(controller,selected=None))   
      
        self.FM_frame_ted = ttk.LabelFrame(self.frame_main, text='Data for current selection',style='SgEC.TLabelframe')
        self.FM_frame_ted.place(x=10,y=310,anchor="nw",width=580, height =250)
        self.FM_FTED_scrollable_frame = misc.ScrollableFrame(self.FM_frame_ted,580,580,800,220)
        self.FM_FTED_frame = ttk.Frame(self.FM_FTED_scrollable_frame,style='SgEC.TFrame')
        self.FM_FTED_frame.place(x=0,y=0,anchor="nw",width=580, height = 800) 

        #frame terminal, techno-economic data
        self.frame_TEDT = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of terminal',fun_2_n='Import',fun_2=lambda:self.import_file_tedt(controller))
        self.frame_TEDT.place(x=20,y=620,anchor="nw") 
        self.FTEDT_tree=self.frame_TEDT.tree   
        self.FTEDT_tree.bind('<<TreeviewSelect>>',lambda event:self.tree_selected(self.FTEDT_tree,controller.user_h2t_tedt,'terminal',controller))    
        self.FTEDT_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FTEDT_tree,250,100,self.revise_h2t_tedt,controller)) 

        #frame storage, techno-economic data
        self.frame_TEDS = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of storage',style='SgEC.TLabelframe',fun_2_n='Import',fun_2=lambda:self.import_file_teds(controller))
        self.frame_TEDS.place(x=640,y=620,anchor="nw") 
        self.FTEDS_tree=self.frame_TEDS.tree 
        self.FTEDS_tree.bind('<<TreeviewSelect>>',lambda event:self.tree_selected(self.FTEDS_tree,controller.user_h2s_teds,'storage',controller))    
        self.FTEDS_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FTEDS_tree,150,100,self.revise_h2s_teds,controller)) 

        #frame delivery, techno-economic data
        self.frame_delivery = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of delivery tool, e.g. ship, truck',fun_2_n='Import',fun_2=lambda:self.import_file_delivery(controller))
        self.frame_delivery.place(x=20,y=930,anchor="nw") 
        self.FD_tree=self.frame_delivery.tree 
        self.FD_tree.bind('<<TreeviewSelect>>',lambda event:self.tree_selected(self.FD_tree,controller.user_delivery,'delivery',controller))    
        self.FD_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FD_tree,100,100,self.revise_delivery,controller)) 

        #frame end node, techno-economic data
        self.frame_TEDE = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Techno-economic data of end node operation, e.g. HRS',fun_2_n='Import',fun_2=lambda:self.import_file_tede(controller))
        self.frame_TEDE.place(x=640,y=930,anchor="nw") 
        self.FTEDE_tree = self.frame_TEDE.tree  
        self.FTEDE_tree.bind('<<TreeviewSelect>>',lambda event:self.tree_selected(self.FTEDE_tree,controller.user_h2e_tede,'end',controller))    
        self.FTEDE_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FTEDE_tree,250,100,self.revise_h2e_tede,controller)) 

        #frame distance 
        self.frame_distance = misc.FrameTreeButton(self.scrollable_frame,width=600, height =300, text='Distance',fun_2_n='Import',fun_2=lambda:self.import_file_dd(controller))
        self.frame_distance.place(x=20,y=1240,anchor="nw") 
        self.FDD_tree = self.frame_distance.tree
        self.FDD_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FDD_tree,300,100,self.revise_dd,controller))                        

        #frame terminal, cost reduction factor 
        self.frame_CRFT = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Cost reduction factor of terminal',fun_2_n='Import',fun_2=lambda:self.import_file_crft(controller))
        self.frame_CRFT.place(x=20,y=1550,anchor="nw") 
        self.FCRFT_tree=self.frame_CRFT.tree   
        self.FCRFT_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FCRFT_tree,250,100,self.revise_h2t_crft,controller)) 

        #frame storage, cost reduction factor 
        self.frame_CRFS = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Cost reduction factor of storage',style='SgEC.TLabelframe',fun_2_n='Import',fun_2=lambda:self.import_file_crfs(controller))
        self.frame_CRFS.place(x=640,y=1550,anchor="nw") 
        self.FCRFS_tree=self.frame_CRFS.tree 
        self.FCRFS_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FCRFS_tree,150,100,self.revise_h2s_crfs,controller)) 

        #frame terminal, efficiency factor of terminal
        self.frame_EFT = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Efficiency factor of terminal processes',fun_2_n='Import',fun_2=lambda:self.import_file_eft(controller))
        self.frame_EFT.place(x=20,y=1760,anchor="nw") 
        self.FEFT_tree=self.frame_EFT.tree 
        self.FEFT_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FEFT_tree,250,100,self.revise_h2t_eft,controller)) 

        #frame end node, cost reduction factor 
        self.frame_CRFE = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Cost reducation factor of end node operation, e.g. HRS',fun_2_n='Import',fun_2=lambda:self.import_file_crfe(controller))
        self.frame_CRFE.place(x=640,y=1760,anchor="nw") 
        self.FCRFE_tree = self.frame_CRFE.tree  
        self.FCRFE_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FCRFE_tree,250,100,self.revise_h2e_crfe,controller)) 

        #frame end node, maximum operationg capacity factor of end node
        self.frame_MCFE = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Maximum operating capacity factor of end node operation, e.g. HRS',fun_2_n='Import',fun_2=lambda:self.import_file_mcfe(controller))
        self.frame_MCFE.place(x=20,y=1960,anchor="nw") 
        self.FMCFE_tree = self.frame_MCFE.tree  
        self.FMCFE_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FMCFE_tree,250,100,self.revise_h2e_mcfe,controller)) 

        #frame h2ip
        self.frame_H2IP = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Imported H2 price, $/kg H2',fun_2_n='Import',fun_2=lambda:self.import_file_h2ip(controller))
        self.frame_H2IP.place(x=20,y=2170,anchor="nw") 
        self.FH2IP_tree = self.frame_H2IP.tree  
        self.FH2IP_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FH2IP_tree,200,100,self.revise_h2ip,controller)) 

        #frame h2ie
        self.frame_H2IE = misc.FrameTreeButton(self.scrollable_frame,width=600, height =200, text='Imported H2 emissions factor, kg CO2/kg H2',fun_2_n='Import',fun_2=lambda:self.import_file_h2ie(controller))
        self.frame_H2IE.place(x=640,y=2170,anchor="nw") 
        self.FH2IE_tree = self.frame_H2IE.tree  
        self.FH2IE_tree.bind('<Double-1>',lambda event:tree.treeview_set_value(event,self.FH2IE_tree,200,100,self.revise_h2ie,controller)) 

        ##frame cost
        self.frame_cost = misc.FrameTreeButton(self.scrollable_frame,width=1220, height =300, text='HSC Cost Breakdown')
        self.frame_cost.place(x=20,y=2500,anchor="nw") 
        self.FC_tree = self.frame_cost.tree
        # cost canvas
        self.canvas_h2cost = tk.Canvas(self.scrollable_frame,bg='white')
        self.canvas_h2cost.place(x=20,y=2820,anchor="nw",width=1200, height =800)
                
        self.terminal_terms= {
        'ref':'Reference capacity, TPD',
        'capex':'Captial cost for reference capacity, Million $',
        'sf':'Scalling factor of capital cost',
        'b':'Capital cost for reference capacity, Million $',
        'fxopex':'Fixed operating cost factor (of capital cost)',
        'power':'Power consumption, kWh/kg H2',
        'loss': 'H2 loss during process, %',
        'eco2':'Emitted CO2, kg CO2/kg H2',
        'cco2':'Capttured CO2, kg CO2/kg H2',
        'lt':'Plant lifetime, year',
        'minc':'Minimum capacity, TPD',
        'maxc':'Maximum capacity, TPD',
        'mincf':'Minimum operating capacity factor',
        'maxcf':'Minimum operating capacity factor',
        'type':'Terminal type',
        'pl':'Piecewise linearization sections',
        'year':'Reference year',
        '%/year-l-c':'Capital cost reduction factor (linear)', 
        '%/year-n-c':'Capital cost reduction factor (non-linear)',
        '%/year-l-p':'Power consumption reduction factor (linear)', 
        '%/year-n-p':'Power consumption reduction factor (non-linear)',        
        }
        self.storage_terms = {
        'ref':'Reference capacity, TPD',
        'capex':'Captial cost for reference capacity, Million $',
        'sf':'Scalling factor of capital cost',
        'b':'Capital cost for reference capacity, Million $',
        'fxopex':'Fixed operating cost factor (of capital cost)',
        'rent':'Rental cost, M$/tonne/year',
        'power':'Power consumption, kWh/kg H2',
        'stt':'Storage time, days',
        'loss':'H2 loss during process, %',
        'lt':'Plant lifetime, year',
        'minc':'Minimum capacity, TPD',
        'maxc':'Maximum capacity, TPD',
        'mincf':'Minimum operating capacity factor',
        'maxcf':'Minimum operating capacity factor',
        'pl':'Piecewise linearization sections',
        'year':'Reference year',
        '%/year-l-c':'Capital cost reduction factor (linear)', 
        '%/year-n-c':'Capital cost reduction factor (non-linear)'   
        }
        self.delivery_terms = {
            'sfc':'Specific cost, $/kg H2/h',
            'unloadt':'Unloading time, h',
            'loadt':'Loading time, h',
            'fuel':'Fuel consumption, kWh/kg H2/1000km',
            'bog':'Boil-off gas, %/1000 km',
            'loss':'Unloading loss, %',            
            'asr':'Average delivery speed (regional), km/h',
            'asl':'Average delivery speed (local), km/h',
            'speed':'Speed, km/h',
            'power':'Power consumption, kWh/kg H2',
            'ac':'Power consumption, kWh/kg H2',
            'at':'Power consumption, kWh/kg H2',
            'capex':'Captial cost, M$',
            'fxopex':'Fixed operating cost factor (of capital cost)',
            'lt':'Lifetime, y',
            'min':'Minimum capacity factor',
            'max':'Maximum capacity factor',
            'wage':'Driver wage',
            'capextt':'Capital cost of tank, M$',
            'fxopextt':'Fixed operating cost of tank',
            'lttt':'Lifetime of tank, y',
            'gast':'Gas tank'
        }
        self.end_terms = {
        'sfc':'Specific fixed cost, $/kg H2',
        'ref':'Reference capacity, TPD',
        'capex':'Captial cost for reference capacity, Million $',
        'sf':'Scalling factor of capital cost',
        'b':'Capital cost for reference capacity, Million $',
        'fxopex':'Fixed operating cost factor (of capital cost)',
        'power':'Power consumption, kWh/kg H2',
        'loss': 'H2 loss during process, %',
        'eco2':'Emitted CO2, kg CO2/kg H2',
        'cco2':'Capttured CO2, kg CO2/kg H2',
        'lt':'Plant lifetime, year',
        'minc':'Minimum capacity, TPD',
        'maxc':'Maximum capacity, TPD',
        'mincf':'Minimum operating capacity factor',
        'maxcf':'Minimum operating capacity factor',
        'pl':'Piecewise linearization sections',
        'year':'Reference year',
        '%/year-l-c':'Capital cost reduction factor (linear)', 
        '%/year-n-c':'Capital cost reduction factor (non-linear)',
        'maxcflo':'Operating capacity factor (linear)', 
        'maxcfup':'Operating capacity factor (non-linear)',            
        }  
        self.terms = {
        'terminal':self.terminal_terms,
        'storage':self.storage_terms,
        'delivery':self.delivery_terms,
        'end':self.end_terms    
        }
        self.terminal_entry= {}
        self.storage_entry = {}
        self.delivery_entry = {}
        self.end_entry = {}  
        self.entry = {
        'terminal':self.terminal_entry,
        'storage':self.storage_entry,
        'delivery':self.delivery_entry,
        'end':self.end_entry       
        }   
        self.terminal_entry_var= {}
        self.storage_entry_var = {}
        self.delivery_entry_var = {}
        self.end_entry_var = {}  
        self.entry_var = {
        'terminal':self.terminal_entry_var,
        'storage':self.storage_entry_var,
        'delivery':self.delivery_entry_var,
        'end':self.end_entry_var       
        }   
        self.terminal_labels= {}
        self.storage_labels = {}
        self.delivery_labels = {}
        self.end_labels = {}
        self.labels= {
        'terminal':self.terminal_labels,
        'storage':self.storage_labels,
        'delivery':self.delivery_labels,
        'end':self.end_labels       
        }   
        self.current_which = ''

        self.current_hsc = ''
        self.current_hsc_dtt={}
        self.current_hsc_t = self.FM_cbb_t.get()
        self.current_hsc_i = []

        self.loading_from_project(controller)

    def loading_from_project(self,controller):

        tree.treeview_show(self.FMHSC_tree,misc.list_to_df(controller.user_hsc,'location_form_location_form'),600,100,None)
        self.refresh_tables(controller)
        self.update_pages(controller)

    def entry_enter(self,controller,var):
        t = var.get()
        f = round(float(t),1)
        var.set(str(f))

    def production_switch(self,controller):
        if self.FM_cbb_pg_var.get() == 0:
            self.FM_cbb_pg['values'] = controller.user_locations
        else:
            self.FM_cbb_pg['values'] =  controller.user_production_locations

    def update_after_pg(self,controller):
        # update information after select production location
        if self.FM_cbb_pg_var.get() != 0: # If H2 production is considered. 
            self.FM_cbb_pi['values'] = ['CH20P']
            self.FM_cbb_tg[0].set(self.FM_cbb_pg.get())
            self.FM_entry_p_dtt_var.set('0km')
            self.FM_cbb_pi.current(0)
            self.update_after_pi(controller)

            self.find_p_cost(controller,1000)

        else:
            self.FM_cbb_pi['values'] = controller.default_delivery_i
            self.FM_entry_p_dtt_var.set('0km')
            self.FM_entry_p_cost_out_var.set('2')
            self.FM_entry_p_ef_out_var.set('3')
            self.FM_entry_p_x_out_var.set('')
        
    def update_after_pi(self,controller):
        # updata infromation after select hydrogen from after production
        try:
            self.FM_cbb_ti[0]['values'] = controller.tp_dict[self.FM_cbb_pi.get()]
            self.FM_cbb_ti[0].set('')
        except KeyError:
            self.FM_cbb_ti[0]['values'] = ''
            self.FM_cbb_ti[0].set('')

    def update_after_tg(self,controller,i):
        if i!=0:
            for m in range(i):
                if self.FM_cbb_tg[m].get() == self.FM_cbb_tg[i].get():
                    self.FM_cbb_tg[i].set('')
                    messagebox.showinfo('Warning','Please choose differnt terminals!')
                    return
            self.update_after_titgdg(controller,i-1)        
        self.update_after_titgdg(controller,i)

        # update demand locations
        country = controller.user_gcountry.loc[self.FM_cbb_tg[i].get(),'country']
        d_list = []
        for d in controller.user_demand_locations:
            if controller.user_gcountry.loc[d,'country'] == country:
                d_list.append(d)

        self.FM_cbb_dg["values"]= d_list
    
    def update_after_ti(self,controller,i):
        if i+1 in self.FM_cbb_ti: 
            try:
                self.FM_cbb_ti[i+1]['values'] = controller.tp_dict[self.FM_cbb_ti[i].get()]
            except KeyError:
                self.FM_cbb_ti[i+1]['values'] = ''
            self.FM_cbb_ti[i+1].set('')
        else:
            try:
                self.FM_cbb_di['values'] = controller.e_dict[self.FM_cbb_ti[i].get()]
            except KeyError:
                self.FM_cbb_di['values'] = ''
            self.FM_cbb_di.set('')
        self.update_after_titgdg(controller,i)

    def update_after_dg(self,controller):
        i = len(self.FM_cbb_tg) - 1
        self.update_after_titgdg(controller,i)
        self.update_after_t(controller)

    def update_after_titgdg(self,controller,i):    
        if self.FM_cbb_ti[i].get() !='' and self.FM_cbb_tg[i].get() !='':
            if i+1 in self.FM_cbb_ti: 
                g_gg = self.FM_cbb_tg[i].get() + '_' + self.FM_cbb_tg[i+1].get()     
            else:  
                g_gg = self.FM_cbb_tg[i].get() + '_' + self.FM_cbb_dg.get()       
            try:
                
                distance = str(controller.default_dd.loc[g_gg,misc.delivery_mode(self.FM_cbb_ti[i].get())]) 
            except KeyError:
                try:
                    distance = str(controller.user_dd.loc[g_gg,misc.delivery_mode(self.FM_cbb_ti[i].get())]) 
                except KeyError:    
                    distance = ''
            
            self.FM_entry_dtt_var[i].set( distance +'km')

    def update_after_t(self,controller):
        if self.FM_cbb_dg.get()!='' and self.FM_cbb_t.get() !='':
            self.current_hsc_t = self.FM_cbb_t.get()
            self.FM_entry_e_x_out_var.set(round(controller.user_h2de.loc[self.FM_cbb_dg.get(),self.FM_cbb_t.get()],1))

    def add_terminal_cbb(self,controller):
        if 0 not in self.FM_label_tg:
            number = 0
        elif 1 not in self.FM_label_tg:
            number = 1
        elif 2 not in self.FM_label_tg:
            number = 2
        elif 3 not in self.FM_label_tg:
            number = 3
        else:
            return

        self.FM_label_tg[number] = ttk.Label(self.frame_main,text='Terminal',style='SgEC2.TLabel')    
        self.FM_label_tg[number].place(x=10+200*(number+1),y=5,anchor="nw")    
        self.FM_cbb_tg[number] = ttk.Combobox(self.frame_main,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_tg[number].place(x=10+200*(number+1),y=35,anchor="nw",width=120)         
        self.FM_cbb_tg[number]["values"]= controller.user_locations
        self.FM_cbb_tg[number].bind("<<ComboboxSelected>>",lambda event:self.update_after_tg(controller,number)) 
        self.FM_cbb_ti[number] = ttk.Combobox(self.frame_main,font=self.c_style.f5,style='SgEC.TCombobox',state = 'readonly') 
        self.FM_cbb_ti[number].place(x=10+200*(number+1)+120+10,y=60,anchor="nw",width=60)        
        self.FM_cbb_ti[number]["values"]= controller.default_delivery_i
        self.FM_cbb_ti[number].bind("<<ComboboxSelected>>",lambda event:self.update_after_ti(controller,number))
        self.FM_entry_dtt_var[number] = tk.StringVar()
        self.FM_entry_dtt_var[number].set('km')
        self.FM_entry_dtt[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_dtt_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_dtt[number].place(x=10+200*(number+1)+120+10,y=15,anchor="nw",width=60) 

        # self.FM_label_stt[number] = ttk.Label(self.frame_main,text='Store days',style='SgEC6.TLabel')    
        # self.FM_label_stt[number].place(x=10+200*(number+1),y=70,anchor="nw")    
        # self.FM_entry_stt_var[number] = tk.StringVar()
        # self.FM_entry_stt_var[number].set('')
        # self.FM_entry_stt[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_stt_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        # self.FM_entry_stt[number].place(x=10+200*(number+1)+ 80,y=70,anchor="nw",width=40) 
        # self.FM_cb_rental_var[number] = tk.IntVar()
        # self.FM_cb_rental_var[number].set(0)
        # self.FM_cb_rental[number] = ttk.Checkbutton(self.frame_main, text='Rental', variable=self.FM_cb_rental_var[number],onvalue=1,offvalue=0,style='SgEC2.TCheckbutton')  
        # self.FM_cb_rental[number].place(x=10+200*(number+1),y=100,anchor="nw")    
        # self.FM_entry_rental_var[number] = tk.StringVar()
        # self.FM_entry_rental_var[number].set('')
        # self.FM_entry_rental[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_rental_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        # self.FM_entry_rental[number].place(x=10+200*(number+1)+ 80,y=100,anchor="nw",width=40) 

        self.FM_entry_label_in[number] = ttk.Label(self.frame_main,text='In',style='SgEC6.TLabel')    
        self.FM_entry_label_in[number].place(x=10+200*(number+1)-10,y=130,anchor="nw")    
        self.FM_entry_cost_in_var[number] = tk.StringVar()
        self.FM_entry_cost_in_var[number].set('')
        self.FM_entry_cost_in[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_cost_in_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_cost_in[number].place(x=10+200*(number+1)-10,y=160,anchor="nw",width=60) 
        self.FM_entry_ef_in_var[number] = tk.StringVar()
        self.FM_entry_ef_in_var[number].set('')
        self.FM_entry_ef_in[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_ef_in_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_ef_in[number].place(x=10+200*(number+1)-10,y=190,anchor="nw",width=60) 
        self.FM_entry_x_in_var[number] = tk.StringVar()
        self.FM_entry_x_in_var[number].set('')
        self.FM_entry_x_in[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_x_in_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_x_in[number].place(x=10+200*(number+1)-10,y=220,anchor="nw",width=60) 
        self.FM_entry_label_out[number] = ttk.Label(self.frame_main,text='Out',style='SgEC6.TLabel')    
        self.FM_entry_label_out[number].place(x=10+200*(number+1)+120-50,y=130,anchor="nw")    
        self.FM_entry_cost_out_var[number] = tk.StringVar()
        self.FM_entry_cost_out_var[number].set('')
        self.FM_entry_cost_out[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_cost_out_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_cost_out[number].place(x=10+200*(number+1)+120-50,y=160,anchor="nw",width=60) 
        self.FM_entry_ef_out_var[number] = tk.StringVar()
        self.FM_entry_ef_out_var[number].set('')
        self.FM_entry_ef_out[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_ef_out_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_ef_out[number].place(x=10+200*(number+1)+120-50,y=190,anchor="nw",width=60) 
        self.FM_entry_x_out_var[number] = tk.StringVar()
        self.FM_entry_x_out_var[number].set('')
        self.FM_entry_x_out[number] = ttk.Entry(self.frame_main,textvariable=self.FM_entry_x_out_var[number],font=self.c_style.f5,justify=tk.RIGHT)      
        self.FM_entry_x_out[number].place(x=10+200*(number+1)+120-50,y=220,anchor="nw",width=60) 
        
        if number>0:
            self.update_after_ti(controller,number-1)
        else:
            self.update_after_pi(controller)

    def delete_terminal_cbb(self,controller):
        if 3 in self.FM_label_tg:
            number = 3        
        elif 2 in self.FM_label_tg:
            number = 2
        elif 1 in self.FM_label_tg:
            number = 1
        # elif 0 in self.FM_label_tg:
        #     number = 0
        else:
            return

        self.FM_cbb_tg[number].destroy()
        self.FM_label_tg[number].destroy() 
        self.FM_cbb_ti[number].destroy()
        self.FM_entry_dtt[number].destroy()
        self.FM_entry_label_in[number].destroy()
        self.FM_entry_cost_in[number].destroy()
        self.FM_entry_ef_in[number].destroy()
        self.FM_entry_x_in[number].destroy()
        self.FM_entry_label_out[number].destroy()
        self.FM_entry_cost_out[number].destroy()
        self.FM_entry_ef_out[number].destroy()
        self.FM_entry_x_out[number].destroy()
        # self.FM_label_stt[number].destroy()
        # self.FM_entry_stt[number].destroy()
        # self.FM_cb_rental[number].destroy()
        # self.FM_entry_rental[number].destroy()

        del self.FM_label_tg[number]    
        del self.FM_cbb_tg[number]
        del self.FM_cbb_ti[number]
        del self.FM_entry_dtt[number]
        del self.FM_entry_dtt_var[number]
        del self.FM_entry_label_in[number]
        del self.FM_entry_cost_in_var[number]
        del self.FM_entry_ef_in_var[number]
        del self.FM_entry_x_in_var[number]
        del self.FM_entry_cost_out_var[number]
        del self.FM_entry_ef_out_var[number]
        del self.FM_entry_x_out_var[number]
        del self.FM_entry_label_out[number]
        # del self.FM_label_stt[number]
        # del self.FM_entry_stt[number]
        # del self.FM_entry_stt_var[number]
        # del self.FM_cb_rental[number]
        # del self.FM_cb_rental_var[number]
        # del self.FM_entry_rental[number]
        # del self.FM_entry_rental_var[number]

    def tree_selected(self,tv,user_df,which,controller):
        # For techno-economic tables
        selected = tree.treeview_current_selection(tv,value=True)
        if len(selected)==1:
            select = selected[0]

            if  self.current_which =='' or self.current_which != which: 
                for child in self.FM_FTED_frame.winfo_children():
                    child.destroy()
                new_h = (len(self.terms[which]))*30+5
                if new_h > 220:
                    self.FM_FTED_frame.configure(height=new_h)
                    self.FM_FTED_scrollable_frame.configure(height=new_h)
                                    
                i = 0
                for term in self.terms[which]:
                    name = self.terms[which][term] + ' (' +  term  +')'
                    label = ttk.Label(self.FM_FTED_frame,text=name,style='SgEC2.TLabel')  
                    label.place(x=10,y=5 + i*30,anchor="nw")    

                    var = tk.StringVar()
                    entry = ttk.Entry(self.FM_FTED_frame,textvariable=var,font=self.c_style.f3, width=10)      
                    entry.place(x=10+440,y=5 + i*30,anchor="nw") 
                    i = i + 1
                    entry.bind('<Return>', lambda event,term=term,which=which,select=select,user_df=user_df:self.revise_ted_current(controller,term,which,select,user_df))    
                    self.labels[which][term] = label
                    self.entry[which][term] = entry 
                    self.entry_var[which][term] = var
                self.current_which = which 
            self.refresh_ted_current(user_df,select,which,controller=controller)

    def refresh_ted_current(self,user_df,select,which,controller):
        self.current = user_df.loc[select]
        for term in self.terms[which]:
            self.entry_var[which][term].set(str(self.current[term])) 
            
    def revise_ted_current(self,controller,term,which,select,user_df):
        user_df.loc[select,term] = float(self.entry_var[which][term].get())
        self.save_to_csv(controller)
        #If projection settings are revised, it should re-project data.
        if which == 'terminal':
            self.check_crft_eft(controller,select,term)
        elif which == 'end':
            self.check_crfe_acfe(controller,select,term)
        elif which == 'storage':
            self.check_crfs(controller,select,term)
        self.refresh_tables(controller)

    def FMHSC_tree_selected(self,controller):
        if self.display_option.get()==3:
            pass
        else:
            self.refresh_tables(controller,selected=tree.treeview_current_selection(self.FMHSC_tree,value=True))
        # Re-creat the HSC
        self.hsc_re_construct(controller,selected=tree.treeview_current_selection(self.FMHSC_tree,value=True))

    def hsc_re_construct(self,controller,selected):
        if len(selected)>1:
            return
        self.hsc_new(controller,selected[0])

    def find_p_cost(self,controller,tpd):
        temp = []
        temp_2 = []
        p_country = self.FM_cbb_pg.get()
        for item in controller.user_production:
            if p_country in item:
                g,p,e,i = item  
                (_,_,_,_,_,h2_cost),_ = controller.tabs['H2_Production'].h2_production_cost(controller,gpei=item,tpd=tpd,year=self.current_hsc_t)    
                temp.append(h2_cost)  
                temp_2.append(controller.user_h2p_tedp.loc[item,'eco2'])
        if temp == []:
            return
        self.FM_entry_p_cost_out_var.set(round(min(temp),1))
        self.FM_entry_p_ef_out_var.set(round(temp_2[temp.index(min(temp))],1))        

    def hsc_new(self,controller,hsc=None):
        g_list = ['','','']
        i_list = ['','','']
        c_list = ['','','','','']
        x_list = ['','','','','']
        ef_list = ['','','','','']
        dd_list = ['km','km']

        if hsc !=None:
            gi_list = list(hsc.split('_'))
            g_list = gi_list[::2]  # list[i:j:2]
            i_list = gi_list[1::2]
            c_list = misc.remove_nan(controller.user_hsc_cost.loc[hsc,['P','T1_In','T1_Out','T2_In','T2_Out','T3_In','T3_Out','T4_In','T4_Out','E_In','E_Out']].values)
            x_list = misc.remove_nan(controller.user_hsc_cost.loc[hsc,['P_x','T1_In_x','T1_Out_x','T2_In_x','T2_Out_x','T3_In_x','T3_Out_x','T4_In_x','T4_Out_x','E_In_x','E_Out_x']].values)
            ef_list = misc.remove_nan(controller.user_hsc_cost.loc[hsc,['P_e','T1_In_e','T1_Out_e','T2_In_e','T2_Out_e','T3_In_e','T3_Out_e','T4_In_e','T4_Out_e','E_In_e','E_Out_e']].values)
            dd_list = []
            for k in range(len(g_list)-1):
                g_gg = g_list[k]+ '_' +g_list[k+1]
                temp = str(controller.user_dd.loc[g_gg,misc.delivery_mode(i_list[k])]) + 'km'
                dd_list.append(temp)
            if self.FM_cb_h2eq_var.get() == 0:
                factor = []
                for kk in i_list:
                    factor.append(misc.h2_eq_f(kk))
                    factor.append(misc.h2_eq_f(kk))
                factor.pop()
                c_list = np.round(np.array(c_list)*np.array(factor),1)
                x_list = np.round(np.array(x_list)/np.array(factor),1)
                ef_list = np.round(np.array(ef_list)*np.array(factor),1) 

        pg = g_list[0]
        pi = i_list[0]
        n = len(g_list)
        tg = g_list[1:n-1]
        ti = i_list[1:n-1]
        dg = g_list[-1]
        di = i_list[-1]
        
        pc = c_list[0]
        n = len(c_list)
        tc = c_list[1:n-2]
        dc = c_list[-2:]

        pe = ef_list[0]
        n = len(ef_list)
        te = ef_list[1:n-2]
        de = ef_list[-2:]

        px = x_list[0]
        n = len(x_list)
        tx = x_list[1:n-2]
        dx = x_list[-2:]

        pdd = dd_list[0]
        tdd = dd_list[1:]

        self.FM_cbb_pg.set(pg)
        self.FM_cbb_pi.set(pi)
        self.FM_entry_p_dtt_var.set(pdd)
        self.FM_entry_p_cost_out_var.set(pc)
        self.FM_entry_p_ef_out_var.set(pe)
        self.FM_entry_p_x_out_var.set(px) #

        if len(self.FM_cbb_tg) >1 :
            for key in range(len(self.FM_cbb_tg)-1):
                self.delete_terminal_cbb(controller)
        if len(tg) >1: # len(tg) = number of terminals
            for key in range(len(tg)-1):
                self.add_terminal_cbb(controller)

        for key in self.FM_cbb_tg:    
            self.FM_cbb_tg[key].set(tg[key])
            self.FM_cbb_ti[key].set(ti[key])
            self.FM_entry_dtt_var[key].set(tdd[key])
            self.FM_entry_cost_in_var[key].set(tc[key*2])
            self.FM_entry_ef_in_var[key].set(te[key*2])
            self.FM_entry_x_in_var[key].set(tx[key*2]) #
            self.FM_entry_cost_out_var[key].set(tc[key*2+1])
            self.FM_entry_ef_out_var[key].set(te[key*2+1])
            self.FM_entry_x_out_var[key].set(tx[key*2+1]) #

        self.FM_cbb_dg.set(dg)
        self.FM_cbb_di.set(di)
        self.FM_entry_e_cost_in_var.set(dc[0])
        self.FM_entry_e_ef_in_var.set(de[0])
        self.FM_entry_e_x_in_var.set(dx[0]) # 
        self.FM_entry_e_cost_out_var.set(dc[1])
        self.FM_entry_e_ef_out_var.set(de[1])
        self.FM_entry_e_x_out_var.set(dx[1]) #

    def hsc_display(self,controller):
        # Check if h2 cost, h2 emissions factor, and demand are given. 
        if self.FM_entry_e_x_out_var.get() == '' or self.FM_entry_p_cost_out_var.get() == '' or self.FM_entry_p_ef_out_var.get() == '' :
            messagebox.showinfo('Warning','Please provide data for calculation!')
            return
        # Check if infomration is missed for the HSC
        if self.get_hsc(controller)==None:
            return  
        #First step is to find h2 input according to demand, based on HSC mass balance
        demand = float(self.FM_entry_e_x_out_var.get())
        x_list = self.hsc_calculation(controller,self.current_hsc,self.current_hsc_dtt,demand=demand)
        #Refresh h2 production cost for the capacity. 
        if self.FM_cbb_pg_var.get() != 0:
            self.find_p_cost(controller,tpd=round(x_list[0],1))
        
        #Second step is to calculate cost along the entire HSC.
        h2p = float(self.FM_entry_p_cost_out_var.get())
        hef = float(self.FM_entry_p_ef_out_var.get())
        if self.FM_cb_h2eq_var.get() == 0:
            h2p = h2p/misc.h2_eq_f(self.FM_cbb_pi.get())
            hef = hef/misc.h2_eq_f(self.FM_cbb_pi.get())

        _,c_list,ef_list = self.hsc_calculation(controller,self.current_hsc,self.current_hsc_dtt,demand=demand,h2p=h2p,hef=hef)
        
        if self.FM_cb_h2eq_var.get() == 0:
            factor = []
            for kk in self.current_hsc_i:
                factor.append(misc.h2_eq_f(kk))
                factor.append(misc.h2_eq_f(kk))
            factor.pop()
            c_list_2 = np.round(np.array(c_list)*np.array(factor),1) 
            x_list_2 = np.round(np.array(x_list)/np.array(factor),1)
            ef_list_2 = np.round(np.array(ef_list)*np.array(factor),1) 
        else:
            c_list_2 = c_list
            x_list_2 = x_list
            ef_list_2 = ef_list

        length = len(x_list)
        length_2 = len(self.FM_cbb_tg)
        for i in range(length_2):
            self.FM_entry_cost_in_var[i].set(round(c_list_2[i*2+1],1))
            self.FM_entry_ef_in_var[i].set(round(ef_list_2[i*2+1],1))
            if i == 0:
                self.FM_entry_x_in_var[i].set(round(x_list_2[i*2+1],1))  #
            else:
                self.FM_entry_x_in_var[i].set(round(x_list_2[i*2+1],1))  #
            self.FM_entry_cost_out_var[i].set(round(c_list_2[i*2+2],1))
            self.FM_entry_ef_out_var[i].set(round(ef_list_2[i*2+2],1))
            self.FM_entry_x_out_var[i].set(round(x_list_2[i*2+2],1)) #
        self.FM_entry_e_cost_out_var.set(round(c_list_2[-1],1))
        self.FM_entry_e_ef_out_var.set(round(ef_list_2[-1],1))
        self.FM_entry_e_x_out_var.set(round(x_list_2[-1],1))    #
        self.FM_entry_e_cost_in_var.set(round(c_list_2[-2],1))
        self.FM_entry_e_ef_in_var.set(round(ef_list_2[-2],1))
        self.FM_entry_e_x_in_var.set(round(x_list_2[-2],1))   #

        self.FM_entry_p_cost_out_var.set(round(c_list_2[0],1))   #
        self.FM_entry_p_ef_out_var.set(round(ef_list_2[0],1))   
        self.FM_entry_p_x_out_var.set(round(x_list_2[0],1))           
        index = ['P','T1_In','T1_Out','T2_In','T2_Out','T3_In','T3_Out','T4_In','T4_Out','E_In','E_Out']
        index_x = ['P_x','T1_In_x','T1_Out_x','T2_In_x','T2_Out_x','T3_In_x','T3_Out_x','T4_In_x','T4_Out_x','E_In_x','E_Out_x']
        index_e = ['P_e','T1_In_e','T1_Out_e','T2_In_e','T2_Out_e','T3_In_e','T3_Out_e','T4_In_e','T4_Out_e','E_In_e','E_Out_e']
        temp_dict = {}
        
        if self.current_hsc in controller.user_hsc_cost.index.tolist():
            controller.user_hsc_cost = controller.user_hsc_cost.drop(self.current_hsc,axis=0)
        for k in range(length-2):
            temp_dict[index[k]] = c_list[k]
            temp_dict[index_x[k]] = x_list[k]
            temp_dict[index_e[k]] = ef_list[k]
        temp_dict['E_In'] = c_list[-2]     
        temp_dict['E_Out'] = c_list[-1]
        temp_dict['E_In_x'] = x_list[-2]     
        temp_dict['E_Out_x'] = x_list[-1]
        temp_dict['E_In_e'] = ef_list[-2]     
        temp_dict['E_Out_e'] = ef_list[-1]
        pd_series = pd.Series(temp_dict,name=self.current_hsc)
        controller.user_hsc_cost = controller.user_hsc_cost.append(pd_series, ignore_index = False)
        controller.user_hsc_cost = controller.user_hsc_cost.round(1)

    def hsc_calculation(self,controller,hsc,dtt,demand,**kwargs):
        hsc_list = self.break_hsc(controller,hsc)
        haha = list(range(len(hsc_list)))
        haha.reverse()
        x_list = [demand]
        
        # first step is to calculate mass balance according to the demand.
        for k in haha:
            if k%2 !=0:
                if hsc_list[k] in controller.user_geii:
                    g,i_in,i_out = hsc_list[k].split('_')
                    [x_in,_],_ = transport.end_metrics(controller.user_h2e_tede,g=g,i_in=i_in,i_out=i_out,x_in='',x_out=x_list[-1])
                else:
                    g,i_in,i_out = hsc_list[k].split('_')
                    [x_in,_,_,_,_],_ = transport.terminal_metrics(controller.user_h2t_tedt,controller.user_h2s_teds,controller.default_terminalpath,
                        g=g,i_in=i_in,i_out=i_out,x_in='',x_out=x_list[-1],sp='')
            else:
                g,gg,i = hsc_list[k].split('_')
                g_gg_i = g + '_' + gg + '_' + i
                distance = dtt[g_gg_i]
                [x_in,_],_ = transport.delivery_metrics(controller.user_delivery,g='',i=i,x_in='',x_out=x_list[-1],distance=distance)
            x_list.append(x_in)
        x_list.reverse()
        
        if kwargs != {}:
            c_list = [kwargs['h2p']] 
            ef_list =[kwargs['hef']]
            year = self.current_hsc_t
            # second step is to caluculate cost according to the input price and mass balance results
            haha.reverse()
            for k in haha:
                if k%2 !=0:
                    if hsc_list[k] in controller.user_geii:
                        g,i_in,i_out = hsc_list[k].split('_')
                        _,_,[ef],[cost,_] = transport.end_metrics(controller.user_h2e_tede,g=g,i_in=i_in,i_out=i_out,x_in=x_list[k],x_out='',
                            ef_in=ef_list[-1],c_in=c_list[-1],lf=controller.user_pr.loc[(g,'LF'),year],uf='',dr=controller.user_pr.loc[(g,'Rate'),year],
                            ep=controller.user_pr.loc[(g,'GridP'),year],gef=controller.user_pr.loc[(g,'GridEF'),year],ct=controller.user_pr.loc[(g,'CT'),year])
                    else:
                        g,i_in,i_out = hsc_list[k].split('_')
                        _,_,[ef],[cost,_] = transport.terminal_metrics(controller.user_h2t_tedt,controller.user_h2s_teds,controller.default_terminalpath,
                            g=g,i_in=i_in,i_out=i_out,x_in=x_list[k],x_out='',sp='',
                            ef_in=ef_list[-1],c_in=c_list[-1],lf=controller.user_pr.loc[(g,'LF'),year],uf='',dr=controller.user_pr.loc[(g,'Rate'),year],
                            ep=controller.user_pr.loc[(g,'GridP'),year],gef=controller.user_pr.loc[(g,'GridEF'),year],ct=controller.user_pr.loc[(g,'CT'),year])
                else:
                    g,gg,i = hsc_list[k].split('_')
                    g_gg_i = g + '_' + gg + '_' + i
                    distance = dtt[g_gg_i]
                    if misc.delivery_mode(i) == 'ship':
                        fp=controller.user_pr.loc[(g,'FPS'),year]/(42/3.6)/1000  # 44MJ/kg  $/ton  to $/kWh
                        ef=controller.user_pr.loc[(g,'EFSF'),year]/(42/3.6)/1000
                    else:
                        fp=controller.user_pr.loc[(g,'FPT'),year]/(36/3.6) # 36MJ/L $/L to $/kWh
                        ef=controller.user_pr.loc[(g,'EFTF'),year]/(36/3.6)                   
                    _,_,[ef],[cost,_] = transport.delivery_metrics(controller.user_delivery,g='',i=i,x_in=x_list[k],x_out='',distance=distance,
                        ef_in=ef_list[-1],c_in=c_list[-1],uf='',dr=controller.user_pr.loc[(g,'Rate'),year],
                        ep=controller.user_pr.loc[(g,'GridP'),year],gef=controller.user_pr.loc[(g,'GridEF'),year],ct=controller.user_pr.loc[(g,'CT'),year],fp=fp,ef=ef)
                c_list.append(cost)
                ef_list.append(ef)
            return x_list,c_list,ef_list
        else:
            return x_list

    def break_hsc(self,controller,hsc,ind=1):
        hsc_tuple = tuple(hsc.split('_'))
        result = []
        gtii_list = []
        gsi_list = []
        geii_list = []
        delivery_i_list = []
        dd_list = []
        
        for i in range(len(hsc_tuple)):
            if i!=0 and i!=len(hsc_tuple)-1 and i%2 != 0 :  # delivery 
                g_gg_i = hsc_tuple[i-1] + '_' + hsc_tuple[i+1] + '_' + hsc_tuple[i]
                result.append(g_gg_i)
                delivery_i_list.append(hsc_tuple[i])
                dd_list.append(g_gg_i)
                
            elif i!=0 and i!=len(hsc_tuple)-1 and i%2 == 0 and i!=len(hsc_tuple)-2: # terminal process 
                gii = hsc_tuple[i] + '_' + hsc_tuple[i-1] + '_' + hsc_tuple[i+1] 
                result.append(gii)
                g = hsc_tuple[i]
                i_ii = hsc_tuple[i-1] + '_' + hsc_tuple[i+1] 
                #terminal process
                try:   
                    process = list(set(controller.default_terminalpath.loc[i_ii,['t1','t2','t3']].tolist()))#
                    storage = controller.default_terminalpath.loc[i_ii,'s']
                except KeyError:
                    messagebox.showinfo('Warning',i_ii + ' is not in the default terminal pathway!')
                    return    
                if 'None' in process:
                    process.remove('None') # remove NaN
                for m in process:#
                    gtii = g + '_' + m
                    gtii_list.append(gtii)
                # storage
                if storage !='None':    
                    gsi = g + '_' + storage
                    gsi_list.append(gsi)
                # end 
            elif i==len(hsc_tuple)-2: #end 
                geii = hsc_tuple[i] + '_' + hsc_tuple[i-1] + '_' + hsc_tuple[i+1] 
                result.append(geii)
                geii_list.append(geii)
                
        if ind ==1:
            return result
        else:
            gtii_list = list(set(gtii_list))
            gsi_list = list(set(gsi_list))
            geii_list = list(set(geii_list))
            delivery_i_list = list(set(delivery_i_list)) 
            dd_list = list(set(dd_list))    
            return result,gtii_list,gsi_list,geii_list,delivery_i_list,dd_list              

    def get_hsc(self,controller):
        production_g =self.FM_cbb_pg.get()
        production_i = self.FM_cbb_pi.get()
        demand_g =self.FM_cbb_dg.get()  
        demand_i =self.FM_cbb_di.get()

        # h2p = float(self.FM_entry_p_cost_out_var.get())
        # hef = float(self.FM_entry_p_ef_out_var.get())
        
        if production_g =='' or production_i =='' or demand_g =='' or demand_i == '':
            messagebox.showinfo('Warning','Not completed! Producation or demand information is missing!')
            return        

        if self.FM_entry_e_x_out_var.get() == '' or self.FM_entry_p_cost_out_var.get() == '' or self.FM_entry_p_ef_out_var.get() == '' :
            messagebox.showinfo('Warning','Please provide data for calculation!')
            return
        
        self.current_hsc_dtt = {}
        self.current_hsc = ''
        self.current_hsc_i = [production_i]
        for key in self.FM_cbb_tg:
            if self.FM_cbb_tg[key].get()=='' or self.FM_cbb_ti[key].get()=='' or self.FM_entry_dtt[key].get().strip('km')=='':
                messagebox.showinfo('Warning','Not completed! Terminal infomration is missing!')
                return 
            self.current_hsc_i.append(self.FM_cbb_tg[key].get())
            self.current_hsc = self.current_hsc + self.FM_cbb_tg[key].get() + '_' + self.FM_cbb_ti[key].get() + '_'
            if key != len(self.FM_cbb_tg)-1:
                g_gg_i= self.FM_cbb_tg[key].get()  + '_' + self.FM_cbb_tg[key+1].get() + '_' + self.FM_cbb_ti[key].get()
            else:
                g_gg_i = self.FM_cbb_tg[key].get() + '_' + demand_g + '_' + self.FM_cbb_ti[key].get()
            self.current_hsc_dtt[g_gg_i]=float(self.FM_entry_dtt[key].get().strip('km'))   
        p_i = production_g + '_' + self.FM_cbb_tg[0].get() + '_' +production_i
        self.current_hsc_dtt[p_i]=float(self.FM_entry_p_dtt.get().strip('km'))   
        self.current_hsc = production_g + '_' + production_i + '_' + self.current_hsc + demand_g + '_' + demand_i
        self.current_hsc_i.append(demand_i)      
        return True

    def user_hsc_update(self,controller):
        if self.get_hsc(controller)==None:
            return           
        if self.current_hsc in controller.user_hsc:
            #update distance
            for g_gg_i in self.current_hsc_dtt:
                g,gg,i = g_gg_i.split('_')
                g_gg = g + '_' + gg
                controller.user_dd.loc[g_gg,misc.delivery_mode(i)] = self.current_hsc_dtt[g_gg_i]   
            #calculate and display
            self.hsc_display(controller)        
            # update
            self.refresh_tables(controller)
            self.save_to_csv(controller)
        else:
            self.user_hsc_add(controller) 

    def user_hsc_add(self,controller):
        if self.get_hsc(controller)==None:
            return           
        if self.current_hsc in controller.user_hsc:
            messagebox.showinfo('Warning','HSC exists!')
            return 
        else:
            controller.user_hsc.append(self.current_hsc)

        _,gtii_list,gsi_list,geii_list,delivery_i_list,dd_list = self.break_hsc(controller,self.current_hsc,ind=2)
        # terminal process
        for gtii in gtii_list:#
            if gtii not in controller.user_gtii:
                controller.user_gtii.append(gtii)
            controller.user_gtii_dict[gtii] += 1
        # storage
        for gsi in gsi_list:#   
            if gsi not in controller.user_gsi:
                controller.user_gsi.append(gsi)
            controller.user_gsi_dict[gsi] += 1
        # end 
        for geii in geii_list:#   
            if geii not in controller.user_geii:
                controller.user_geii.append(geii) 
            controller.user_geii_dict[geii] += 1
        # delivery
        for delivery_i in delivery_i_list:
            if delivery_i not in controller.user_delivery_i:
                controller.user_delivery_i.append(delivery_i)
            controller.user_delivery_i_dict[delivery_i] += 1
        # distance
        for g_gg_i in dd_list:
            g,gg,i = g_gg_i.split('_')
            g_gg = g + '_' + gg
            if g_gg not in controller.user_dd.index.tolist():
                new = pd.Series({'pipe':-1,'truck':-1,'ship':-1},name=g_gg)
                controller.user_dd = controller.user_dd.append(new,ignore_index =False )
                controller.user_dd.loc[g_gg,misc.delivery_mode(i)] = self.current_hsc_dtt[g_gg_i]
            else:
                controller.user_dd.loc[g_gg,misc.delivery_mode(i)] = self.current_hsc_dtt[g_gg_i]
            g_gg_im = g_gg + '_' + misc.delivery_mode(i)
            controller.user_dd_ggi_dict[g_gg_im] += 1
        # demand location 
        for geii in geii_list:#   
            gd = geii.split('_')[0]
            controller.user_gd_dict[gd] += 1        
        
        # generate h2ip h2ie
        self.get_h2ip_h2ie(controller)
        #update
        self.update_terminal_storage_etc(controller)
        self.proj_crft_eft_crfe_acfe_crfs(controller)
        #calculate and display
        self.hsc_display(controller)        
        # update
        tree.treeview_show(self.FMHSC_tree,misc.list_to_df(controller.user_hsc,'location_form_location_form'),600,100,None)
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        self.update_pages(controller)

    def user_hsc_delete(self,controller):
        selected = tree.treeview_current_selection(self.FMHSC_tree,value=True)
        selected.reverse()
        for i in selected:
            _,gtii_list,gsi_list,geii_list,delivery_i_list,dd_list = self.break_hsc(controller,i,ind=2)
            # terminal process
            for gtii in gtii_list:#
                controller.user_gtii_dict[gtii] = controller.user_gtii_dict[gtii] - 1
                if controller.user_gtii_dict[gtii] == 0:
                    controller.user_gtii.remove(gtii)                    
            # storage
            for gsi in gsi_list:#   
                controller.user_gsi_dict[gsi] = controller.user_gsi_dict[gsi] - 1
                if controller.user_gsi_dict[gsi] == 0:
                    controller.user_gsi.remove(gsi) 
            # end 
            for geii in geii_list:#   
                controller.user_geii_dict[geii] = controller.user_geii_dict[geii] - 1
                if controller.user_geii_dict[geii] == 0:
                    controller.user_geii.remove(geii) 
            # delivery
            for delivery_i in delivery_i_list:
                controller.user_delivery_i_dict[delivery_i] = controller.user_delivery_i_dict[delivery_i] - 1
                if controller.user_delivery_i_dict[delivery_i] == 0:
                    controller.user_delivery_i.remove(delivery_i) 
            # distance
            for g_gg_i in dd_list:
                g,gg,_i = g_gg_i.split('_')
                g_gg = g + '_' + gg
                g_gg_im = g_gg + '_' + misc.delivery_mode(_i)
                controller.user_dd_ggi_dict[g_gg_im] = controller.user_dd_ggi_dict[g_gg_im] - 1 
                if controller.user_dd_ggi_dict[g_gg_im] == 0:    
                    controller.user_dd.loc[g_gg,misc.delivery_mode(_i)] = -1     
                    if controller.user_dd.loc[g_gg,'ship'] == -1 and controller.user_dd.loc[g_gg,'pipe'] == -1 and controller.user_dd.loc[g_gg,'truck'] ==-1:
                        controller.user_dd = controller.user_dd.drop(g_gg,axis=0)
            # demand location
            for geii in geii_list:#   
                gd = geii.split('_')[0]
                controller.user_gd_dict[gd] = controller.user_gd_dict[gd] - 1
                if controller.user_gd_dict[gd] == 0:
                    controller.user_gd_dict.pop(gd)
                              
            # delete HSC
            controller.user_hsc.remove(i)
        #update
        self.update_terminal_storage_etc(controller)
        self.proj_crft_eft_crfe_acfe_crfs(controller)
        # update
        tree.treeview_show(self.FMHSC_tree,misc.list_to_df(controller.user_hsc,'location_form_location_form'),600,100,None)
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        self.update_pages(controller)

    def user_hsc_clear(self,controller): 
        controller.user_hsc = []
        controller.user_gtii = []
        controller.user_gsi = []
        controller.user_geii = []
        controller.user_delivery_i = []

        controller.user_gtii_dict = defaultdict(int) 
        controller.user_gsi_dict = defaultdict(int) 
        controller.user_geii_dict = defaultdict(int) 
        controller.user_delivery_i_dict = defaultdict(int) 
        controller.user_dd_ggi_dict = defaultdict(int)
        controller.user_dd = controller.user_dd.drop(controller.user_dd.index.tolist(),axis=0)
        controller.user_gd_dict = defaultdict(int) 
        #update
        self.update_terminal_storage_etc(controller)
        self.proj_crft_eft_crfe_acfe_crfs(controller)
        # update
        tree.treeview_show(self.FMHSC_tree,misc.list_to_df(controller.user_hsc,'location_form_location_form'),600,100,None)
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        self.update_pages(controller)
        try: 
            self.figure_h2cost.get_tk_widget().pack_forget()
            self.figure_h2cost2.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  

    def get_h2ip_h2ie(self,controller):
        if self.FM_cbb_pg_var.get() != 0:
            return
        location = self.FM_cbb_pg.get()
        i = self.FM_cbb_pi.get()
        l_i = location+'_'+i

        if l_i not in controller.user_h2ip.index.tolist():
            cost =float(self.FM_entry_p_cost_out_var.get())
            ef = float(self.FM_entry_p_ef_out_var.get())

            l = len(controller.user_t_s) 
            cost_np = cost*np.ones(l)
            ef_np = ef*np.ones(l)

            s1 = pd.Series(cost_np,index=controller.user_t_s,name=l_i) 
            controller.user_h2ip = controller.user_h2ip.append(s1,ignore_index=False)
            s2 = pd.Series(ef_np,index=controller.user_t_s,name=l_i)
            controller.user_h2ie = controller.user_h2ie.append(s2,ignore_index=False)

    def update_terminal_storage_etc(self,controller):
        self.search_default_h2t_tedt(controller)
        self.search_default_h2s_teds(controller)
        self.search_default_delivery(controller)
        self.search_default_h2e_tede(controller)

    def proj_crft_eft_crfe_acfe_crfs(self,controller): 
        self.proj_crft_eft(controller)
        self.proj_crfe_acfe(controller)
        self.proj_crfs(controller)

    def revise_dd(self,controller,row_val,col_val,new_value):
        controller.user_dd.loc[row_val,col_val] = float(new_value)
        controller.user_dd.to_csv(controller.user_dir_transport/'user_dd.csv')
    def revise_h2t_tedt(self,controller,row_val,col_val,new_value):
        controller.user_h2t_tedt.loc[row_val,col_val] = float(new_value)
        controller.user_h2t_tedt.to_csv(controller.user_dir_transport/'user_h2t_tedt.csv')
        self.check_crft_eft(controller,row_val,col_val)

    def revise_h2t_crft(self,controller,row_val,col_val,new_value):
        controller.user_h2t_crft.loc[row_val,col_val] = float(new_value)
        controller.user_h2t_crft.to_csv(controller.user_dir_transport/'user_h2t_crft.csv')
    def revise_h2t_eft(self,controller,row_val,col_val,new_value):
        controller.user_h2t_eft.loc[row_val,col_val] = float(new_value)
        controller.user_h2t_eft.to_csv(controller.user_dir_transport/'user_h2t_eft.csv')

    def revise_h2s_teds(self,controller,row_val,col_val,new_value):
        controller.user_h2s_teds.loc[row_val,col_val] = float(new_value)
        controller.user_h2s_teds.to_csv(controller.user_dir_transport/'user_h2s_teds.csv')
        self.check_crfs(controller,row_val,col_val)

    def revise_h2s_crfs(self,controller,row_val,col_val,new_value):
        controller.user_h2s_crfs.loc[row_val,col_val] = float(new_value)
        controller.user_h2s_crfs.to_csv(controller.user_dir_transport/'user_h2s_crfs.csv')    

    def revise_delivery(self,controller,row_val,col_val,new_value):
        controller.user_delivery.loc[row_val,col_val] = float(new_value)
        controller.user_delivery.to_csv(controller.user_dir_transport/'user_delivery.csv')
    def revise_h2e_tede(self,controller,row_val,col_val,new_value):
        controller.user_h2e_tede.loc[row_val,col_val] = float(new_value)
        controller.user_h2e_tede.to_csv(controller.user_dir_transport/'user_h2e_tede.csv')
        self.check_crfe_acfe(controller,row_val,col_val)

    def revise_h2e_crfe(self,controller,row_val,col_val,new_value):
        controller.user_h2e_crfe.loc[row_val,col_val] = float(new_value)
        controller.user_h2e_crfe.to_csv(controller.user_dir_transport/'user_h2e_crfe.csv')
    def revise_h2e_mcfe(self,controller,row_val,col_val,new_value):
        controller.user_h2e_mcfe.loc[row_val,col_val] = float(new_value)
        controller.user_h2e_mcfe.to_csv(controller.user_dir_transport/'user_h2e_mcfe.csv')
        
    def revise_h2ip(self,controller,row_val,col_val,new_value):
        controller.user_h2ip.loc[row_val,col_val] = float(new_value)
        controller.user_h2ip.to_csv(controller.user_dir_transport/'user_h2ip.csv')
    def revise_h2ie(self,controller,row_val,col_val,new_value):
        controller.user_h2ie.loc[row_val,col_val] = float(new_value)
        controller.user_h2ie.to_csv(controller.user_dir_transport/'user_h2ie.csv')  

    def search_default_dd(self,controller):
        self.cc_list = []
        for production in controller.user_production_locations:
            for demand in controller.user_demand_locations:
                cc = production + '_' + demand
                self.cc_list.append(cc)
        controller.user_dd = misc.search_default(controller.user_dd,self.cc_list,controller.default_dd,['pipe','truck','ship'],[0,0,0],'location_location')      

    def search_default_h2t_tedt(self,controller): 
        controller.user_h2t_tedt = misc.search_default_lf(controller.user_h2t_tedt,controller.user_gtii,controller.default_h2t_tedt,controller.user_pr,0)
        controller.user_h2t_tedt = misc.round_df(controller.user_h2t_tedt,4)
    def search_default_h2s_teds(self,controller):
        controller.user_h2s_teds = misc.search_default_lf(controller.user_h2s_teds,controller.user_gsi,controller.default_h2s_teds,controller.user_pr,0)      
        controller.user_h2s_teds = misc.round_df(controller.user_h2s_teds,4)
    def search_default_delivery(self,controller):
        controller.user_delivery = misc.search_default(controller.user_delivery,controller.user_delivery_i,controller.default_delivery,controller.default_delivery.columns.tolist(),0,'form')      
        controller.user_delivery = misc.round_df(controller.user_delivery,4)
    def search_default_h2e_tede(self,controller):
        controller.user_h2e_tede = misc.search_default_lf(controller.user_h2e_tede,controller.user_geii,controller.default_h2e_tede,controller.user_pr,0)      
        controller.user_h2e_tede = misc.round_df(controller.user_h2e_tede,4)

    def check_crft_eft(self,controller,item,col_val):
        if col_val == 'year':
            self.re_proj_crfp(controller,[item])
            self.re_proj_efp(controller,[item])
        if col_val == '%/year-l-c' or col_val == '%/year-n-c':
            self.re_proj_crft(controller,[item])
        if col_val == '%/year-l-p' or col_val == '%/year-n-p':
            self.re_proj_eft(controller,[item])

    def re_proj_crft(self,controller,item):
        controller.user_h2t_crft = controller.user_h2t_crft.drop(item,axis=0) 
        new_projection_crft = projection.projection2(controller.user_h2t_tedt.loc[item,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
        controller.user_h2t_crft = controller.user_h2t_crft.append(new_projection_crft,ignore_index=False) 
        controller.user_h2t_crft = controller.user_h2t_crft.sort_index(axis=1)
        controller.user_h2t_crft = misc.round_df(controller.user_h2t_crft,2)
        controller.user_h2t_crft.to_csv(controller.user_dir_transport/'user_h2t_crft.csv') 
        self.refresh_tables(controller)

    def re_proj_eft(self,controller,item):
        controller.user_h2t_eft = controller.user_h2t_eft.drop(item,axis=0) 
        new_projection_eft = projection.projection2(controller.user_h2t_tedt.loc[item,['year','%/year-l-p','%/year-n-p']],controller.user_t_s)
        controller.user_h2t_eft = controller.user_h2t_eft.append(new_projection_eft,ignore_index=False) 
        controller.user_h2t_eft = controller.user_h2t_eft.sort_index(axis=1)
        controller.user_h2t_eft = misc.round_df(controller.user_h2t_eft,2)
        controller.user_h2t_eft.to_csv(controller.user_dir_transport/'user_h2t_eft.csv') 
        self.refresh_tables(controller)

    def check_crfe_acfe(self,controller,item,col_val):
        if col_val == 'year':
            self.re_proj_crfe(controller,[item])
            self.re_proj_acfe(controller,[item])
        if col_val == '%/year-l-c' or col_val == '%/year-n-c':
            self.re_proj_crfe(controller,[item])
        if col_val == 'maxcflo' or col_val == 'maxcfup':
            self.re_proj_acfe(controller,[item])

    def re_proj_crfe(self,controller,item):
        controller.user_h2e_crfe = controller.user_h2e_crfe.drop(item,axis=0) 
        new_projection_crfe = projection.projection2(controller.user_h2e_tede.loc[item,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
        controller.user_h2e_crfe = controller.user_h2e_crfe.append(new_projection_crfe,ignore_index=False) 
        controller.user_h2e_crfe = controller.user_h2e_crfe.sort_index(axis=1)
        controller.user_h2e_crfe = misc.round_df(controller.user_h2e_crfe,2)
        controller.user_h2e_crfe.to_csv(controller.user_dir_transport/'user_h2e_crfe.csv') 
        self.refresh_tables(controller)

    def re_proj_acfe(self,controller,item):
        controller.user_h2e_mcfe = controller.user_h2e_mcfe.drop(item,axis=0) 
        new_projection_acfe = projection.projection3(controller.user_h2e_tede.loc[item,['year','maxcflo','maxcfup']],controller.user_t_s)
        controller.user_h2e_mcfe = controller.user_h2e_mcfe.append(new_projection_acfe,ignore_index=False) 
        controller.user_h2e_mcfe = controller.user_h2e_mcfe.sort_index(axis=1)
        controller.user_h2e_mcfe = misc.round_df(controller.user_h2e_mcfe,2)
        controller.user_h2e_mcfe.to_csv(controller.user_dir_transport/'user_h2e_mcfe.csv') 
        self.refresh_tables(controller)

    def check_crfs(self,controller,item,col_val):
        if col_val == 'year':
            self.re_proj_crfs(controller,[item])
        if col_val == '%/year-l-c' or col_val == '%/year-n-c':
            self.re_proj_crfs(controller,[item])

    def re_proj_crfs(self,controller,item):
        controller.user_h2s_crfs = controller.user_h2s_crfs.drop(item,axis=0) 
        new_projection_crfs = projection.projection2(controller.user_h2s_teds.loc[item,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
        controller.user_h2s_crfs = controller.user_h2s_crfs.append(new_projection_crfs,ignore_index=False) 
        controller.user_h2s_crfs = controller.user_h2s_crfs.sort_index(axis=1)
        controller.user_h2s_crfs = misc.round_df(controller.user_h2s_crfs,2)
        controller.user_h2s_crfs.to_csv(controller.user_dir_transport/'user_h2s_crfs.csv') 
        self.refresh_tables(controller)

    def proj_crft_eft(self,controller):
        if controller.user_h2t_crft.empty != True:
            diff = list(set(controller.user_h2t_crft.index.tolist()).difference(set(controller.user_gtii)))
            controller.user_h2t_crft = controller.user_h2t_crft.drop(diff,axis=0) 
            controller.user_h2t_eft = controller.user_h2t_eft.drop(diff,axis=0)  
        new_index = list(set(controller.user_gtii).difference(set(controller.user_h2t_crft.index.tolist())))
        if new_index !=[]:
            new_projection_crft = projection.projection2(controller.user_h2t_tedt.loc[new_index,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
            new_projection_eft = projection.projection2(controller.user_h2t_tedt.loc[new_index,['year','%/year-l-p','%/year-n-p']],controller.user_t_s)
            controller.user_h2t_crft = controller.user_h2t_crft.append(new_projection_crft,ignore_index=False) 
            controller.user_h2t_crft = controller.user_h2t_crft.sort_index(axis=1)
            controller.user_h2t_crft = misc.round_df(controller.user_h2t_crft,2)

            controller.user_h2t_eft = controller.user_h2t_eft.append(new_projection_eft,ignore_index=False)  
            controller.user_h2t_eft = controller.user_h2t_eft.sort_index(axis=1)
            controller.user_h2t_eft = misc.round_df(controller.user_h2t_eft,2)

    def proj_crfe_acfe(self,controller):
        if controller.user_h2e_crfe.empty != True:
            diff = list(set(controller.user_h2e_crfe.index.tolist()).difference(set(controller.user_geii)))
            controller.user_h2e_crfe = controller.user_h2e_crfe.drop(diff,axis=0) 
            controller.user_h2e_mcfe = controller.user_h2e_mcfe.drop(diff,axis=0)  
        new_index = list(set(controller.user_geii).difference(set(controller.user_h2e_crfe.index.tolist())))
        if new_index !=[]:
            new_projection_crfe = projection.projection2(controller.user_h2e_tede.loc[new_index,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
            new_projection_acfe = projection.projection3(controller.user_h2e_tede.loc[new_index,['year','maxcflo','maxcfup']],controller.user_t_s)
            controller.user_h2e_crfe = controller.user_h2e_crfe.append(new_projection_crfe,ignore_index=False) 
            controller.user_h2e_crfe = controller.user_h2e_crfe.sort_index(axis=1)
            controller.user_h2e_crfe = misc.round_df(controller.user_h2e_crfe,2)

            controller.user_h2e_mcfe = controller.user_h2e_mcfe.append(new_projection_acfe,ignore_index=False)  
            controller.user_h2e_mcfe = controller.user_h2e_mcfe.sort_index(axis=1)
            controller.user_h2e_mcfe = misc.round_df(controller.user_h2e_mcfe,2)

    def proj_crfs(self,controller):
        if controller.user_h2s_crfs.empty != True:
            diff = list(set(controller.user_h2s_crfs.index.tolist()).difference(set(controller.user_gsi)))
            controller.user_h2s_crfs = controller.user_h2s_crfs.drop(diff,axis=0) 
        new_index = list(set(controller.user_gsi).difference(set(controller.user_h2s_crfs.index.tolist())))
        if new_index !=[]:
            new_projection_crfs = projection.projection2(controller.user_h2s_teds.loc[new_index,['year','%/year-l-c','%/year-n-c']],controller.user_t_s)
            controller.user_h2s_crfs = controller.user_h2s_crfs.append(new_projection_crfs,ignore_index=False) 
            controller.user_h2s_crfs = controller.user_h2s_crfs.sort_index(axis=1)
            controller.user_h2s_crfs = misc.round_df(controller.user_h2s_crfs,2)

        controller.user_h2s_crfs = misc.round_df(controller.user_h2s_crfs,2)

    def import_file_dd(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_dd.csv')
        controller.user_dd = df if b == True else controller.user_dd
        tree.treeview_show(self.FDD_tree,controller.user_dd,300,100)
    def import_file_tedt(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2t_tedt.csv')
        controller.user_h2t_tedt = df if b == True else controller.user_h2t_tedt
        tree.treeview_show(self.FTEDT_tree,controller.user_h2t_tedt,250,100)
    def import_file_teds(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2s_teds.csv')
        controller.user_h2s_teds= df if b == True else controller.user_h2s_teds
        tree.treeview_show(self.FTEDS_tree,controller.user_h2s_teds,150,100)
    def import_file_delivery(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_delivery.csv')
        controller.user_delivery= df if b == True else controller.user_delivery
        tree.treeview_show(self.FD_tree,controller.user_delivery,100,100)
    def import_file_tede(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2e_tede.csv')
        controller.user_h2e_tede = df if b == True else controller.user_h2e_tede
        tree.treeview_show(self.FTEDE_tree,controller.user_h2e_tede,250,100)

    def import_file_crft(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2t_crft.csv')
        controller.user_h2t_crft = df if b == True else controller.user_h2t_crft
        tree.treeview_show(self.FCRFT_tree,controller.user_h2t_crft,250,100)
    def import_file_eft(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2t_eft.csv')
        controller.user_h2t_eft = df if b == True else controller.user_h2t_eft
        tree.treeview_show(self.FEFT_tree,controller.user_h2t_eft,250,100)
    def import_file_crfs(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2s_crfs.csv')
        controller.user_h2s_crfs= df if b == True else controller.user_h2s_crfs
        tree.treeview_show(self.FCRFS_tree,controller.user_h2s_crfs,150,100)
    def import_file_crfe(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2e_crfe.csv')
        controller.user_h2e_crfe = df if b == True else controller.user_h2e_crfe
        tree.treeview_show(self.FCRFE_tree,controller.user_h2e_crfe,250,100)
    def import_file_mcfe(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2e_mcfe.csv')
        controller.user_h2e_mcfe = df if b == True else controller.user_h2e_mcfe
        tree.treeview_show(self.FMCFE_tree,controller.user_h2e_mcfe,250,100)

    def import_file_h2ip(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2ip.csv')
        controller.user_h2ip = df if b == True else controller.user_h2ip
        tree.treeview_show(self.FH2IP_tree,controller.user_h2ip,200,100)        
    def import_file_h2ie(self,controller): 
        b,df = misc.import_file(controller.user_dir_transport,'user_h2ie.csv')
        controller.user_h2ie = df if b == True else controller.user_h2ie
        tree.treeview_show(self.FH2IE_tree,controller.user_h2ie,200,100)   

    def refresh_tables(self,controller,selected=None):
        if selected ==None:
            selected_gtii = None
            selected_gsi = None
            selected_geii = None
            selected_delivery_i = None
            selected_dd = None
        else:
            selected_gtii = []
            selected_gsi = []
            selected_geii = []
            selected_delivery_i = []
            selected_dd = []
            for i in selected:
                _,gtii_list,gsi_list,geii_list,delivery_i_list,dd_list = self.break_hsc(controller,i,ind=2)
                
                selected_gtii.extend(gtii_list)
                selected_gsi.extend(gsi_list)  
                selected_geii.extend(geii_list)        
                selected_delivery_i.extend(delivery_i_list)  
                for k in dd_list:
                    g,gg,_ = k.split('_')
                    g_gg = g + '_' + gg
                    selected_dd.append(g_gg)
            selected_gtii = list(set(selected_gtii))
            selected_gsi = list(set(selected_gsi))
            selected_geii = list(set(selected_geii))
            selected_delivery_i = list(set(selected_delivery_i))
            selected_dd = list(set(selected_dd))
        
        tree.treeview_show(self.FTEDT_tree,controller.user_h2t_tedt,250,100,selected_gtii)        
        tree.treeview_show(self.FTEDS_tree,controller.user_h2s_teds,150,100,selected_gsi)
        tree.treeview_show(self.FD_tree,controller.user_delivery,100,100,selected_delivery_i)
        tree.treeview_show(self.FTEDE_tree,controller.user_h2e_tede,250,100,selected_geii)      
        tree.treeview_show(self.FDD_tree,controller.user_dd,300,100,selected_dd)
        
        tree.treeview_show(self.FCRFT_tree,controller.user_h2t_crft,250,100,None)    
        tree.treeview_show(self.FEFT_tree,controller.user_h2t_eft,250,100,None)        
        tree.treeview_show(self.FCRFS_tree,controller.user_h2s_crfs,150,100,None)
        tree.treeview_show(self.FCRFE_tree,controller.user_h2e_crfe,250,100,None)      
        tree.treeview_show(self.FMCFE_tree,controller.user_h2e_mcfe,250,100,None) 

        tree.treeview_show(self.FH2IP_tree,controller.user_h2ip,200,100)  
        tree.treeview_show(self.FH2IE_tree,controller.user_h2ie,200,100) 

        tree.treeview_show(self.FC_tree,controller.user_hsc_cost,500,100,selected)
                

    def save_to_csv(self,controller):
        pd.DataFrame(controller.user_gtii_dict,index=[0]).to_csv(controller.user_dir_transport/'user_h2t_tedt_dict.csv')
        pd.DataFrame(controller.user_geii_dict,index=[0]).to_csv(controller.user_dir_transport/'user_h2e_tede_dict.csv')
        pd.DataFrame(controller.user_gsi_dict,index=[0]).to_csv(controller.user_dir_transport/'user_h2s_teds_dict.csv')
        pd.DataFrame(controller.user_delivery_i_dict,index=[0]).to_csv(controller.user_dir_transport/'user_delivery_dict.csv')
        pd.DataFrame(controller.user_dd_ggi_dict,index=[0]).to_csv(controller.user_dir_transport/'user_dd_dict.csv')
        pd.DataFrame(controller.user_gd_dict,index=[0]).to_csv(controller.user_dir_transport/'user_h2e_location_dict.csv')

        controller.user_h2t_tedt.to_csv(controller.user_dir_transport/'user_h2t_tedt.csv')
        controller.user_h2s_teds.to_csv(controller.user_dir_transport/'user_h2s_teds.csv')
        controller.user_delivery.to_csv(controller.user_dir_transport/'user_delivery.csv')        
        controller.user_h2e_tede.to_csv(controller.user_dir_transport/'user_h2e_tede.csv')                
        controller.user_dd.to_csv(controller.user_dir_transport/'user_dd.csv')

        controller.user_h2t_crft.to_csv(controller.user_dir_transport/'user_h2t_crft.csv')
        controller.user_h2t_eft.to_csv(controller.user_dir_transport/'user_h2t_eft.csv')
        controller.user_h2s_crfs.to_csv(controller.user_dir_transport/'user_h2s_crfs.csv')      
        controller.user_h2e_crfe.to_csv(controller.user_dir_transport/'user_h2e_crfe.csv')  
        controller.user_h2e_mcfe.to_csv(controller.user_dir_transport/'user_h2e_mcfe.csv')  

        controller.user_h2ip.to_csv(controller.user_dir_transport/'user_h2ip.csv')  
        controller.user_h2ie.to_csv(controller.user_dir_transport/'user_h2ie.csv')  

        misc.list_to_df(controller.user_hsc,'location_form_location_form').to_csv(controller.user_dir_transport/'user_hsc.csv')
        controller.user_hsc_cost.to_csv(controller.user_dir_transport/'user_hsc_cost.csv')  


    def update_pages(self,controller): #update information to other pages
        # this step is completed or not?       
        i = 1
        for d in controller.user_demand_locations:
            if d not in controller.user_gd_dict:
                i = i*0
        if i == 1 and controller.user_hsc != [] and 3 not in controller.steps_done:
            controller.steps_done.append(3)
        if (i == 0 or controller.user_hsc == []) and 3 in controller.steps_done:
            controller.steps_done.remove(3)        
        controller.update_steps_done() 
        

"""
Optimization frame as Class
"""

class Optimization(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')        

        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self, width, parent.winfo_width(), 2100, parent.winfo_height()-10)
        
        #frame main
        self.frame_main= ttk.LabelFrame(self.scrollable_frame, text='Main',style='SgEC.TLabelframe')
        self.frame_main.place(x=20,y=10,anchor="nw",width=1220, height =400)

        self.FM_label_case = ttk.Label(self.frame_main,text='Case Name',style='SgEC2.TLabel')    
        self.FM_label_case.place(x=10,y=5,anchor="nw")   
        self.FM_var_case = tk.StringVar()
        self.FM_var_case.set('#1')
        self.FM_entry_case = ttk.Entry(self.frame_main,textvariable=self.FM_var_case,font=self.c_style.f3)    
        self.FM_entry_case.place(x=140,y=5,anchor="nw",width=80) 
   
        self.FM_label_time = ttk.Label(self.frame_main,text='Time, hours:',style='SgEC2.TLabel')    
        self.FM_label_time.place(x=10,y=45,anchor="nw")         
        self.FM_var_time= tk.StringVar()
        self.FM_var_time.set('8')
        self.FM_entry_time = ttk.Entry(self.frame_main,textvariable=self.FM_var_time,font=self.c_style.f3)    
        self.FM_entry_time.place(x=140,y=45,anchor="nw",width=80)   

        self.FM_label_point = ttk.Label(self.frame_main,text='Pareto-Points',style='SgEC2.TLabel')    
        self.FM_label_point.place(x=10,y=85,anchor="nw")         
        self.FM_var_point= tk.StringVar()
        self.FM_var_point.set('3')
        self.FM_entry_point = ttk.Entry(self.frame_main,textvariable=self.FM_var_point,font=self.c_style.f3)    
        self.FM_entry_point.place(x=140,y=85,anchor="nw",width=80)   

        self.FM_var_co2n = tk.IntVar()
        self.FM_var_co2n.set(0)
        self.FM_cb_co2n = ttk.Checkbutton(self.frame_main, text='Zero-Carbon', variable=self.FM_var_co2n,onvalue=1,offvalue=0,style='SgEC.TCheckbutton',command = lambda:self.co2n_selected(controller))  
        self.FM_cb_co2n.place(x=10, y=125,anchor="nw")   

        self.FM_label_gap = ttk.Label(self.frame_main,text='Relative Gap',style='SgEC2.TLabel')    
        self.FM_label_gap.place(x=10,y=165,anchor="nw")         
        self.FM_var_gap = tk.StringVar()
        self.FM_var_gap.set('0.002')
        self.FM_entry_gap = ttk.Entry(self.frame_main,textvariable=self.FM_var_gap,font=self.c_style.f3)    
        self.FM_entry_gap.place(x=140,y=165,anchor="nw",width=80)   

        self.FM_FS_button1=ttk.Button(self.frame_main, text='Cost',style='SgEC1.TButton',command= lambda:self.run_model(controller,1))
        self.FM_FS_button1.place(x=250,y=5,anchor="nw",width=140)        
        self.FM_FS_button2=ttk.Button(self.frame_main, text='Emissions',style='SgEC1.TButton',command= lambda:self.run_model(controller,2))
        self.FM_FS_button2.place(x=250,y=45,anchor="nw",width=140)       
        self.FM_FS_button3=ttk.Button(self.frame_main, text='Multi-Obj',style='SgEC1.TButton',command= lambda:self.run_model(controller,3))
        self.FM_FS_button3.place(x=250,y=85,anchor="nw",width=140)

        self.FM_label_TC = ttk.Label(self.frame_main,text='Total Cost (TC), M$',style='SgEC2.TLabel')    
        self.FM_label_TC.place(x=10,y=205,anchor="nw")         
        self.FM_var_TC = tk.StringVar()
        self.FM_entry_TC = ttk.Entry(self.frame_main,textvariable=self.FM_var_TC,font=self.c_style.f3)    
        self.FM_entry_TC.place(x=250,y=205,anchor="nw",width=140)     
        self.FM_label_TCO2 = ttk.Label(self.frame_main,text='Total Emissions (TCO2), Mt',style='SgEC2.TLabel')    
        self.FM_label_TCO2.place(x=10,y=245,anchor="nw")         
        self.FM_var_TCO2 = tk.StringVar()
        self.FM_entry_TCO2 = ttk.Entry(self.frame_main,textvariable=self.FM_var_TCO2,font=self.c_style.f3)    
        self.FM_entry_TCO2.place(x=250,y=245,anchor="nw",width=140)       

        self.FM_frame_case = misc.FrameTreeButton(self.frame_main,width=600,height=300,text='Case Result',
        fun_1_n='Save',fun_1=lambda:self.save_case(controller),fun_2_n='Delete',fun_2=lambda:self.delete_case(controller)) 
        self.FM_frame_case.place(x=600,y=10,anchor="nw") 
        self.FMFC_tree = self.FM_frame_case.tree
        self.FMFC_tree.bind('<<TreeviewSelect>>',lambda event:self.FMFC_tree_selected(controller))    
        
        self.display_option = tk.IntVar()
        self.display_option.set(2)
        self.FM_rb_1 = ttk.Radiobutton(self.frame_main, text='Selected', variable=self.display_option,value=1,style='SgEC.TCheckbutton')
        self.FM_rb_1.place(x=800,y=5,anchor="nw") 
        self.FM_rb_3 = ttk.Radiobutton(self.frame_main, text='Display All', variable=self.display_option,value=2,style='SgEC.TCheckbutton')
        self.FM_rb_3.place(x=900,y=5,anchor="nw") 
        self.FM_rb_3.bind('<Button-1>', lambda event:self.refresh_tables(controller,selected=None))   

        self.FM_button_add_frame = ttk.Button(self.frame_main,text='Add Table',style='SgEC3.TButton',command=lambda:self.res_frame_add(controller))   
        self.FM_button_add_frame.place(x=600,y=330,anchor="nw",width=120) 
        self.FM_button_delete_frame = ttk.Button(self.frame_main,text='Delete Table',style='SgEC3.TButton',command=lambda:self.res_frame_delete(controller))   
        self.FM_button_delete_frame.place(x=740,y=330,anchor="nw",width=120) 
        self.FM_button_clear_frame = ttk.Button(self.frame_main,text='Delete All',style='SgEC3.TButton',command=lambda:self.res_frame_clear(controller))   
        self.FM_button_clear_frame.place(x=880,y=330,anchor="nw",width=120) 

        self.load_res_dict(controller)
        self.res_terms = list(self.res_dict.keys())

        self.res_frame = {}
        self.res_frame_tree = {}
        self.res_frame_box = {}
        self.res_frame_df = {}
        self.res_canvas = {}
        self.res_canvas_attached = {}

        self.loading_from_project(controller)

    def loading_from_project(self,controller):
        #update
        tree.treeview_show(self.FMFC_tree,controller.user_result,100,100,None)
        self.refresh_tables(controller)
        self.update_pages(controller)

    def load_res_dict(self,controller):
        self.res_dict ={'H2 cost at outlet of production, $/kg':controller.user_result_cgp,
        'H2 cost at inlet of terminal, $/kg':controller.user_result_cgta,
        'H2 cost at outlet of terminal, $/kg':controller.user_result_cgtb,
        'Delivered H2 cost at end user, $/kg':controller.user_result_cgu,

        'Emissions at outlet of production, kg CO2/kg H2':controller.user_result_c2gp,
        'Emissions at inlet of terminal, kg CO2/kg H2':controller.user_result_c2gta,
        'Emissions at outlet of terminal, kg CO2/kg H2':controller.user_result_c2gtb,
        'Emissions at end user, kg CO2/kg H2':controller.user_result_c2gu,
        
        'Total producation capacity, TPD':controller.user_result_prt,
        'New production capacity, TPD':controller.user_result_prn,

        'Total CO2 delivery amount, TPD':controller.user_result_crt,
        'Total investment by location , M$':controller.user_result_invt,
        'Total investment by country, M$':controller.user_result_invtc,

        'Terminal-to-terminal delivery, TPD':controller.user_result_dtt,
        'Terminal-to-demand delivery, TPD':controller.user_result_dtd,

        }
        self.res_dict_index ={'H2 cost at outlet of production, $/kg':3,
        'H2 cost at inlet of terminal, $/kg':3,
        'H2 cost at outlet of terminal, $/kg':3,
        'Delivered H2 cost at end user, $/kg':3,

        'Emissions at outlet of production, kg CO2/kg H2':3,
        'Emissions at inlet of terminal, kg CO2/kg H2':3,
        'Emissions at outlet of terminal, kg CO2/kg H2':3,
        'Emissions at end user, kg CO2/kg H2':3,
        
        'Total producation capacity, TPD':5,
        'New production capacity, TPD':5,

        'Total CO2 delivery amount, TPD':2,
        'Total investment by location , M$':2,
        'Total investment by country, M$':2,

        'Terminal-to-terminal delivery, TPD':4,
        'Terminal-to-demand delivery, TPD':5,
        }

    def res_frame_add(self,controller):
        key = len(self.res_frame)
        self.res_canvas[key]=tk.Canvas(self.scrollable_frame)
        self.res_canvas[key].place(x=640,y=420+key*430,anchor="nw",width=600, height =400)
        self.res_frame[key]= misc.FrameTreeButton(self.scrollable_frame,width=600, height=400, text='',
        fun_2_n='Plot',fun_2=lambda :self.h2_curve(controller,key),
        box_val=self.res_terms)
        self.res_frame[key].place(x=20,y=420+key*430,anchor="nw") 
        self.res_frame_tree[key]=self.res_frame[key].tree 
        self.res_frame_box[key]=self.res_frame[key].box
        self.res_frame_box[key].bind("<<ComboboxSelected>>",lambda event:self.res_frame_combobox(controller,key))
        self.res_frame_df[key]= ''
        self.res_canvas_attached[key] = ''

    def res_frame_delete(self,controller,key=None):
        if key == None: # Delete last one
            if len(self.res_frame) == 0:
                return
            else:
                key = len(self.res_frame) - 1

        self.res_frame[key].destroy()
        self.res_canvas[key].destroy()

        del self.res_frame[key]
        del self.res_frame_tree[key]
        del self.res_frame_box[key]
        del self.res_frame_df[key]
        del self.res_canvas[key]
        del self.res_canvas_attached[key]

    def res_frame_clear(self,controller):
        keys = list(self.res_frame.keys())
        keys.reverse()
        for key in keys:
            self.res_frame_delete(controller,key=key)

    def res_frame_combobox(self,controller,key):
        if self.res_frame_box[key].get() =='':
            return
        self.res_frame_df[key] = self.res_dict[self.res_frame_box[key].get()]
        tree.treeview_show(self.res_frame_tree[key],self.res_frame_df[key],50,100)    
        self.h2_curve(controller,key)

    def FMFC_tree_selected(self,controller):
        if self.display_option.get()==2:
            pass
        else:
            self.refresh_tables(controller,selected=tree.treeview_current_selection(self.FMFC_tree,value=True))

    def co2n_selected(self,controller):
        if self.FM_var_co2n.get() == 1:
            a = messagebox.askyesnocancel('Warning','Negative Emissions Technologies Included?') 
            if a == False:
                self.FM_var_co2n.set(0)
            elif a == True:
                pass
            else: #a == None
                self.FM_var_co2n.set(0)

    def run_model(self,controller,model=1):
        if 0 not in controller.steps_done or 1 not in controller.steps_done or 2 not in controller.steps_done or 3 not in controller.steps_done:
            messagebox.showinfo('Warning','Not completed yet!')
            return
        if self.FM_var_case.get()== '':
            messagebox.showinfo('Warning','Case Name is empty!')
            return
        else:
            if self.FM_var_case.get() in controller.user_case:
                a = messagebox.askyesnocancel('Warning','Case exits, re-run?') 
                if a == True:
                    pass
                else:
                    return                          
        
        controller.co2n = self.FM_var_co2n.get()
        controller.wmtr = int(model)
        controller.papo = 0   
        if model == 3:
            try:
                controller.papo = int(self.FM_var_point.get())
            except ValueError:
                messagebox.showinfo('Warning','ValueError for "Pareto-Points"')
                return
            if controller.papo < 3:
                messagebox.showinfo('Warning','At least 3 "Pareto-Points"')
                return 
        try:
            controller.time = int(self.FM_var_time.get())*3600 # in seconds
        except ValueError:
            messagebox.showinfo('Warning','ValueError for "Time"')
            return  
        try:
            controller.gap = float(self.FM_var_gap.get()) # 
        except ValueError:
            messagebox.showinfo('Warning','ValueError for "Gap"')
            return  

        self.current_case_dir = controller.user_dir_optimization / str(self.FM_var_case.get())
        try:
            os.mkdir(docs_dir_user)
        except FileExistsError:
            pass

        filename = "H2SC.gms" 
        
        self.creat_gdx(controller)
        gamspy.copy_file(self.current_case_dir,filename)
        self.db = gamspy.run_gams(self.current_case_dir,filename,controller)

        self.load_result(controller,model)

        self.FM_var_case.set('')

        self.update_pages(controller)

    def creat_gdx(self,controller):
        gamspy.export_gdx(controller,dir=self.current_case_dir)
        gamspy.export_gdx(controller,dir=self.current_case_dir,category='Basic')
        gamspy.export_gdx(controller,dir=self.current_case_dir,category='H2P')
        gamspy.export_gdx(controller,dir=self.current_case_dir,category='H2DE')
        gamspy.export_gdx(controller,dir=self.current_case_dir,category='H2TH2S')
        gamspy.export_gdx(controller,dir=self.current_case_dir,category='M')

    def load_result(self,controller,model):
        if model !=3:
            [TC,TCO2] = gamspy.read_result_single(self.db,['TC','TCO2'])

            [cgp,cgta, cgtb, cgu]= gamspy.read_result(self.db,name=['cgp','cgta','cgtb','cgu'],prefix=self.FM_var_case.get(),axis_name=['case','location','form'])
                
            [c2gp,c2gta,c2gtb,c2gu] = gamspy.read_result(self.db,name=['c2gp','c2gta','c2gtb','c2gu'],prefix=self.FM_var_case.get(),axis_name=['case','location','form'])
            [prt,prn] = gamspy.read_result(self.db,name=['nzprt','nzprn'],prefix=self.FM_var_case.get(),axis_name=['case','location','production','energy','form'])
            [crt,invt] = gamspy.read_result(self.db,name=['nzcrt','nzinvt'],prefix=self.FM_var_case.get(),axis_name=['case','location'])
            
            [dtt] = gamspy.read_result(self.db,name=['nzdtt'],prefix=self.FM_var_case.get(),axis_name=['case','location','location2','form'])
            [dtd] = gamspy.read_result(self.db,name=['nzdtd'],prefix=self.FM_var_case.get(),axis_name=['case','location','location2','form','form2'])
            
            [invtc] = gamspy.read_result_variable(self.db,name=['INVTC'],prefix=self.FM_var_case.get(),axis_name=['case','country'])

            self.FM_var_TC.set(round(TC,1))
            self.FM_var_TCO2.set(round(TCO2,1))

            new_df = pd.DataFrame({'case':[self.FM_var_case.get()],'TC':[TC],'TCO2':[TCO2]})
            new_df.set_index('case',inplace=True)
            controller.user_result = self.add_result(controller.user_result,new_df)

            controller.user_result_cgp = self.add_result(controller.user_result_cgp,cgp)
            controller.user_result_cgta = self.add_result(controller.user_result_cgta,cgta)
            controller.user_result_cgtb = self.add_result(controller.user_result_cgtb,cgtb)
            controller.user_result_cgu = self.add_result(controller.user_result_cgu,cgu)

            controller.user_result_c2gp = self.add_result(controller.user_result_c2gp,c2gp)
            controller.user_result_c2gta = self.add_result(controller.user_result_c2gta,c2gta)
            controller.user_result_c2gtb = self.add_result(controller.user_result_c2gtb,c2gtb)
            controller.user_result_c2gu = self.add_result(controller.user_result_c2gu,c2gu)

            controller.user_result_prt = self.add_result(controller.user_result_prt,prt)
            controller.user_result_prn = self.add_result(controller.user_result_prn,prn)

            controller.user_result_crt = self.add_result(controller.user_result_crt,crt)
            controller.user_result_invt = self.add_result(controller.user_result_invt,invt)
            controller.user_result_invtc = self.add_result(controller.user_result_invtc,invtc)

            controller.user_result_dtt = self.add_result(controller.user_result_dtt,dtt)
            controller.user_result_dtd = self.add_result(controller.user_result_dtd,dtd)

            #update
            self.load_res_dict(controller)
            for key in self.res_frame:
                self.res_frame_combobox(controller,key=key)

        if model ==3:
            self.FM_var_TC.set('DONE')
            self.FM_var_TCO2.set('DONE')

            [mo_result_tc,mo_result_tco2] = gamspy.read_result_parameter(self.db,['pttc','pttco2'])
        
            case_id = [self.FM_var_case.get() + '-' + str(k) for k in mo_result_tc]
            mo_tc = [round(mo_result_tc[k],1) for k in mo_result_tc]
            mo_tco2 = [round(mo_result_tco2[k],1) for k in mo_result_tco2]
            new_df = pd.DataFrame({'case':case_id,'TC':mo_tc,'TCO2':mo_tco2})
            new_df.set_index('case',inplace=True)
            controller.user_result = self.add_result(controller.user_result,new_df)

        tree.treeview_show(self.FMFC_tree,controller.user_result,50,100,None)   
        self.refresh_tables(controller)
        self.save_to_csv(controller)

        controller.user_case.append(str(self.FM_var_case.get()))

    def add_result(self,old_df,new_df):
        inter = list(set(old_df.index.tolist()).intersection(set(new_df.index.tolist())))      
        old_df = old_df.drop(inter,axis=0)
        old_df = old_df.append(new_df,ignore_index=False)  
        old_df = misc.round_df(old_df,2)
        return old_df

    def drop_result(self,controller,selected):
        controller.user_result = controller.user_result.drop(selected)

        controller.user_result_cgp = self.get_case_result(controller.user_result_cgp,selected,ind=2)
        controller.user_result_cgta = self.get_case_result(controller.user_result_cgta,selected,ind=2)
        controller.user_result_cgtb = self.get_case_result(controller.user_result_cgtb,selected,ind=2)
        controller.user_result_cgu = self.get_case_result(controller.user_result_cgu,selected,ind=2)
        controller.user_result_c2gp = self.get_case_result(controller.user_result_c2gp,selected,ind=2)
        controller.user_result_c2gta = self.get_case_result(controller.user_result_c2gta,selected,ind=2)
        controller.user_result_c2gtb = self.get_case_result(controller.user_result_c2gtb,selected,ind=2)
        controller.user_result_c2gu = self.get_case_result(controller.user_result_c2gu,selected,ind=2)

        controller.user_result_prt = self.get_case_result(controller.user_result_prt,selected,ind=2)
        controller.user_result_prn = self.get_case_result(controller.user_result_prn,selected,ind=2)

        controller.user_result_crt = self.get_case_result(controller.user_result_crt,selected,ind=2)
        controller.user_result_invt = self.get_case_result(controller.user_result_invt,selected,ind=2)
        controller.user_result_invtc = self.get_case_result(controller.user_result_invtc,selected,ind=2)

        controller.user_result_dtt = self.get_case_result(controller.user_result_dtt,selected,ind=2)
        controller.user_result_dtd = self.get_case_result(controller.user_result_dtd,selected,ind=2)

    def delete_case(self,controller):
        selected=tree.treeview_current_selection(self.FMFC_tree,value=True)
        if selected == []:
            messagebox.showinfo('Warning','Please select one!')
            return
        
        self.drop_result(controller,selected)

        self.load_res_dict(controller)
        for key in self.res_frame:
            self.res_frame_combobox(controller,key=key)
        tree.treeview_show(self.FMFC_tree,controller.user_result,100,100,None)   
        self.refresh_tables(controller)
        self.save_to_csv(controller)
        
        self.update_pages(controller)

        # delete case dir
        for i in selected:
            controller.user_case.remove(i)
            print(controller.user_dir_optimization / str(i))
            misc.remove_all_file(controller.user_dir_optimization / str(i))
            
    def save_case(self,controller):
        """
        Pack all file in optimization case study path as ZIP file
        """
        selected=tree.treeview_current_selection(self.FMFC_tree,value=True)
        if selected == []:
            messagebox.showinfo('Warning','Please select one!')
            return
        _dir = controller.user_dir_optimization / str(selected[0])
        filename = tk.filedialog.asksaveasfilename(title='Save Current Case Study', initialfile=selected[0],filetypes=[('ZIP','.zip'),('TAR','.tar'),('TAR.GZ','.tar.gz')], defaultextension='*.zip' ) #,initialdir=initialdir, initialfile=initialfile, 
        if filename != '':
            misc.pack(_dir,filename) 

    def get_case_result(self,df,selected,ind=1):
        selected_item = []
        for i in selected:
            for k in df.index.tolist():
                if i in k:
                    selected_item.append(k)
        if ind ==1:
            return selected_item
        else:
            df = df.drop(selected_item)
            return df

    def refresh_tables(self,controller,selected=None):
        if len(self.res_frame) ==0:
            return
                
        if selected != None:
            for key in self.res_frame:
                selected_item = self.get_case_result(self.res_frame_df[key],selected)
                tree.treeview_show(self.res_frame_tree[key],self.res_frame_df[key],50,100,selected_item) 
        else:
            for key in self.res_frame:
                tree.treeview_show(self.res_frame_tree[key],self.res_frame_df[key],50,100)

    def save_to_csv(self,controller):  # csv files are save in the main directory, while gams and gdx are in the current_case_dir
        controller.user_result.to_csv(controller.user_dir_optimization/'user_result.csv')  

        controller.user_result_cgp.to_csv(controller.user_dir_optimization/'user_result_cgp.csv')  
        controller.user_result_cgta.to_csv(controller.user_dir_optimization/'user_result_cgta.csv')  
        controller.user_result_cgtb.to_csv(controller.user_dir_optimization/'user_result_cgtb.csv')  
        controller.user_result_cgu.to_csv(controller.user_dir_optimization/'user_result_cgu.csv')  

        controller.user_result_c2gp.to_csv(controller.user_dir_optimization/'user_result_c2gp.csv')  
        controller.user_result_c2gta.to_csv(controller.user_dir_optimization/'user_result_c2gta.csv')  
        controller.user_result_c2gtb.to_csv(controller.user_dir_optimization/'user_result_c2gtb.csv')  
        controller.user_result_c2gu.to_csv(controller.user_dir_optimization/'user_result_c2gu.csv')  

        controller.user_result_prt.to_csv(controller.user_dir_optimization/'user_result_prt.csv')  
        controller.user_result_prn.to_csv(controller.user_dir_optimization/'user_result_prn.csv')  

        controller.user_result_crt.to_csv(controller.user_dir_optimization/'user_result_crt.csv')  
        controller.user_result_invt.to_csv(controller.user_dir_optimization/'user_result_invt.csv')  
        controller.user_result_invtc.to_csv(controller.user_dir_optimization/'user_result_invtc.csv')  


        controller.user_result_dtt.to_csv(controller.user_dir_optimization/'user_result_dtt.csv')  
        controller.user_result_dtd.to_csv(controller.user_dir_optimization/'user_result_dtd.csv')  

    def h2_curve(self,controller,key):
        try: 
            self.res_canvas_attached[key].get_tk_widget().pack_forget()
        except AttributeError: 
            pass
        except KeyError:
            pass
        if len(self.res_frame_df[key].index.tolist()) == 0:
            return
        else:
            index_n = len(self.res_frame_df[key].index.tolist()[0])

        selected = tree.treeview_current_selection(self.res_frame_tree[key],value=True,index=index_n)
        if selected !=[]:
            sub_data = self.res_frame_df[key].loc[selected].sort_index(axis=1)
        else:
            return 
            sub_data = self.res_frame_df[key].sort_index(axis=1)
        print
        if sub_data.size == 0:
            return
        # title = self.res_frame_box[key].get()
        # ylabel = self.res_frame_box[key].get().split(',')[1]
        
        ylabel = self.res_frame_box[key].get()
        if len(ylabel)>=40:
            y1 = ylabel.split(',')[0]
            y2 = ylabel.split(',')[1]
            ylabel = y1 + '\n' + y2

        fig= result_figure.curve_year([sub_data],xlabel='Year',ylabel=ylabel)#,title=[title]
        self.res_canvas_attached[key]=FigureCanvasTkAgg(fig,self.res_canvas[key])
        self.res_canvas_attached[key].draw()
        self.res_canvas_attached[key].get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)    
        # toolbar=NavigationToolbar2Tk(self.res_canvas_attached[key],canvas)   
        # toolbar.update()
        self.res_canvas_attached[key]._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=1)
        self.res_canvas_attached[key].get_tk_widget().bind('<Button-1>', lambda event:misc.save_fig(event,fig,controller.user_dir,'Cost.png'))

    def update_pages(self,controller): #update information to other pages
        # this step is completed or not?       
        if controller.user_result.empty != True and 4 not in controller.steps_done:
            controller.steps_done.append(4)
        if controller.user_result.empty == True and 4 in controller.steps_done:
            controller.steps_done.remove(4)        
        controller.update_steps_done() 

if __name__ == "__main__":        
    app = AppGUI('User','User')
    app.mainloop()