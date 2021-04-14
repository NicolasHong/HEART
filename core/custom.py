# -*- coding: utf-8 -*-
"""
Customize fonts and styles
"""
from __future__ import print_function   
# Standard library
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
import re
import os
import pathlib
import sys
# Third party
import numpy as np
import pandas as pd

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))

docs_dir = BASE_DIR / "docs"

class C_Style(object):
    def __init__(self):
        self.f1=tkFont.Font(family='Calibri', size=25, weight='bold')   #Title       
        self.f2=tkFont.Font(family='Calibri', size=15, weight='bold')   #Tab, Frame 
        self.f3=tkFont.Font(family='Calibri', size=15, weight='normal') #Content
        self.f4=tkFont.Font(family='Calibri', size=10, weight='normal')
        self.f5=tkFont.Font(family='Calibri', size=12, weight='normal')

    def ttk_style(self):
        self.customed_style = ttk.Style()
        self.customed_style.configure('SgEC1.TNotebook.Tab', padding=[1, 1],font=self.f2, foreground='seagreen',background='white', width=25,height=3)        
        self.customed_style.configure('SgEC1.TNotebook', tabposition='c')   #, background='white' 
        self.customed_style.configure('SgEC2.TNotebook.Tab', padding=[1, 1],font=self.f2, foreground='darkslategray',background='white', width=25,height=3)        
        self.customed_style.configure('SgEC2.TNotebook', tabposition='c')   #, background='white' 
        self.customed_style.configure('SgEC3.TNotebook.Tab', padding=[1, 1],font=self.f2, foreground='royalblue',background='white', width=50,height=3)        
        self.customed_style.configure('SgEC3.TNotebook', tabposition='c')   #, background='white' 
        self.customed_style.configure('SgEC.TFrame',font=self.f3,background='white')
        self.customed_style.configure('SgEC.TLabelframe.Label',font=self.f2,background='white')
        self.customed_style.configure('SgEC.TLabelframe',      font=self.f2,background='white')
        self.customed_style.configure('SgEC.TCombobox',font=self.f3,background='white')
        self.customed_style.configure('SgEC.TCheckbutton',font=self.f3,background='white')   
        self.customed_style.configure('SgEC2.TCheckbutton',font=self.f5,background='white')       
        self.customed_style.configure('SgEC.Treeview',        font=self.f3, rowheight=25,background='white')        
        self.customed_style.configure('SgEC.Treeview.Heading',font=self.f3, rowheight=25,background='white')       #rowheight does's work   
        # self.customed_style.layout("SgEC.Treeview", [('SgEC.Treeview.treearea', {'sticky': 'nswe'})]) # remove border
        self.customed_style.configure('SgEC.TCombobox',font=self.f3, foreground='black', background='white')    #font doesn't work
        self.customed_style.configure('SgEC.TRadiobutton',font=self.f3, foreground='black', background='white')            
        self.customed_style.configure('SgEC1.TLabel',font=self.f1, foreground='black',background='white')
        self.customed_style.configure('SgEC1_r.TLabel',font=self.f1, foreground='red',background='white')
        self.customed_style.configure('SgEC2.TLabel',font=self.f3, foreground='black',background='white') 

        self.customed_style.configure('SgEC3.TLabel',font=self.f2, foreground='red',background='white') 
        self.customed_style.configure('SgEC4.TLabel',font=self.f2, foreground='red',background='light gray') 
        self.customed_style.configure('SgEC5.TLabel',font=self.f2, foreground='navy',background='white') 
        self.customed_style.configure('SgEC6.TLabel',font=self.f5, foreground='black',background='white') 

        self.customed_style.configure('SgEC1.TEntry',font=self.f5, foreground='red',background='white',borderwidth=5) 
        # self.customed_style.configure('SgEC1.TButton',font=self.f3, foreground='black',background='white') 
        # self.customed_style.configure('SgEC2.TButton',font=self.f4, foreground='black',background='white') 
        # self.customed_style.configure('SgEC3.TButton',font=self.f5, foreground='black',background='white') 

        self.customed_style.map("SgEC1.TButton",
            foreground=[('pressed', 'red'), ('active', 'blue')],
            background=[('pressed', '!disabled', 'black'), ('active', 'white')],
            font=[('', self.f3), ('active', self.f3)],
            # family=[('','Calibri')]
            )  
        self.customed_style.map("SgEC2.TButton",
            foreground=[('pressed', 'red'), ('active', 'blue')],
            background=[('pressed', '!disabled', 'black'), ('active', 'white')],
            font=[('', self.f4), ('active', self.f4)],
            # family=[('','Calibri')]
            )  
        self.customed_style.map("SgEC3.TButton",
            foreground=[('pressed', 'red'), ('active', 'blue')],
            background=[('pressed', '!disabled', 'black'), ('active', 'white')],
            font=[('', self.f5), ('active', self.f5)],
            # family=[('','Calibri')]
            )  
        self.customed_style.map("SgEC4.TButton",
            foreground=[('pressed', 'red'), ('active', 'blue')],
            background=[('pressed', '!disabled', 'black'), ('active', 'white')],
            font=[('', self.f2), ('active', self.f2)],
            # family=[('','Calibri')]
            )  

        # self.customed_style.configure('.', font=self.f3, background='white')
        
if __name__ == "__main__":        
    pass