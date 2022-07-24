# -*- coding: utf-8 -*-
"""
Toplevel of Tool GUI and Frames 
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import scrolledtext
from tkinter import messagebox
import math
import re
import os
import pathlib
import sys
# Third part
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg,NavigationToolbar2Tk
from gams import *

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import tree
from core import piecewise
from core import electrolysis as we
from core import custom
# from core import projection
from core import miscellaneous as misc
from core import transport
from core import transport_figure

docs_dir = BASE_DIR/"docs"
docs_dir_figure = docs_dir/"figure"
docs_dir_default = docs_dir/"default"  
docs_dir_default_production = docs_dir_default/"h2_production"
docs_dir_default_transport = docs_dir_default/"h2_transport"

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

class AppGUI_tool(tk.Tk,tk.Toplevel):
        
    def __init__(self, controller=None):  
        if __name__ == "__main__":  
            tk.Tk.__init__(self, controller)
        else:    
            tk.Toplevel.__init__(self,controller)
        self.w, self.h = self.winfo_screenwidth(),self.winfo_screenheight() # self.w, self.h = tk.Tk.maxsize(self)
        self.geometry("{}x{}".format(self.w,self.h))# self.geometry("1280x800+100+0") #1920x1080
        self.update()
        self.title('HEART')   #u'H\u2082ERO'
        self.config(bg='white')
        self.state('zoomed')    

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
        controller.tool_root_exit = 0
        self.destroy()

    def create_title_label(self):
        self.l_title = ttk.Label(self,text='HEART',style='SgEC1.TLabel')      # u'H\u2082ERO' 
        self.l_title.place(x=10,y=20,anchor="w")      
        # self.logo_image_file = tk.PhotoImage(file=docs_dir_figure / 'Logo.png') 
        # self.logo = ttk.Label(self,image=self.logo_image_file)  #, bd=0height=40,width=280,bg='white',
        # self.logo.place(x=1280,y=20,anchor="e")
        
    def create_tab_control(self,controller):                
        self.tabControl = ttk.Notebook(self,style='SgEC1.TNotebook')     # Create Tab Control 
        self.tabs = {}
        for F in (Transport_Sensitivity, Piecewise_Linearization, Water_Electrolysis,Learning_Curve):
            if controller ==  None:
                controller = self
                
                self.default_we = misc.read_excel(docs_dir_default_production / 'DefaultWE.xlsx') 
                self.user_we = self.default_we.drop(self.default_we.index,axis=0)
                self.user_b_y = 2021
                self.user_e_y = 2050
                self.user_t=np.arange(self.user_b_y,self.user_e_y+1,1)
                self.user_dir = docs_dir_user/"User" 
                try:
                    pathlib.Path.mkdir(self.user_dir/"tool")
                except FileExistsError:
                    pass
                self.user_dir_tool = self.user_dir/"tool"   

                self.default_pathway = misc.read_excel(docs_dir_default_transport / 'DefaultPathway.xlsx') 
                self.default_path = misc.read_excel(docs_dir_default_transport / 'DefaultPath.xlsx') 
                self.default_h2e_tede = misc.read_excel(docs_dir_default_transport / 'DefaultH2E_TEDE.xlsx') 
                self.default_delivery = misc.read_excel(docs_dir_default_transport / 'DefaultDelivery.xlsx')
                self.default_h2t_tedt = misc.read_excel(docs_dir_default_transport / 'DefaultH2T_TEDT.xlsx') 
                self.default_h2s_teds = misc.read_excel(docs_dir_default_transport / 'DefaultH2S_TEDS.xlsx') 

            tab = F(self.tabControl,controller)
            self.tabControl.add(tab, text=F.__name__.replace('_',' '))
            self.tabs[F.__name__]=tab
        self.tabControl.place(x=0,y=40,anchor="nw",width=self.winfo_width(),height=self.winfo_height()-40)
        
class Piecewise_Linearization(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
        
        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),1500, parent.winfo_height()-10)

        self.T1_frame1 = ttk.LabelFrame(self.scrollable_frame, text='Input',style='SgEC.TLabelframe')
        self.T1_frame1.place(x=20,y=10,anchor="nw",width=500, height =700)

        self.T1_label1 = ttk.Label(self.T1_frame1,text='Coefficient',style='SgEC2.TLabel')    
        self.T1_label1.place(x=10,y=10,anchor="w")         
        self.T1_coef = tk.DoubleVar()
        self.T1_coef.set(17.485)
        self.T1_entry1 = ttk.Entry(self.T1_frame1,textvariable=self.T1_coef,font=self.c_style.f3)    
        self.T1_entry1.place(x=200,y=10,anchor="e",width=60)     

        self.T1_label2 = ttk.Label(self.T1_frame1,text='Scaling_Factor',style='SgEC2.TLabel')    
        self.T1_label2.place(x=10,y=50,anchor="w")         
        self.T1_scaling = tk.DoubleVar()
        self.T1_scaling.set(0.5592)
        self.T1_entry2 = ttk.Entry(self.T1_frame1,textvariable=self.T1_scaling,font=self.c_style.f3)    
        self.T1_entry2.place(x=200,y=50,anchor="e",width=60)       

        self.T1_label3 = ttk.Label(self.T1_frame1,text='Lower_Bound',style='SgEC2.TLabel')    
        self.T1_label3.place(x=10,y=90,anchor="w")         
        self.T1_lower = tk.DoubleVar()
        self.T1_lower.set(5)
        self.T1_entry3 = ttk.Entry(self.T1_frame1,textvariable=self.T1_lower,font=self.c_style.f3)    
        self.T1_entry3.place(x=200,y=90,anchor="e",width=60)       

        self.T1_label4 = ttk.Label(self.T1_frame1,text='Upper_Bound',style='SgEC2.TLabel')    
        self.T1_label4.place(x=10,y=130,anchor="w")         
        self.T1_upper = tk.DoubleVar()
        self.T1_upper.set(1200)
        self.T1_entry4 = ttk.Entry(self.T1_frame1,textvariable=self.T1_upper,font=self.c_style.f3)    
        self.T1_entry4.place(x=200,y=130,anchor="e",width=60)  

        self.T1_label4 = ttk.Label(self.T1_frame1,text='Max_Train',style='SgEC2.TLabel')    
        self.T1_label4.place(x=210,y=130,anchor="w")         
        self.T1_train = tk.IntVar()
        self.T1_train.set(2)
        self.T1_entry4 = ttk.Entry(self.T1_frame1,textvariable=self.T1_train,font=self.c_style.f3)    
        self.T1_entry4.place(x=400,y=130,anchor="e",width=60)  

        self.T1_label5 = ttk.Label(self.T1_frame1,text='T_Delta, %',style='SgEC2.TLabel')    
        self.T1_label5.place(x=210,y=170,anchor="w")         
        self.T1_t_delta = tk.StringVar()
        self.T1_t_delta.set('1%')
        self.T1_entry5 = ttk.Entry(self.T1_frame1,textvariable=self.T1_t_delta,font=self.c_style.f3)    
        self.T1_entry5.place(x=400,y=170,anchor="e",width=60)       

        self.T1_label6 = ttk.Label(self.T1_frame1,text='T_Delta_2, %',style='SgEC2.TLabel')    
        self.T1_label6.place(x=210,y=210,anchor="w")         
        self.T1_t_delta_2 = tk.StringVar()
        self.T1_t_delta_2.set('1.5%')
        self.T1_entry6 = ttk.Entry(self.T1_frame1,textvariable=self.T1_t_delta_2,font=self.c_style.f3)    
        self.T1_entry6.place(x=400,y=210,anchor="e",width=60)  

        self.T1_label5 = ttk.Label(self.T1_frame1,text='Delta, %',style='SgEC2.TLabel')    
        self.T1_label5.place(x=10,y=170,anchor="w")         
        self.T1_delta = tk.StringVar()
        self.T1_delta.set('10%')
        self.T1_entry5 = ttk.Entry(self.T1_frame1,textvariable=self.T1_delta,font=self.c_style.f3)    
        self.T1_entry5.place(x=200,y=170,anchor="e",width=60)       

        self.T1_label6 = ttk.Label(self.T1_frame1,text='Delta_2, %',style='SgEC2.TLabel')    
        self.T1_label6.place(x=10,y=210,anchor="w")         
        self.T1_delta_2 = tk.StringVar()
        self.T1_delta_2.set('15%')
        self.T1_entry6 = ttk.Entry(self.T1_frame1,textvariable=self.T1_delta_2,font=self.c_style.f3)    
        self.T1_entry6.place(x=200,y=210,anchor="e",width=60)  

        self.T1_label7 = ttk.Label(self.T1_frame1,text='Points',style='SgEC2.TLabel')    
        self.T1_label7.place(x=10,y=250,anchor="w")         
        self.T1_point = tk.DoubleVar()
        self.T1_point.set(51)
        self.T1_entry7 = ttk.Entry(self.T1_frame1,textvariable=self.T1_point,font=self.c_style.f3)    
        self.T1_entry7.place(x=200,y=250,anchor="e",width=60)       

        self.T1_label8 = ttk.Label(self.T1_frame1,text='Max_Segments',style='SgEC2.TLabel')    
        self.T1_label8.place(x=10,y=290,anchor="w")         
        self.T1_segment = tk.DoubleVar()
        self.T1_segment.set(20)
        self.T1_entry8 = ttk.Entry(self.T1_frame1,textvariable=self.T1_segment,font=self.c_style.f3)    
        self.T1_entry8.place(x=200,y=290,anchor="e",width=60)  

        self.T1_label9 = ttk.Label(self.T1_frame1,text='Max_Interations',style='SgEC2.TLabel')    
        self.T1_label9.place(x=10,y=330,anchor="w")         
        self.T1_interation = tk.DoubleVar()
        self.T1_interation.set(3)
        self.T1_entry9 = ttk.Entry(self.T1_frame1,textvariable=self.T1_interation,font=self.c_style.f3)    
        self.T1_entry9.place(x=200,y=330,anchor="e",width=60)  

        self.T1_label10 = ttk.Label(self.T1_frame1,text='Max_time, sec',style='SgEC2.TLabel')    
        self.T1_label10.place(x=10,y=370,anchor="w")         
        self.T1_time = tk.IntVar()
        self.T1_time.set(3600)
        self.T1_entry10 = ttk.Entry(self.T1_frame1,textvariable=self.T1_time,font=self.c_style.f3)    
        self.T1_entry10.place(x=200,y=370,anchor="e",width=60)  

        self.T1_button1 = ttk.Button(self.T1_frame1,text="GAMS",command=self.fitting,style='SgEC1.TButton')   
        self.T1_button1.place(x=250,y=10,anchor="w",width=100)

        self.T1_label11 = ttk.Label(self.T1_frame1,text='Pieces',style='SgEC2.TLabel')    
        self.T1_label11.place(x=10,y=410,anchor="w")         
        self.T1_piece = tk.IntVar()
        self.T1_piece.set(6)
        self.T1_entry11 = ttk.Entry(self.T1_frame1,textvariable=self.T1_piece,font=self.c_style.f3)    
        self.T1_entry11.place(x=200,y=410,anchor="e",width=60)  

        self.T1_label12 = ttk.Label(self.T1_frame1,text='Base',style='SgEC2.TLabel')    
        self.T1_label12.place(x=10,y=450,anchor="w")         
        self.T1_base = tk.IntVar()
        self.T1_base.set(6)
        self.T1_entry12 = ttk.Entry(self.T1_frame1,textvariable=self.T1_base,font=self.c_style.f3)    
        self.T1_entry12.place(x=200,y=450,anchor="e",width=60)  

        self.T1_button2 = ttk.Button(self.T1_frame1,text="Default",command=self.fitting_default,style='SgEC1.TButton')   
        self.T1_button2.place(x=250,y=410,anchor="w",width=100)

        self.T1_frame2 = ttk.LabelFrame(self.scrollable_frame, text='Output',style='SgEC.TLabelframe')
        self.T1_frame2.place(x=560,y=10,anchor="nw",width=700, height =700)

        self.T1_F2_text1 = scrolledtext.ScrolledText(self.T1_frame2,font=self.c_style.f3)    
        self.T1_F2_text1.place(x=10,y=10,anchor="nw",height=130,width=200)  

        self.T1_F2_tree_frame = ttk.Frame(self.T1_frame2,style='SgEC.TFrame')
        self.T1_F2_tree_frame.place(x=240,y=10,anchor="nw",width=435, height =130)

        self.T1_F2_tree=misc.Custom_Tree(self.T1_F2_tree_frame,style='SgEC.Treeview')  #Hide the first column        
        self.T1_F2_tree.place(x=0,y=0,anchor="nw",width=420, height = 115)       
  
        self.T1_canvas1 = tk.Canvas(self.T1_frame2)
        self.T1_canvas1.place(x=10,y=150,anchor="nw",width=680, height =520)

    def fitting(self):
        c = self.T1_coef.get()
        s = self.T1_scaling.get()
        lo = int(self.T1_lower.get())
        up = int(self.T1_upper.get())
        t = self.T1_train.get()
        delta = float(self.T1_delta.get().strip('%'))/100
        delta_2 = float(self.T1_delta_2.get().strip('%'))/100   
        t_delta = float(self.T1_t_delta.get().strip('%'))/100
        t_delta_2 = float(self.T1_t_delta_2.get().strip('%'))/100  
        point = int(self.T1_point.get())
        max_segment = int(self.T1_segment.get())
        max_interation = int(self.T1_interation.get())
        time = int(self.T1_time.get())
        self.figure1 = plt.figure()
        self.ax = self.figure1.add_subplot() #1,1,1
        self.result = {}
        for m in range(t):
            if m == 0:
                self.x,self.y,self.fitting_x,self.fitting_y,self.ka,self.kb,self.kx,self.deltak,self.i,self.figure1=piecewise.fitting_piecewise(c,s,lo,up,1,delta,delta_2,point,max_segment,max_interation,time,self.figure1,self.ax)          
                plt.legend(labels = ['Real','Fitting'],loc='best')
                self.kx1 = self.kx[:len(self.kx)-1]
                self.kx2 = self.kx[1:] 
                temp = f'{m+1} train: Convergence' if max(self.deltak)<=delta_2 else f'{m+1} train: Try again!'
                self.result[m]=[temp,int(len(self.ka)),max(self.deltak),self.i]                              
            else:
                self.x,self.y,self.fitting_x,self.fitting_y,selfka,selfkb,selfkx,selfdeltak,selfi,self.figure1=piecewise.fitting_piecewise(c,s,up*(m),up*(m+1),m+1,t_delta,t_delta_2,point,max_segment,max_interation,time,self.figure1,self.ax)                  
                self.ka.extend(selfka)
                self.kb.extend(selfkb)
                self.deltak.extend(selfdeltak)
                self.kx1.extend(selfkx[:len(selfkx)-1])
                self.kx2.extend(selfkx[1:])               
                self.result[m]=[f'{m+1} trains: Convergence' if max(selfdeltak)<=t_delta_2 else f'{m+1} trains: Try again!',int(len(selfka)),max(selfdeltak),selfi]

        try: 
            self.canvas1.get_tk_widget().pack_forget()
            self.toolbar.destroy()
            #self.T1_canvas1.delete('all')
        except AttributeError: 
            pass          
        self.canvas1=FigureCanvasTkAgg(self.figure1,self.T1_canvas1)
        self.canvas1.draw()
        self.canvas1.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
        self.toolbar=NavigationToolbar2Tk(self.canvas1,self.T1_canvas1)   
        self.toolbar.update()    
        self.canvas1._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=1)        

        result_str = ''
        for value in self.result.values():
            # result_str = result_str + value[0] + '\n' + 'PL/Max_D/Interation: ' + '\n' \
            #     + str(value[1]) + '/' + str(round(value[2]*100,1)) + '%' + '/' + str(value[3]) + '\n'   
            result_str = result_str + value[0] + '\n' + 'Segments: ' + str(value[1]) + '\n' \
                + 'Max_Delta: ' + str(round(value[2]*100,1)) + '%' + '\n' + 'Total_Interation: ' + str(value[3]) + '\n'   

        #self.T1_F2_result.set(result_str) 
        self.T1_F2_text1["state"] = 'normal'
        self.T1_F2_text1.delete('1.0','end')
        self.T1_F2_text1.insert('end',result_str)
        self.T1_F2_text1["state"] = 'disable'
        self.segment = [int(x+1) for x in range(len(self.ka))]

        self.fitting_dict={
        'PL':self.segment,
        'A':self.ka,
        'B':self.kb,
        'Delta':self.deltak,
        'X1':self.kx1,
        'X2':self.kx2
        } 
        self.fitting_column=['PL','A','B','Delta','X1','X2']
        self.fitting_pd = pd.DataFrame(self.fitting_dict, columns=self.fitting_column)    
        self.fitting_pd = self.fitting_pd.round({'PL':0,'A':2, 'B':2, 'X1':1, 'X2':1})   
        self.fitting_pd[u'Delta'] = self.fitting_pd[u'Delta'].apply(lambda x: format(x, '.1%')) 
        tree.treeview_show(self.T1_F2_tree,self.fitting_pd,45,75)

    def fitting_default(self):

        c = self.T1_coef.get()
        s = self.T1_scaling.get()
        lo = int(self.T1_lower.get())
        up = int(self.T1_upper.get())
        #t = self.T1_train.get()
        piece = int(self.T1_piece.get())
        base = int(self.T1_base.get())
        self.figure1 = plt.figure()
        self.ax = self.figure1.add_subplot() 
        self.result = {}

        self.x_distance=np.logspace(0,piece-2,piece-1,base=base)
        self.kx=np.logspace(0,piece-2,piece-1,base=base)
        self.x_distance = self.x_distance/(self.x_distance.sum()/(up-lo))
        
        for i in range(piece-1):
            self.kx[i]=self.x_distance[:i+1].sum()
        self.kx = self.kx + lo
        self.kx = np.insert(self.kx,0,lo)

        #self.kx = np.logspace(math.log(lo,10),math.log(up,10),piece,base=10)
        self.kx_y = [c*(x)**s for x in self.kx]
        self.kx1 = self.kx[:len(self.kx)-1]
        self.kx1_y = [c*(x)**s for x in self.kx1]
        self.kx2 = self.kx[1:] 
        self.kx2_y = [c*(x)**s for x in self.kx2]

        self.ka = []
        self.kb = []
        self.deltak = []

        for i in range(piece-1):            
            self.ka.append((self.kx2_y[i]-self.kx1_y[i])/(self.kx2[i]-self.kx1[i]))
            self.kb.append(self.kx1_y[i]-self.ka[i]*self.kx1[i])
            #max_x = (self.ka[i]/c/s)**(1/(s-1))
            max_x = self.kb[i]*s/self.ka[i]/(1-s)
            #print(self.ka[i],max_x)
            self.deltak.append((c*max_x**s-self.ka[i]*max_x-self.kb[i])/(c*max_x**s))

        #print(self.kx,self.kx1,self.kx1_y,self.kx2,self.kx2_y,self.ka,self.kb,self.deltak)
        x=np.linspace(lo,up,1000)
        y=c*(x)**s
        self.figure1 = piecewise.fitting_plot(x,y,self.kx,self.kx_y,self.figure1,self.ax,c,s)
        plt.legend(labels = ['Real','Fitting'],loc='best')

        try: 
            self.canvas1.get_tk_widget().pack_forget()
            self.toolbar.destroy()
            #self.T1_canvas1.delete('all')
        except AttributeError: 
            pass          
        self.canvas1=FigureCanvasTkAgg(self.figure1,self.T1_canvas1)
        self.canvas1.draw()
        self.canvas1.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
        self.toolbar=NavigationToolbar2Tk(self.canvas1,self.T1_canvas1)   
        self.toolbar.update()    
        self.canvas1._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=1)        

        result_str = f'Max_Delta: {format(max(self.deltak),".1%")}'
        self.T1_F2_text1["state"] = 'normal'
        self.T1_F2_text1.delete('1.0','end')
        self.T1_F2_text1.insert('end',result_str)
        self.T1_F2_text1["state"] = 'disable'
        self.segment = [int(x+1) for x in range(len(self.ka))]

        self.fitting_dict={
        'PL':self.segment,
        'A':self.ka,
        'B':self.kb,
        'Delta':self.deltak,
        'X1':self.kx1,
        'X2':self.kx2
        } 
        self.fitting_column=['PL','A','B','Delta','X1','X2']
        self.fitting_pd = pd.DataFrame(self.fitting_dict, columns=self.fitting_column)    
        self.fitting_pd = self.fitting_pd.round({'PL':0,'A':2, 'B':2, 'X1':1, 'X2':1})   
        self.fitting_pd[u'Delta'] = self.fitting_pd[u'Delta'].apply(lambda x: format(x, '.1%')) 
        tree.treeview_show(self.T1_F2_tree,self.fitting_pd,45,75)


class Water_Electrolysis(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
        
        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),2000, parent.winfo_height()-10)
  
        self.p = controller.default_we.index.tolist()
        self.columns = controller.default_we.columns.tolist()
        
        self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='Input',style='SgEC.TLabelframe')
        self.frame1.place(x=20,y=10,anchor="nw",width=1220, height =400)

        self.label1 = ttk.Label(self.frame1,text='Technology',style='SgEC2.TLabel')    
        self.label1.grid(column=0, row=0, sticky=tk.W)    
        self.cbb1 = ttk.Combobox(self.frame1,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
        self.cbb1["values"]= self.p
        self.cbb1.grid(column=1, row=0, sticky=tk.W)  
        self.cbb1.bind("<<ComboboxSelected>>",lambda event:self.set_we_data(controller))
        # self.cbb1.current(0)     

        self.user_rate = 0.08
        
        self.labels = {}
        self.entry = {}
        self.entry_var = {}
        i = 0
        for column in self.columns[:-10]:
            label = ttk.Label(self.frame1,text=column,style='SgEC2.TLabel')  
            label.grid(column=i%10, row=1+i//10, sticky=tk.W)    
            i = i + 1
            var = tk.DoubleVar()
            entry = ttk.Entry(self.frame1,textvariable=var,font=self.c_style.f3, width=6)      
            entry.grid(column=i%10, row=1+i//10, sticky=tk.W)  
            entry.bind('<Return>', lambda event,column=column: self.update_we_data(controller,column))                 
            # entry.bind('<Return>', lambda event: self.we_cal(controller))  #cannot set two
            i = i +1  
            self.labels[column] = label
            self.entry[column] = entry  
            self.entry_var[column] = var

        self.label2 = ttk.Label(self.frame1,text='Proj_Parameters',style='SgEC2.TLabel')    
        self.label2.grid(column=0, row=5, sticky=tk.W)    
        self.reproj = ttk.Button(self.frame1,text="Re-Proj",command=lambda:self.we_proj_cal(controller),style='SgEC1.TButton',width=8)   
        self.reproj.grid(column=1, row=5, sticky=tk.W)  

        i=0
        for column in self.columns[-10:]:
            label = ttk.Label(self.frame1,text=column,style='SgEC2.TLabel')  
            label.grid(column=i%4, row=6+i//4, sticky=tk.W)    
            i = i + 1
            var = tk.DoubleVar()
            entry = ttk.Entry(self.frame1,textvariable=var,font=self.c_style.f3, width=6)      
            entry.grid(column=i%4, row=6+i//4, sticky=tk.W)  
            entry.bind('<Return>', lambda event,column=column: self.update_we_data(controller,column))                 
            # entry.bind('<Return>', lambda event: self.we_cal(controller))      
            i = i +1  
            self.labels[column] = label
            self.entry[column] = entry  
            self.entry_var[column] = var

        self.button1 = ttk.Button(self.frame1,text="Calculate",command=lambda :self.we_cal(controller),style='SgEC1.TButton',width=10)   
        self.button1.grid(column=5, row=8, sticky=tk.W)
        self.button2 = ttk.Button(self.frame1,text="Project",command= lambda: self.we_proj_cal(controller),style='SgEC1.TButton',width=15)   
        self.button2.grid(column=6, row=8, sticky=tk.W)

        #tab2_frame2        
        self.frame2 = ttk.LabelFrame(self.scrollable_frame, text='Output',style='SgEC.TLabelframe')
        self.frame2.place(x=20,y=420,anchor="nw",width=500, height =200)

        self.F2_label1 = ttk.Label(self.frame2,text='Replacement_Frequeny',style='SgEC2.TLabel')    
        self.F2_label1.place(x=10,y=15,anchor="w")                     
        self.l= tk.DoubleVar()
        self.F2_entry3 = ttk.Entry(self.frame2,textvariable=self.l,font=self.c_style.f3)    
        self.F2_entry3.place(x=300,y=15,anchor="e",width=60) 
        
        self.F2_label2 = ttk.Label(self.frame2,text='Number_of_Replacement',style='SgEC2.TLabel')    
        self.F2_label2.place(x=10,y=55,anchor="w")                     
        self.x= tk.IntVar()
        self.F2_entry3 = ttk.Entry(self.frame2,textvariable=self.x,font=self.c_style.f3)    
        self.F2_entry3.place(x=300,y=55,anchor="e",width=60) 
        
        self.F2_label3 = ttk.Label(self.frame2,text='Ref_CAPEX,M$',style='SgEC2.TLabel')    
        self.F2_label3.place(x=10,y=95,anchor="w")                     
        self.ref_capex= tk.DoubleVar()
        self.F2_entry3 = ttk.Entry(self.frame2,textvariable=self.ref_capex,font=self.c_style.f3)    
        self.F2_entry3.place(x=300,y=95,anchor="e",width=60)  
        
        self.F2_label4 = ttk.Label(self.frame2,text='Power, kWh/kgH2',style='SgEC2.TLabel')    
        self.F2_label4.place(x=10,y=135,anchor="w")                     
        self.power = tk.DoubleVar()
        self.F2_entry4 = ttk.Entry(self.frame2,textvariable=self.power,font=self.c_style.f3)    
        self.F2_entry4.place(x=240,y=135,anchor="e",width=60)   

        self.F2_label5 = ttk.Label(self.frame2,text='Cost, $/kgH2',style='SgEC2.TLabel')    
        self.F2_label5.place(x=260,y=135,anchor="w")                     
        self.cost = tk.DoubleVar()
        self.F2_entry5 = ttk.Entry(self.frame2,textvariable=self.cost,font=self.c_style.f3)    
        self.F2_entry5.place(x=440,y=135,anchor="e",width=60)
        
        #              
        self.tree=misc.Custom_Tree(self.scrollable_frame,style='SgEC.Treeview')  #Hide the first column         
        self.tree.place(x=540,y=420,anchor="nw",width=700, height = 200)       
     
        self.canvas1 = tk.Canvas(self.scrollable_frame)
        self.canvas1.place(x=20,y=640,anchor="nw",width=1200, height =1200)

        
    def we_cal(self,controller):
        self.selected_p = self.cbb1.get()
        ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,ref_lcoe,t_uf,ref_bc = controller.user_we.loc[self.selected_p].tolist()[1:18]
        l,x,ref_capex,power,cost = we.we_all(ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,ref_lcoe,t_uf,ref_bc,self.user_rate)
        
        self.l.set(l)
        self.x.set(x)
        self.ref_capex.set(ref_capex)
        self.power.set(power)
        self.cost.set(cost)
        
    def we_proj_cal(self,controller):
        self.selected_p = self.cbb1.get()
        ref_year, ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,ref_lcoe,t_uf,ref_bc,eic_a,eic_b,eff_a,eff_b,sl_a,sl_b,lcoe_a,lcoe_b,bc_a,bc_b = controller.user_we.loc[self.selected_p].tolist()
        
        self.we_eic_t,self.we_eff_t,self.we_sl_t,self.we_lcoe_t,self.we_bc_t,self.we_power_t,self.we_ref_capex_t,self.we_ref_capex_t_m,self.we_ref_capex_t_b,self.we_cost_t = we.we_proj(controller.user_t,
        ref_year, ref_eic,ref_eff,bop,ref_sl,uf,rc,pl,ref_cap,fxopex,A,B,C,D,land,ref_lcoe,t_uf,ref_bc,eic_a,eic_b,eff_a,eff_b,sl_a,sl_b,lcoe_a,lcoe_b,bc_a,bc_b,self.user_rate)

        self.we_t_dict={
        'Year':controller.user_t,
        'Eic':self.we_eic_t,
        'Eff':self.we_eff_t,
        'SL':self.we_sl_t,
        'BC':self.we_bc_t,
        'Ref_CAPEX':self.we_ref_capex_t,
        'Ref_CAPEX_M':self.we_ref_capex_t_m,
        'Ref_CAPEX_B':self.we_ref_capex_t_b,
        'Power':self.we_power_t,
        'Cost':self.we_cost_t,
        'LCOE':self.we_lcoe_t,
        } 
        self.we_t_column=['Year','Eic','Eff','SL','BC','Ref_CAPEX','Ref_CAPEX_M','Ref_CAPEX_B','Power','Cost','LCOE']
        self.we_t = pd.DataFrame(self.we_t_dict, columns=self.we_t_column)  
        self.we_t = self.we_t.round({'Year':0,'Eic':1, 'SL':1, 'BC':1,'Ref_CAPEX':1, 'Ref_CAPEX_M':1,'Ref_CAPEX_B':1,'Power':1, 'Cost':1,'LCOE':1})   
        self.we_t[u'Eff'] = self.we_t[u'Eff'].apply(lambda x: format(x, '.1%'))         
        self.we_t.set_index('Year',inplace=True)
        
        filename = 'user_' + self.cbb1.get() +'.csv'
        name = controller.user_dir_tool / filename       
        self.we_t.to_csv(name,index=False)

        tree.treeview_show(self.tree,self.we_t,100,100)
        self.we_draw(controller)
           
    def we_draw(self,controller):  
        try: 
            self.canvas1_figure.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  
        
        self.selected_p = self.cbb1.get()
        eic_a,eic_b,eff_a,eff_b,sl_a,sl_b,lcoe_a,lcoe_b,bc_a,bc_b = controller.user_we.loc[self.selected_p,['Eic_a','Eic_b','Eff_a','Eff_b','SL_a','SL_b','LCOE_a','LCOE_b','BC_a','BC_b']]
        
        self.we_figure1, [[self.we_ax1, self.we_ax2],[self.we_ax3, self.we_ax4],[self.we_ax5,self.we_ax6],[self.we_ax7,self.we_ax8]] = plt.subplots(nrows=4, ncols=2,figsize=(1200/100,1200/100),sharex=True)
        
        self.we_ax1=we.we_fig(controller.user_t,self.we_eic_t,'Eic,$/kW',self.we_ax1,eic_a,eic_b)
        self.we_ax2=we.we_fig(controller.user_t,self.we_eff_t,'Eff,LHV',self.we_ax2,eff_a,eff_b)       
        self.we_ax3=we.we_fig(controller.user_t,self.we_sl_t,'SL,h',self.we_ax3,sl_a,sl_b ) 
        self.we_ax4=we.we_fig(controller.user_t,self.we_bc_t,'BC,$/kWh',self.we_ax4,bc_a,bc_b)
        self.we_ax5=we.we_fig(controller.user_t,self.we_lcoe_t,'LCOE,$/MWh',self.we_ax5,lcoe_a,lcoe_b)

        self.we_ax7=we.we_fig(controller.user_t,self.we_ref_capex_t,'CAPEX,M$',self.we_ax7)    
        self.we_ax8=we.we_fig(controller.user_t,self.we_cost_t,'LCOH,$/kg',self.we_ax8)    
        self.we_figure1.tight_layout()   
        self.canvas1_figure=FigureCanvasTkAgg(self.we_figure1,self.canvas1)
        self.canvas1_figure.draw()
        self.canvas1_figure.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
        #,padx=10,pady=10,ipadx=10,ipady=10  # distance between subplots       
        # toolbar=NavigationToolbar2Tk(canvas1,self.canvas1)   # Adjust the size of figure to show this
        # toolbar.update()
        # canvas1._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=1)

    def set_we_data(self,controller):    
        self.selected_p = self.cbb1.get() 
        try:
            for column in self.columns:
                self.entry_var[column].set(round(controller.user_we.loc[self.selected_p,column],4))
        except KeyError:
            controller.user_we = controller.user_we.append(controller.default_we.loc[self.selected_p],ignore_index=False)  
            for column in self.columns:
                self.entry_var[column].set(round(controller.user_we.loc[self.selected_p,column],4))       
            controller.user_we.to_csv(controller.user_dir_tool/'user_we.csv')                   

        self.we_cal(controller)
        self.we_proj_cal(controller)

    def update_we_data(self,controller,column):
        self.selected_p = self.cbb1.get() 
        controller.user_we.loc[self.selected_p,column] = self.entry_var[column].get()
        controller.user_we.to_csv(controller.user_dir_tool/'user_we.csv')

        self.we_cal(controller)
        self.we_proj_cal(controller)


class Transport_Sensitivity(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
        
        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),4000, parent.winfo_height()-10)

        self.frame0 = ttk.LabelFrame(self.scrollable_frame, text='Carrier Options',style='SgEC.TLabelframe')
        self.frame0.place(x=20,y=10,anchor="nw",width=1220, height=60)
        self.CheckVar1 = tk.IntVar()
        self.CheckVar2 = tk.IntVar()
        self.CheckVar3 = tk.IntVar()
        self.CheckVar4 = tk.IntVar()
        self.CheckVar5 = tk.IntVar()
        self.CheckVar1.set(1)
        self.CheckVar2.set(1)
        self.CheckVar3.set(1)
        self.CheckVar4.set(1)
        self.CheckVar5.set(1)
        self.CheckVar = {"LH2":self.CheckVar1, "MCH":self.CheckVar2,"LNH3":self.CheckVar3, "CH3OH":self.CheckVar4,"CH2":self.CheckVar5}
        self.F0_cb1 = ttk.Checkbutton(self.frame0, text="LH2",variable = self.CheckVar["LH2"], style='SgEC.TCheckbutton',command=self.refresh_checkbutton)
        self.F0_cb2 = ttk.Checkbutton(self.frame0, text="MCH",variable = self.CheckVar["MCH"],style='SgEC.TCheckbutton',command=self.refresh_checkbutton)
        self.F0_cb3 = ttk.Checkbutton(self.frame0, text="LNH3",variable = self.CheckVar["LNH3"], style='SgEC.TCheckbutton',command=self.refresh_checkbutton)
        self.F0_cb4 = ttk.Checkbutton(self.frame0, text="CH3OH",variable = self.CheckVar["CH3OH"], style='SgEC.TCheckbutton',command=self.refresh_checkbutton)
        self.F0_cb5 = ttk.Checkbutton(self.frame0, text="CH2",variable = self.CheckVar["CH2"], style='SgEC.TCheckbutton',command=self.refresh_checkbutton)
        self.F0_cb1.place(x=20,y=0,anchor="nw")
        self.F0_cb2.place(x=120,y=0,anchor="nw")
        self.F0_cb3.place(x=220,y=0,anchor="nw")
        self.F0_cb4.place(x=320,y=0,anchor="nw")
        self.F0_cb5.place(x=420,y=0,anchor="nw")

        self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='Input (Default, Lower, Upper)',style='SgEC.TLabelframe')
        self.frame1.place(x=20,y=70,anchor="nw",width=1220, height=700)
 
        self.labels = {}
        self.entry = {}
        self.entry_var = {}
        self.labels_s = {}
        self.entry_s = {}
        self.entry_var_s = {}
        self.labels_d = {}
        self.entry_d = {}
        self.entry_var_d = {}
        self.labels_c = {}
        self.entry_c = {}
        self.entry_var_c = {}
        self.general_default = [2,3,2,1000,20,0.037,0.115]
        self.general_default_l = [1.5,0,0,100,10,0.037,0.115]
        self.general_default_u = [6,10,10,5000,100,0.037,0.115]
        self.terms= {'h2p':'H2 Price, $/kg H2','hef':'Emissions Factor, kg CO2/kg H2','dt':'Distance, 1000 km','demand':'Capacity, TPD',
        'dd':'Distr-Distance, km','fps':'MDO Price, $/kWh','fpt':'Diesel Price, $/kWh',
        'lfd':'Location Factor','ufd':'Utilization Factor','spd':'Storage Period','drd':'Discount Rate',
        'epd':'Electricity, $/MWh','gefd':'Grid Emissions Factor, kg CO2/kWh','effpd':'Power Generation Efficiency','ctd':'Carbon Tax, $/kg CO2',
        'lfs':'Location Factor','ufs':'Utilization Factor','sps':'Storage Period','drs':'Discount Rate',
        'eps':'Electricity, $/MWh','gefs':'Grid Emissions Factor, kg CO2/kWh','effps':'Power Generation Efficiency','cts':'Carbon Tax, $/kg CO2',
        'ngp':'NG price, $/MWh','ngef':'NG emissions factor, kg CO2/kWh','ngefc':'NG combustion, kg CO2/kWh',
        'gp':'Gasoline price, $/gallon','gef':'Gasoline emissions factor, kg CO2/gallon','gefc':'Gasoline combustion, kg CO2/gallon'        
        }
        self.general_terms_short = ['h2p','hef','dt','demand','dd','fps','fpt']
        self.demand_default = [1,0.90,14,0.08,100,0.5,0.45,0]
        self.demand_default_l = [0.7,0.5,7,0.04,50,0.0,0.3,0]
        self.demand_default_u = [1.3,0.90,30,0.12,200,0.75,0.7,0.4]
        self.demand_terms_short = ['lfd','ufd','spd','drd','epd','gefd','effpd','ctd']
        self.supply_default = [1,0.90,14,0.08,100,0.5,0.45,0]
        self.supply_default_l = [0.7,0.5,7,0.04,50,0.0,0.3,0]
        self.supply_default_u = [1.3,0.90,30,0.12,200,0.75,0.7,0.4]
        self.supply_terms_short = ['lfs','ufs','sps','drs','eps','gefs','effps','cts']
        self.comparision_terms_short =['ngp','ngef','ngefc','gp','gef','gefc']
        self.comparision =[30,0.265,0.205,3.8,11.32,8.78]
        self.comparision_l =[15,0.265,0.205,3.0,11.32,8.78]
        self.comparision_u =[50,0.265,0.205,5.0,11.32,8.78]

        self.label_1 = ttk.Label(self.frame1,text='General',style='SgEC2.TLabel')  
        self.label_1.place(x=10,y=0,anchor="nw")

        i = 0
        for term in self.general_terms_short:
            name = self.terms[term] + ' (' +  term  +')'
            label = ttk.Label(self.frame1,text=name,style='SgEC2.TLabel')  
            label.place(x=10+ i%(4)*300,y=30 + i//(4)*2*30,anchor="nw")    

            var_1 = tk.DoubleVar()
            entry_1 = ttk.Entry(self.frame1,textvariable=var_1,font=self.c_style.f3, width=6)      
            entry_1.place(x=10+i%(4)*300,y=30 + (i//(4)*2+1)*30,anchor="nw") 
            var_1.set(self.general_default[i])
            var_2 = tk.DoubleVar()
            entry_2 = ttk.Entry(self.frame1,textvariable=var_2,font=self.c_style.f3, width=6)      
            entry_2.place(x=10+i%(4)*300 + 60 ,y=30 + (i//(4)*2+1)*30,anchor="nw") 
            var_2.set(self.general_default_l[i])
            var_3 = tk.DoubleVar()
            entry_3 = ttk.Entry(self.frame1,textvariable=var_3,font=self.c_style.f3, width=6)      
            entry_3.place(x=10+i%(4)*300 + 120 ,y=30 + (i//(4)*2+1)*30,anchor="nw") 
            var_3.set(self.general_default_u[i])
            i = i + 1

            entry_1.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_2.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_3.bind('<Return>', lambda event:self.get_data(event,controller))    
            self.labels[term] = label
            self.entry[term] = [entry_1,entry_2,entry_3]  
            self.entry_var[term] = [var_1,var_2,var_3]
        
        self.label_2 = ttk.Label(self.frame1,text='Supply Side',style='SgEC2.TLabel')  
        self.label_2.place(x=10,y=160,anchor="nw")
        i=0
        for term in self.supply_terms_short:
            name = self.terms[term] + ' (' +  term  +')'
            label = ttk.Label(self.frame1,text=name,style='SgEC2.TLabel')  
            label.place(x=10+ i%(4)*300,y=190 + i//(4)*2*30,anchor="nw")    

            var_1 = tk.DoubleVar()
            entry_1 = ttk.Entry(self.frame1,textvariable=var_1,font=self.c_style.f3, width=6)      
            entry_1.place(x=10+i%(4)*300,y=190 + (i//(4)*2+1)*30,anchor="nw")   
            var_1.set(self.supply_default[i])
            var_2 = tk.DoubleVar()
            entry_2 = ttk.Entry(self.frame1,textvariable=var_2,font=self.c_style.f3, width=6)      
            entry_2.place(x=10+i%(4)*300 + 60 ,y=190 + (i//(4)*2+1)*30,anchor="nw") 
            var_2.set(self.supply_default_l[i])
            var_3 = tk.DoubleVar()
            entry_3 = ttk.Entry(self.frame1,textvariable=var_3,font=self.c_style.f3, width=6)      
            entry_3.place(x=10+i%(4)*300 + 120 ,y=190 + (i//(4)*2+1)*30,anchor="nw") 
            var_3.set(self.supply_default_u[i])
            i = i + 1

            entry_1.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_2.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_3.bind('<Return>', lambda event:self.get_data(event,controller))    
            self.labels_s[term] = label
            self.entry_s[term] = [entry_1,entry_2,entry_3]  
            self.entry_var_s[term] = [var_1,var_2,var_3]

        self.label_3 = ttk.Label(self.frame1,text='Demand Side',style='SgEC2.TLabel')  
        self.label_3.place(x=10,y=320,anchor="nw")
        i=0
        for term in self.demand_terms_short:
            name = self.terms[term] + ' (' +  term  +')'
            label = ttk.Label(self.frame1,text=name,style='SgEC2.TLabel')  
            label.place(x=10+ i%(4)*300,y=350 + i//(4)*2*30,anchor="nw")    

            var_1 = tk.DoubleVar()
            entry_1 = ttk.Entry(self.frame1,textvariable=var_1,font=self.c_style.f3, width=6)      
            entry_1.place(x=10+i%(4)*300,y=350 + (i//(4)*2+1)*30,anchor="nw")   
            var_1.set(self.demand_default[i])
            var_2 = tk.DoubleVar()
            entry_2 = ttk.Entry(self.frame1,textvariable=var_2,font=self.c_style.f3, width=6)      
            entry_2.place(x=10+i%(4)*300 + 60 ,y=350 + (i//(4)*2+1)*30,anchor="nw") 
            var_2.set(self.demand_default_l[i])
            var_3 = tk.DoubleVar()
            entry_3 = ttk.Entry(self.frame1,textvariable=var_3,font=self.c_style.f3, width=6)      
            entry_3.place(x=10+i%(4)*300 + 120 ,y=350 + (i//(4)*2+1)*30,anchor="nw") 
            var_3.set(self.demand_default_u[i])
            i = i + 1

            entry_1.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_2.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_3.bind('<Return>', lambda event:self.get_data(event,controller))    
            self.labels_d[term] = label
            self.entry_d[term] = [entry_1,entry_2,entry_3]  
            self.entry_var_d[term] = [var_1,var_2,var_3]
       
        self.label_4 = ttk.Label(self.frame1,text='For Comparision',style='SgEC2.TLabel')  
        self.label_4.place(x=10,y=480,anchor="nw")
        i=0
        for term in self.comparision_terms_short:
            name = self.terms[term] + ' (' +  term  +')'
            label = ttk.Label(self.frame1,text=name,style='SgEC2.TLabel')  
            label.place(x=10+ i%(3)*300,y=510 + i//(3)*2*30,anchor="nw")    

            var_1 = tk.DoubleVar()
            entry_1 = ttk.Entry(self.frame1,textvariable=var_1,font=self.c_style.f3, width=6)      
            entry_1.place(x=10+i%(3)*300,y=510 + (i//(3)*2+1)*30,anchor="nw")   
            var_1.set(self.comparision[i])
            var_2 = tk.DoubleVar()
            entry_2 = ttk.Entry(self.frame1,textvariable=var_2,font=self.c_style.f3, width=6)      
            entry_2.place(x=10+i%(3)*300 + 60 ,y=510 + (i//(3)*2+1)*30,anchor="nw") 
            var_2.set(self.comparision_l[i])
            var_3 = tk.DoubleVar()
            entry_3 = ttk.Entry(self.frame1,textvariable=var_3,font=self.c_style.f3, width=6)      
            entry_3.place(x=10+i%(3)*300 + 120 ,y=510 + (i//(3)*2+1)*30,anchor="nw") 
            var_3.set(self.comparision_u[i])
            i = i + 1
            entry_1.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_2.bind('<Return>', lambda event:self.get_data(event,controller))    
            entry_3.bind('<Return>', lambda event:self.get_data(event,controller))    
            self.labels_c[term] = label
            self.entry_c[term] = [entry_1,entry_2,entry_3]  
            self.entry_var_c[term] = [var_1,var_2,var_3]
       
        self.button1 = ttk.Button(self.frame1,text="Calculate",style='SgEC1.TButton',width=10, command= lambda:self.calculate_cost(controller))   
        self.button1.place(x=1100 ,y=600,anchor="nw") 
      
        self.frame2 = ttk.LabelFrame(self.scrollable_frame, text='Results',style='SgEC.TLabelframe')
        self.frame2.place(x=20,y=770,anchor="nw",width=1220, height=670)

        self.F2_tree1=misc.Custom_Tree(self.frame2,style='SgEC.Treeview') #Hide the first column                   
        self.F2_tree1.place(x=10,y=0,anchor="nw",width=1200,height = 240)    

        self.F2_canvas_1 = tk.Canvas(self.frame2,bg='white')
        self.F2_canvas_1.place(x=0, y=240,anchor='nw',width=600,height=400)
        self.F2_canvas_2 = tk.Canvas(self.frame2,bg='white')
        self.F2_canvas_2.place(x=610, y=240,anchor='nw',width=600,height=400)
        ####    
        self.frame3 = ttk.LabelFrame(self.scrollable_frame, text='Sensitivity',style='SgEC.TLabelframe')
        self.frame3.place(x=20,y=1400,anchor="nw",width=1222, height=2500)
   
        self.canvas = {}
        self.cbb ={}
        self.figure_wiget = {}
        self.figure = {}

        for i in [0,1]:
            label1 = ttk.Label(self.frame3,text='Type',style='SgEC2.TLabel')    
            label1.place(x=0+i%2*620, y=0+i//2*520,anchor='nw')
            cbb1 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb1["values"]= ['2D','3D','3D_Compare']
            cbb1.current(0)
            cbb1.place(x=50+i%2*620, y=0+i//2*520,anchor='nw',width=50)
            cbb1.bind("<<ComboboxSelected>>",lambda event,i=i:self.refresh_cbb(event,i,controller))
            label2 = ttk.Label(self.frame3,text='X',style='SgEC2.TLabel')    
            label2.place(x=100+i%2*620, y=0+i//2*520,anchor='nw')
            cbb2 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb2.place(x=120+i%2*620, y=0+i//2*520,anchor='nw',width=60)
            label3 = ttk.Label(self.frame3,text='Y',style='SgEC2.TLabel')    
            label3.place(x=180+i%2*620, y=0+i//2*520,anchor='nw')
            cbb3 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb3.place(x=200+i%2*620, y=0+i//2*520,anchor='nw',width=60)
            label4 = ttk.Label(self.frame3,text='Z',style='SgEC2.TLabel')    
            label4.place(x=260+i%2*620, y=0+i//2*520,anchor='nw')
            cbb4 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb4.place(x=280+i%2*620, y=0+i//2*520,anchor='nw',width=60)
            label5 = ttk.Label(self.frame3,text='Sector',style='SgEC2.TLabel')    
            label5.place(x=340+i%2*620, y=0+i//2*520,anchor='nw')
            cbb5 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb5.place(x=400+i%2*620, y=0+i//2*520,anchor='nw',width=60)
            cbb5['values'] = ['Power/Industry','Transport','Both']

            button = ttk.Button(self.frame3,text="Plot",style='SgEC1.TButton', command = lambda i=i:self.sensitivity(i,controller))   
            button.place(x=480+i%2*620, y=0+i//2*520,anchor='nw',width=60) 
            button2 = ttk.Button(self.frame3,text="Save",style='SgEC1.TButton', command = lambda i=i:self.save_fig(i,controller))   
            button2.place(x=540+i%2*620, y=0+i//2*520,anchor='nw',width=60) 

            canvas = tk.Canvas(self.frame3,bg='white')
            canvas.place(x=0+i%2*620, y=40+i//2*520,anchor='nw',width=600,height=480)

            self.canvas[i] = canvas
            self.cbb[i]= [cbb1,cbb2,cbb3,cbb4,cbb5]

        for i in [2,3,4,5]:
            label1 = ttk.Label(self.frame3,text='Type',style='SgEC2.TLabel')    
            label1.place(x=0+i%1*0, y=520+(i-2)//1*540,anchor='nw')
            cbb1 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb1["values"]= ['2D','3D','3D_Compare']
            cbb1.current(1)
            cbb1.place(x=50+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=50)
            cbb1.bind("<<ComboboxSelected>>",lambda event,i=i:self.refresh_cbb(event,i,controller))
            label2 = ttk.Label(self.frame3,text='X',style='SgEC2.TLabel')    
            label2.place(x=100+i%1*0, y=520+(i-2)//1*540,anchor='nw')
            cbb2 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb2.place(x=120+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=60)
            label3 = ttk.Label(self.frame3,text='Y',style='SgEC2.TLabel')    
            label3.place(x=180+i%1*0, y=520+(i-2)//1*540,anchor='nw')
            cbb3 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb3.place(x=200+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=60)
            label4 = ttk.Label(self.frame3,text='Z',style='SgEC2.TLabel')    
            label4.place(x=260+i%1*0, y=520+(i-2)//1*540,anchor='nw')
            cbb4 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb4.place(x=280+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=60)
            label5 = ttk.Label(self.frame3,text='Sector',style='SgEC2.TLabel')    
            label5.place(x=340+i%1*0, y=520+(i-2)//1*540,anchor='nw')
            cbb5 = ttk.Combobox(self.frame3,font=self.c_style.f3,style='SgEC.TCombobox',width=6,state = 'readonly') 
            cbb5.place(x=400+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=60)
            cbb5['values'] = ['Power/Industry','Transport','Both']

            button = ttk.Button(self.frame3,text="Plot",style='SgEC1.TButton', command = lambda i=i:self.sensitivity(i,controller))   
            button.place(x=480+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=60) 
            button2 = ttk.Button(self.frame3,text="Save",style='SgEC1.TButton', command = lambda i=i:self.save_fig(i,controller))   
            button2.place(x=540+i%1*0, y=520+(i-2)//1*540,anchor='nw',width=60) 

            canvas = tk.Canvas(self.frame3,bg='white')
            canvas.place(x=0+i%1*0, y=520+40+(i-2)//1*540,anchor='nw',width=1220,height=500)
            self.canvas[i] = canvas
            self.cbb[i]= [cbb1,cbb2,cbb3,cbb4,cbb5]

        self.get_data('',controller)
    def refresh_checkbutton(self):
        return

    def refresh_cbb(self,event,i,controller):
        if self.cbb[i][0].get() == '2D':
            for j in [1,2,3,4]:
                self.cbb[i][j].set('')
            self.cbb[i][1]['values']=self.var_factor
            self.cbb[i][2]['values']=['Landed Cost, $/kg H2','HSC penalty, %','Carbon Emissions, kg CO2/kg H2','Carbon Avoidance, %','Carbon Avoidance Cost, $/kg CO2']
            self.cbb[i][3]['values']=''
            self.cbb[i][3].configure(state="disabled")  
            self.cbb[i][4].configure(state="normal") 

        elif self.cbb[i][0].get() == '3D' or '3D_Compare':  
            for j in [1,2,3,4]:
                self.cbb[i][j].set('')
            self.cbb[i][1]['values']=self.var_factor
            self.cbb[i][2]['values']=self.var_factor
            self.cbb[i][3].configure(state="normal") 
            self.cbb[i][3]['values']=['Landed Cost, $/kg H2','Carbon Emissions, kg CO2/kg H2','Carbon Avoidance, %','Carbon Avoidance Cost, $/kg CO2']      
            self.cbb[i][4].configure(state="normal")  
            if self.cbb[i][0].get() == '3D_Compare':
                self.cbb[i][4].configure(state="disabled")              

    def get_data(self,event,controller):
        self.data = {}
        self.var_factor = []
        for term in self.entry_var:
            value = np.array([ self.entry_var[term][0].get(),self.entry_var[term][1].get(),self.entry_var[term][2].get() ])       
            self.data[term] = value
            if self.entry_var[term][1].get() != self.entry_var[term][2].get():
                self.var_factor.append(term)                
        for term in self.entry_var_d:
            value = np.array([ self.entry_var_d[term][0].get(),self.entry_var_d[term][1].get(),self.entry_var_d[term][2].get() ])
            self.data[term] = value
            if self.entry_var_d[term][1].get() != self.entry_var_d[term][2].get():
                self.var_factor.append(term)   
        for term in self.entry_var_s:
            value = np.array([ self.entry_var_s[term][0].get(),self.entry_var_s[term][1].get(),self.entry_var_s[term][2].get() ])
            self.data[term] = value    
            if self.entry_var_s[term][1].get() != self.entry_var_s[term][2].get():
                self.var_factor.append(term)   
        for term in self.entry_var_c:
            value = np.array([ self.entry_var_c[term][0].get(),self.entry_var_c[term][1].get(),self.entry_var_c[term][2].get() ])
            self.data[term] = value    
            if self.entry_var_c[term][1].get() != self.entry_var_c[term][2].get():
                self.var_factor.append(term)  

    def calculate_cost(self,controller):
        self.parameters = {}
        for term in self.data:   
            self.parameters[term] =  self.data[term][0]  

        h2p,ch,dt,demand,dd,fps,fpt= [self.parameters[i] for i in ['h2p','hef','dt','demand','dd','fps','fpt']]
        lfd,ufd,spd,drd,epd,gefd,effpd,ctd= [self.parameters[i] for i in ['lfd','ufd','spd','drd','epd','gefd','effpd','ctd']]
        lfs,ufs,sps,drs,eps,gefs,effps,cts= [self.parameters[i] for i in ['lfs','ufs','sps','drs','eps','gefs','effps','cts']]
        ngp,ngef,ngefc,gp,gef,gefc = [self.parameters[i] for i in ['ngp','ngef','ngefc','gp','gef','gefc']]

        user_data = (controller.default_path,controller.default_h2e_tede,controller.default_delivery,controller.default_h2t_tedt,controller.default_h2s_teds)
        
        self.pathway_cost = pd.DataFrame(columns=['pathway','Landed Cost','HSC penalty, %','Carbon Emissions','Carbon Avoidance','Carbon Avoidance Cost','Production','Export T','Transmission','Import T','Distribution','End-User','H2 Required'])
        self.pathway_cost.set_index('pathway',inplace=True)

        for p in controller.default_pathway.index.tolist():
            path_list = controller.default_pathway.loc[p].values.tolist()
            eff,carbon,cost,b_cost_1,_ = transport.main_fun(path_list,demand,1000*dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,ch,cts,ctd,fpt=fpt,fps=fps,user_data=user_data)
            x1,_ = transport.mass_flow(path_list,demand,1000*dt,dd,sps,spd,user_data=user_data)
            
            if 'CH20' in path_list or 'LNH3' in path_list:
                carbon_a = (ngef -carbon/(33.3))/(ngef)*100
            else:
                carbon_a = (gef/35-carbon/(65))/(gef/35)*100 
            if 'CH20' in path_list or 'LNH3' in path_list:
                carbon_ac = (cost/33.3-ngp/1000)/(ngef-carbon/33.3)
            else:
                carbon_ac = (cost/65-gp/35)/(gef/35-carbon/65)

            pd_series = pd.Series({'Landed Cost':cost,'HSC penalty, %':100/eff*100-100,'Carbon Emissions':carbon,'Carbon Avoidance':carbon_a,'Carbon Avoidance Cost':carbon_ac,'Production':b_cost_1[0],'Export T':b_cost_1[1],'Transmission':b_cost_1[2],'Import T':b_cost_1[3],'Distribution':b_cost_1[4],'End-User':b_cost_1[5],'H2 Required':x1},name = p)
            self.pathway_cost = self.pathway_cost.append(pd_series,ignore_index=False)
        self.pathway_cost = self.pathway_cost.round(2)
        tree.treeview_show(self.F2_tree1,self.pathway_cost.reset_index(drop=False),200,100)

        self.F2_figure_1 = transport_figure.break_down_bar_2(df=self.pathway_cost.iloc[0:6:,5:11],title='Cost Breakdown, Power/Industry Sector, $/kg',size=(6,4))
        self.F2_figure_2 = transport_figure.break_down_bar_2(df=self.pathway_cost.iloc[6:,5:11],title='Cost Breakdown, Transport Sector, $/kg',size=(6,4))
        
        try: 
            self.F2_figure_wiget_1.get_tk_widget().pack_forget()
            self.F2_figure_wiget_2.get_tk_widget().pack_forget()
        except AttributeError: 
            pass 
        self.F2_figure_wiget_1 =FigureCanvasTkAgg(self.F2_figure_1,self.F2_canvas_1)
        self.F2_figure_wiget_1.draw()
        self.F2_figure_wiget_1.get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.F2_figure_1,'Breakdown'))
        self.F2_figure_wiget_1.get_tk_widget().pack(side=tk.TOP) #side=tk.TOP   ,fill=tk.BOTH,expand=1

        self.F2_figure_wiget_2 =FigureCanvasTkAgg(self.F2_figure_2,self.F2_canvas_2)
        self.F2_figure_wiget_2.draw()
        self.F2_figure_wiget_2.get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.F2_figure_2,'Breakdown'))
        self.F2_figure_wiget_2.get_tk_widget().pack(side=tk.TOP) #side=tk.TOP   ,fill=tk.BOTH,expand=1                              
        
    def sensitivity(self,i,controller):
        x = self.cbb[i][1].get()   # x = list(self.terms.keys())[list(self.terms.values()).index( self.cbb[i][1].get() )]
        y = self.cbb[i][2].get()
        z = self.cbb[i][3].get()
        s = self.cbb[i][4].get()  
        if s == 'Power/Industry':
            pathway = controller.default_pathway.index.tolist()[0:6]
        elif s == 'Transport':
            pathway = controller.default_pathway.index.tolist()[6:]
        elif s == 'Both':
            pathway = controller.default_pathway.index.tolist()[0:]
        else:
            temp = controller.default_pathway.index.tolist()
            sc =temp[0:3] + temp[4:5]
            pathway_dict ={'SC20s w/o CH70P':sc,
            'SC20s':controller.default_pathway.index.tolist()[0:5],
            'SC700s w/o CH70P':controller.default_pathway.index.tolist()[5:8],
            'SC700s':controller.default_pathway.index.tolist()[5:9]}#

        if self.cbb[i][0].get() == '2D':
            if x =='' or y == '' or s == '':
                messagebox.showinfo('Warning','Not completed!',parent = self) # set parent =  toplevel (self)
                return 
            else:
                self.figure[i] = self.sensitivity_2d(x,y,pathway,controller)
                
        elif self.cbb[i][0].get() == '3D':
            if x =='' or y == '' or z =='' or s == '':
                messagebox.showinfo('Warning','Not completed!',parent = self)
                return  
            elif x == y:
                messagebox.showinfo('Warning','X = Y',parent = self)
            else:
                self.figure[i] = self.sensitivity_3d(x,y,z,pathway,controller)
        
        elif self.cbb[i][0].get() == '3D_Compare':
            if x =='' or y == '' or z =='':
                messagebox.showinfo('Warning','Not completed!',parent = self)
                return  
            elif x == y:
                messagebox.showinfo('Warning','X = Y',parent = self)
            else:
                self.figure[i] = self.sensitivity_3d_compare(x,y,z,pathway_dict,controller)        
        
        try: 
            self.figure_wiget[i].get_tk_widget().pack_forget()
        except AttributeError: 
            pass 
        except KeyError:
            pass
        self.figure_wiget[i] =FigureCanvasTkAgg(self.figure[i],self.canvas[i])
        self.figure_wiget[i].draw()
        self.figure_wiget[i].get_tk_widget().bind('<Button-3>', lambda event:misc.save_fig(event,self.figure[i],'Sensitivity'))
        self.figure_wiget[i].get_tk_widget().pack(side=tk.TOP) #side=tk.TOP   ,fill=tk.BOTH,expand=1
                      
    def sensitivity_2d(self,x,y,pathway,controller):

        self.parameters = {}
        for term in self.data:   
            self.parameters[term] =  self.data[term][0]
            if term == x:
                diff = self.data[term][2]-self.data[term][1]
                step = diff/100
                self.parameters[term] =  np.arange(self.data[term][1],self.data[term][2]+step,step)  

        h2p,ch,dt,demand,dd,fps,fpt= [self.parameters[i] for i in ['h2p','hef','dt','demand','dd','fps','fpt']]
        lfd,ufd,spd,drd,epd,gefd,effpd,ctd= [self.parameters[i] for i in ['lfd','ufd','spd','drd','epd','gefd','effpd','ctd']]
        lfs,ufs,sps,drs,eps,gefs,effps,cts= [self.parameters[i] for i in ['lfs','ufs','sps','drs','eps','gefs','effps','cts']]
        ngp,ngef,ngefc,gp,gef,gefc = [self.parameters[i] for i in ['ngp','ngef','ngefc','gp','gef','gefc']]
        
        self.pathway_sen = pd.DataFrame(columns=['pathway'])
        self.pathway_sen.set_index('pathway',inplace=True)
        user_data = (controller.default_path,controller.default_h2e_tede,controller.default_delivery,controller.default_h2t_tedt,controller.default_h2s_teds)

        for p in pathway:
            path_list = controller.default_pathway.loc[p].values.tolist()
            eff,carbon,cost,_,_ = transport.main_fun(path_list,demand,1000*dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,ch,cts,ctd,fpt=fpt,fps=fps,user_data=user_data)
            for term in self.parameters:
                if term == x:
                    if y == 'Landed Cost, $/kg H2':
                        pd_series = pd.Series(cost,index = self.parameters[term], name = p)
                    elif y == 'Carbon Emissions, kg CO2/kg H2':
                        pd_series = pd.Series(carbon,index = self.parameters[term], name = p)
                    elif y == 'Carbon Avoidance, %':
                        if 'CH20' in path_list or 'LNH3' in path_list:
                            pd_series = pd.Series((ngef -carbon/(33.3))/(ngef)*100 ,index = self.parameters[term],name = p)
                        else:
                            pd_series = pd.Series( (gef/35-carbon/(65))/(gef/35)*100 ,index = self.parameters[term],name = p)
                    elif y == 'Carbon Avoidance Cost, $/kg CO2':
                        if 'CH20' in path_list or 'LNH3' in path_list:
                            pd_series = pd.Series((cost/33.3-ngp/1000)/(ngef-carbon/33.3) ,index = self.parameters[term],name = p)
                        else:
                            pd_series = pd.Series( (cost/65-gp/35)/(gef/35-carbon/65),index = self.parameters[term],name = p)
                    elif y == 'HSC penalty, %':
                        pd_series = pd.Series(100/eff*100-100,index = self.parameters[term], name = p)
            self.pathway_sen = self.pathway_sen.append(pd_series,ignore_index=False)

        fig = transport_figure.sensitivity([self.pathway_sen],xlabel=self.terms[x],ylabel=y,size=(6.4,4.8),legend_col=2)
        return fig
                   
    def sensitivity_3d(self,x,y,z,pathway,controller):

        self.parameters = {}
        for term in self.data:   
            self.parameters[term] =  self.data[term][0]
            if term == x:
                diff = self.data[term][2]-self.data[term][1]
                step = diff/100
                self.parameters[term] =  np.arange(self.data[term][1],self.data[term][2]+step,step)  
                (x_size,) = self.parameters[term].shape
                x_term = term
            if term == y:
                diff = self.data[term][2]-self.data[term][1]
                step = diff/100
                self.parameters[term] =  np.arange(self.data[term][1],self.data[term][2]+step,step)  
                (y_size,) = self.parameters[term].shape
                y_term = term
        self.parameters[x_term]=self.parameters[x_term].reshape(x_size,1)-np.zeros((x_size,y_size))
        self.parameters[y_term]=self.parameters[y_term].reshape(1,y_size)-np.zeros((x_size,y_size))                

        h2p,ch,dt,demand,dd,fps,fpt= [self.parameters[i] for i in ['h2p','hef','dt','demand','dd','fps','fpt']]
        lfd,ufd,spd,drd,epd,gefd,effpd,ctd= [self.parameters[i] for i in ['lfd','ufd','spd','drd','epd','gefd','effpd','ctd']]
        lfs,ufs,sps,drs,eps,gefs,effps,cts= [self.parameters[i] for i in ['lfs','ufs','sps','drs','eps','gefs','effps','cts']]
        ngp,ngef,ngefc,gp,gef,gefc = [self.parameters[i] for i in ['ngp','ngef','ngefc','gp','gef','gefc']]
                
        self.pathway_sen = {}
        user_data = (controller.default_path,controller.default_h2e_tede,controller.default_delivery,controller.default_h2t_tedt,controller.default_h2s_teds)
        result_p=False
        for p in pathway:
            path_list = controller.default_pathway.loc[p].values.tolist()
            eff,carbon,cost,_,_ = transport.main_fun(path_list,demand,1000*dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,ch,cts,ctd,fpt=fpt,fps=fps,user_data=user_data)
            if z == 'Landed Cost, $/kg H2':
                self.pathway_sen[p] = cost
            elif z == 'Carbon Emissions, kg CO2/kg H2':
                self.pathway_sen[p] = carbon   
            elif z == 'Carbon Avoidance, %':
                if 'CH20' in path_list or 'LNH3' in path_list:
                    self.pathway_sen[p]= (ngef -carbon/(33.3))/(ngef)*100
                else:
                    self.pathway_sen[p]= (gef/35-carbon/(65))/(gef/35)*100
                result_p = True
            elif z == 'Carbon Avoidance Cost, $/kg CO2':
                if 'CH20' in path_list or 'LNH3' in path_list:
                    self.pathway_sen[p]=  (cost/33.3-ngp/1000)/(ngef-carbon/33.3) 
                else:
                    self.pathway_sen[p]=  (cost/65-gp/35)/(gef/35-carbon/65)
            elif z == 'HSC penalty, %':
                self.pathway_sen[p] = 100/eff*100-100   
        fig = transport_figure.contourf_3d(x=self.parameters[x_term],y=self.parameters[y_term],dict_data=self.pathway_sen,result_p=result_p,xlabel=self.terms[x_term],ylabel=self.terms[y_term],zlabel=z,size=(2.5,2.5),ncols=5,layout_l=[0.1,0.9,0.18,0.9,0.32,0.2])
        return fig

    def sensitivity_3d_compare(self,x,y,z,pathway_dict,controller):

        self.parameters = {}
        for term in self.data:   
            self.parameters[term] =  self.data[term][0]
            if term == x:
                diff = self.data[term][2]-self.data[term][1]
                step = diff/100
                self.parameters[term] =  np.arange(self.data[term][1],self.data[term][2]+step,step)  
                (x_size,) = self.parameters[term].shape
                x_term = term
            if term == y:
                diff = self.data[term][2]-self.data[term][1]
                step = diff/100
                self.parameters[term] =  np.arange(self.data[term][1],self.data[term][2]+step,step)  
                (y_size,) = self.parameters[term].shape
                y_term = term
        self.parameters[x_term]=self.parameters[x_term].reshape(x_size,1)-np.zeros((x_size,y_size))
        self.parameters[y_term]=self.parameters[y_term].reshape(1,y_size)-np.zeros((x_size,y_size))                

        h2p,ch,dt,demand,dd,fps,fpt= [self.parameters[i] for i in ['h2p','hef','dt','demand','dd','fps','fpt']]
        lfd,ufd,spd,drd,epd,gefd,effpd,ctd= [self.parameters[i] for i in ['lfd','ufd','spd','drd','epd','gefd','effpd','ctd']]
        lfs,ufs,sps,drs,eps,gefs,effps,cts= [self.parameters[i] for i in ['lfs','ufs','sps','drs','eps','gefs','effps','cts']]
        ngp,ngef,ngefc,gp,gef,gefc = [self.parameters[i] for i in ['ngp','ngef','ngefc','gp','gef','gefc']]
                
        data = {}
        x = {}
        y = {}
        user_data = (controller.default_path,controller.default_h2e_tede,controller.default_delivery,controller.default_h2t_tedt,controller.default_h2s_teds)
        for k in pathway_dict:
            pathway_sen = {}
            for p in pathway_dict[k]:
                path_list = controller.default_pathway.loc[p].values.tolist()
                eff,carbon,cost,_,_ = transport.main_fun(path_list,demand,1000*dt,dd,lfs,lfd,ufs,ufd,sps,spd,drs,drd,eps,epd,gefs,gefd,effps,effpd,h2p,ch,cts,ctd,fpt=fpt,fps=fps,user_data=user_data)
                if z == 'Landed Cost, $/kg H2':
                    pathway_sen[p] = cost
                elif z == 'Carbon Emissions, kg CO2/kg H2':
                    pathway_sen[p] = carbon  
                elif z == 'Carbon Avoidance, %':
                    if 'CH20' in path_list or 'LNH3' in path_list:
                        pathway_sen[p]= (ngef -carbon/(33.3))/(ngef)*100
                    else:
                        pathway_sen[p]= (gef/35-carbon/(65))/(gef/35)*100
                elif z == 'Carbon Avoidance Cost, $/kg CO2':
                    if 'CH20' in path_list or 'LNH3' in path_list:
                        pathway_sen[p]=  (cost/33.3-ngp/1000)/(ngef-carbon/33.3) 
                    else:
                        pathway_sen[p]=  (cost/65-gp/35)/(gef/35-carbon/65) 
                elif z == 'HSC penalty, %':
                    pathway_sen[p] = 100/eff*100-100   
            data[k] = pathway_sen 
        fig = transport_figure.contourf_3d_compare(x=self.parameters[x_term],y=self.parameters[y_term],data=data,xlabel = self.terms[x_term],ylabel = self.terms[y_term],zlabel = z,size=(3,3))
        return fig

    def save_fig(self, i, controller):
        if i not in self.figure:
            messagebox.showinfo('Warning','Plot First!',parent=self)
            return
        filename = tk.filedialog.asksaveasfilename(title='Save Figure', initialfile='Sensitivity',filetypes=[('PNG','.png')], defaultextension='*.png' ) #,initialdir=initialdir, initialfile=initialfile, 
        if filename != '': 
            self.figure[i].savefig(filename,dpi=100,bbox_inches='tight')


class Learning_Curve(ttk.Frame):
    def __init__(self, parent, controller):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        ttk.Frame.__init__(self,parent,style='SgEC.TFrame')
        
        width = 1280 if parent.winfo_width() <=1280 else parent.winfo_width()
        self.scrollable_frame = misc.ScrollableFrame(self,width, parent.winfo_width(),1500, parent.winfo_height()-10)

        self.frame1 = ttk.LabelFrame(self.scrollable_frame, text='Exponential',style='SgEC.TLabelframe')
        self.frame1.place(x=20,y=10,anchor="nw",width=600, height =600)

        self.F1_label1 = ttk.Label(self.frame1,text='base',style='SgEC2.TLabel')    
        self.F1_label1.grid(column=0, row=0, sticky=tk.W)                
        self.F1_base = tk.DoubleVar()
        self.F1_base.set(1)
        self.F1_entry1 = ttk.Entry(self.frame1,textvariable=self.F1_base,font=self.c_style.f3,width=6)    
        self.F1_entry1.grid(column=0, row=1, sticky=tk.W)  
        self.F1_entry1.bind('<Return>', lambda event:self.draw(controller))    
        
        self.F1_label2 = ttk.Label(self.frame1,text='year0',style='SgEC2.TLabel')    
        self.F1_label2.grid(column=1, row=0, sticky=tk.W)                        
        self.F1_year0 = tk.IntVar()
        self.F1_year0.set(2020)
        self.F1_entry2 = ttk.Entry(self.frame1,textvariable=self.F1_year0 ,font=self.c_style.f3,width=6)    
        self.F1_entry2.grid(column=1, row=1, sticky=tk.W)   
        self.F1_entry2.bind('<Return>', lambda event:self.draw(controller))   

        self.F1_label3 = ttk.Label(self.frame1,text='b',style='SgEC2.TLabel')    
        self.F1_label3.grid(column=2, row=0, sticky=tk.W)                        
        self.F1_b = tk.StringVar()
        self.F1_b.set('-0.04,-0.03')
        self.F1_entry3 = ttk.Entry(self.frame1,textvariable=self.F1_b ,font=self.c_style.f3,width=15)    
        self.F1_entry3.grid(column=2, row=1, sticky=tk.W)  
        self.F1_entry3.bind('<Return>', lambda event:self.draw(controller))   

        self.F1_label4 = ttk.Label(self.frame1,text='year',style='SgEC2.TLabel')    
        self.F1_label4.grid(column=3, row=0, sticky=tk.W)                        
        self.F1_year = tk.StringVar()
        self.F1_year.set('2021-2050')
        self.F1_entry4 = ttk.Entry(self.frame1,textvariable=self.F1_year ,font=self.c_style.f3,width=10)    
        self.F1_entry4.grid(column=3, row=1, sticky=tk.W)  
        self.F1_entry4.bind('<Return>', lambda event:self.draw(controller))   

        self.F1_canvas = tk.Canvas(self.frame1,width=560, height = 500)
        self.F1_canvas.grid(column=0, row=2, sticky=tk.W,columnspan=4)  

        self.frame2 = ttk.LabelFrame(self.scrollable_frame, text='Linear',style='SgEC.TLabelframe')
        self.frame2.place(x=640,y=10,anchor="nw",width=600, height =600)

        self.F2_label1 = ttk.Label(self.frame2,text='base',style='SgEC2.TLabel')    
        self.F2_label1.grid(column=0, row=0, sticky=tk.W)                
        self.F2_base = tk.DoubleVar()
        self.F2_base.set(1)
        self.F2_entry1 = ttk.Entry(self.frame2,textvariable=self.F2_base,font=self.c_style.f3,width=6)    
        self.F2_entry1.grid(column=0, row=1, sticky=tk.W)  
        self.F2_entry1.bind('<Return>', lambda event:self.draw2(controller))  

        self.F2_label2 = ttk.Label(self.frame2,text='year0',style='SgEC2.TLabel')    
        self.F2_label2.grid(column=1, row=0, sticky=tk.W)                        
        self.F2_year0 = tk.IntVar()
        self.F2_year0.set(2020)
        self.F2_entry2 = ttk.Entry(self.frame2,textvariable=self.F2_year0 ,font=self.c_style.f3,width=6)    
        self.F2_entry2.grid(column=1, row=1, sticky=tk.W)   
        self.F2_entry2.bind('<Return>', lambda event:self.draw2(controller))  

        self.F2_label3 = ttk.Label(self.frame2,text='a',style='SgEC2.TLabel')    
        self.F2_label3.grid(column=2, row=0, sticky=tk.W)                        
        self.F2_a = tk.StringVar()
        self.F2_a.set('-0.04,-0.03')
        self.F2_entry3 = ttk.Entry(self.frame2,textvariable=self.F2_a ,font=self.c_style.f3,width=15)    
        self.F2_entry3.grid(column=2, row=1, sticky=tk.W)  
        self.F2_entry3.bind('<Return>', lambda event:self.draw2(controller))  

        self.F2_label4 = ttk.Label(self.frame2,text='year',style='SgEC2.TLabel')    
        self.F2_label4.grid(column=3, row=0, sticky=tk.W)                        
        self.F2_year = tk.StringVar()
        self.F2_year.set('2021-2050')
        self.F2_entry4 = ttk.Entry(self.frame2,textvariable=self.F2_year ,font=self.c_style.f3,width=10)    
        self.F2_entry4.grid(column=3, row=1, sticky=tk.W)  
        self.F2_entry4.bind('<Return>', lambda event:self.draw2(controller))  

        self.F2_canvas = tk.Canvas(self.frame2,width=560, height = 500)
        self.F2_canvas.grid(column=0, row=2, sticky=tk.W,columnspan=4)  

        self.draw(controller)
        self.draw2(controller)
        
    def draw(self,controller):
        try: 
            self.canvas1_figure.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  
        
        base = self.F1_base.get()
        year0= self.F1_year0.get()
        b = self.F1_b.get().split(',')
        year = self.F1_year.get().split('-')
        begin_year,end_year=int(year[0]),int(year[1])

        if end_year < begin_year :
            messagebox.showinfo('Warning',"End year can not be smaller than begin year.")   
            return                  
        xx=np.arange(year0,begin_year+ 1,1) 
        x=np.arange(begin_year,end_year+ 1,1)

        def funcb(x, b):
            return base*(1+b)**(x-year0)  
        
        self.figure1, self.ax1 = plt.subplots(nrows=1, ncols=1,figsize=(580/100,500/100),sharex=True)       
        for n in b:
            self.ax1.plot(xx,funcb(xx,float(n)),'r--')
            self.ax1.plot(x,funcb(x,float(n)),'g--')
            equation = '{base}*(1+{b})^(x-{year0})'.format(base='%.1f' % base,b='%.4f' % float(n),year0='%.0f' % year0)
            (m,)=x.shape
            self.ax1.text(x[m//2],funcb(x[m//2],float(n)),equation,va="top",ha="right")
            
        self.canvas1_figure=FigureCanvasTkAgg(self.figure1,self.F1_canvas)
        self.canvas1_figure.draw()
        self.canvas1_figure.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
        
    def draw2(self,controller):
        try: 
            self.canvas2_figure.get_tk_widget().pack_forget()
        except AttributeError: 
            pass  
        
        base = self.F2_base.get()
        year0= self.F2_year0.get()
        a = self.F2_a.get().split(',')
        year = self.F2_year.get().split('-')

        begin_year,end_year=int(year[0]),int(year[1])

        if end_year < begin_year :
            messagebox.showinfo('Warning',"End year can not be smaller than begin year.")   
            return                  
        xx=np.arange(year0,begin_year+ 1,1) 
        x=np.arange(begin_year,end_year+ 1,1)

        def funcb(x, a):
            return base+a*(x-year0)  
        
        self.figure2, self.ax2 = plt.subplots(nrows=1, ncols=1,figsize=(580/100,500/100),sharex=True)       
        
        for n in a:
            self.ax2.plot(xx,funcb(xx,float(n)),'r--')
            self.ax2.plot(x,funcb(x,float(n)),'g--')
            equation = '{base}+{a}*(x-{year0})'.format(base='%.1f' % base,a='%.4f' % float(n),year0='%.0f' % year0)
            (m,)=x.shape
            self.ax2.text(x[m//2],funcb(x[m//2],float(n)),equation,va="top",ha="right")
            
        self.canvas2_figure=FigureCanvasTkAgg(self.figure2,self.F2_canvas)
        self.canvas2_figure.draw()
        self.canvas2_figure.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,expand=1)
    

if __name__ == "__main__": 
    app=AppGUI_tool() 
    app.mainloop()  