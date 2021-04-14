#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Define Login Interface as a class

Two main functions: user login in and register

"""

from __future__ import print_function  
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
import os
import pathlib
import sys
import hashlib
# Third party
import pandas as pd
import numpy as np

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import gui
from core import custom
from core import miscellaneous as misc

docs_dir = BASE_DIR/"docs"
docs_dir_figure = docs_dir/"figure"
docs_dir_password = docs_dir/"password"

user_home = pathlib.Path(os.path.expanduser('~')) # find user_home dir
docs_dir_user =  user_home / "HEART"  # add a file named HEART
try:
    os.mkdir(docs_dir_user)
except FileExistsError:
    pass

class Login(tk.Tk):
    def __init__(self,*args,**kwargs):
        """
        Initialize root. 
        """

        tk.Tk.__init__(self, *args, **kwargs)
        tk.Tk.geometry(self,"450x300") 
        tk.Tk.title(self,"HEART")
        tk.Tk.config(self,bg='white')
        tk.Tk.resizable(self,width=False, height=False)  

        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        self.read_user()
        self.login_gui()

    def read_user(self):
        """
        Get user ID and password information
        """   

        self.db=pd.read_csv(docs_dir_password / 'UserPassword.csv')    
        self.db = self.db.set_index('User_ID',drop=True)
        self.user_id = self.db.index.tolist()        
        
    def login_gui(self):   
        """
        Add widgets, including logos, labels and entries for ID and passwords. 
        """    

        self.logo_image_file = tk.PhotoImage(file=docs_dir_figure / 'Welcome.png') 
        self.logo = ttk.Label(self,image=self.logo_image_file,style='SgEC2.TLabel')  
        self.logo.place(x=225,y=0,anchor="n")
        
        self.label_account = ttk.Label(self, text='User ID: ',style='SgEC2.TLabel')
        self.label_password = ttk.Label(self, text='Password: ',style='SgEC2.TLabel')
        self.input_account = ttk.Entry(self,font=self.c_style.f3)
        self.input_password = ttk.Entry(self, show='*',font=self.c_style.f3)
        self.input_password.bind('<Return>',lambda event:self.user_login(event))
        self.login_button = ttk.Button(self, command = self.user_login, text = "Login",style = 'SgEC1.TButton')
        self.sign_up_button = ttk.Button(self, command = self.sign_up, text = "Sign up",style = 'SgEC1.TButton')
        self.label_account.place(x=70, y= 160, anchor = 'nw')
        self.input_account.place(x=170, y=160, anchor = 'nw', width=200)        
        self.label_password.place(x=70, y= 200, anchor = 'nw')        
        self.input_password.place(x=170, y=200, anchor = 'nw', width=200)
        
        self.login_button.place(x=215, y=250, anchor = 'ne',width=100)
        self.sign_up_button.place(x=235, y=250, anchor = 'nw',width=100)
                        
    def sign_up(self):
        """
        Add user id and password to databank.

        Check whether id and password are provieded first.
        Then, check if the id is in the databank.
        """   
        user_id=self.input_account.get()
        password=self.input_password.get()

        if user_id == '' or password == '':        
            tk.messagebox.showinfo(title='SgECH2Tool', message='ID or password is blank.') 
            return             
                    
        password_md5 = get_md5(password)
        exist,_,_ = self.verifyAccount(user_id,password_md5)
        
        if user_id != '' and password != '':  
            if exist == True:
                tk.messagebox.showinfo(title='SgECH2Tool', message=user_id +' exists!')
            else:
                self.db.loc[user_id] = [password_md5,'User']
                self.db.to_csv(docs_dir_password / 'UserPassword.csv')
                tk.messagebox.showinfo(title='SgECH2Tool', message='Done! Welcome, ' + user_id)
                # misc.send_mail(user_id)
    
    def user_login(self,*arg):    
        """
        Check if user ID and password are matched.

        Check whether id and password are provieded first.
        Then checked if user ID in the databank, if password is correct
        Creat main APP according to user ID type.
        """                 

        user_id = self.input_account.get()
        password = self.input_password.get()
        if user_id == '' or password == '':        
            tk.messagebox.showinfo(title='SgECH2Tool', message='ID or password is blank.')
            return

        password_md5 = get_md5(password)   
        if user_id != '' and password != '':  
            exist, access, id_type = self.verifyAccount(user_id,password_md5)
        
            if exist == True and access == True:
                if id_type == 'Admin':                    
                    self.destroy()
                    creat_path(user_id)
                    app=gui.AppGUI(user_id,id_type)  
                    tk.messagebox.showinfo(title='SgECH2Tool', message='Welcome!\n' + 'Administrator: ' + user_id)
                    app.mainloop() 
                else:
                    self.destroy()
                    creat_path(user_id)
                    app=gui.AppGUI(user_id,id_type)  
                    tk.messagebox.showinfo(title='SgECH2Tool', message='Welcome!\n' + user_id)
                    app.mainloop() 
            elif exist == True and access == False:
                tk.messagebox.showinfo(title='SgECH2Tool', message='Wrong password!\nPlease try again!')
            elif exist == False:
                tk.messagebox.showinfo(title='SgECH2Tool', message='User does not exit!')
                
    def verifyAccount(self,user_id,password):
        """
        Check if user ID and password are matched.

        Check whether id and password are provieded first.
        Then checked if user ID in the databank, if password is correct
        Creat main APP according to user ID type.
        """           
        exist = False
        access = False
        id_type = ''
        if user_id in self.user_id:
            exist = True
            if self.db.loc[user_id][0] == password:
                access = True
                id_type = self.db.loc[user_id][1]
        return exist,access,id_type
        
def get_md5(str):
    """
    Convert password to md5
    """

    str = str + 'hydrogen'    
    return hashlib.md5(str.encode('utf-8')).hexdigest()

def creat_path(user_id):
    """
    Creat a path for the user. Check if the path exists first.
    """     

    user_dir =  docs_dir_user/user_id
    isExists=pathlib.Path.exists(user_dir)
    if not isExists:
        '''
        os.mkdir(path) vs os.makedirs(path)   os.mkdir works only when the parent path exits.
        '''
        os.mkdir(user_dir) 

def main():    
    L = Login()
    L.mainloop()
    
if __name__ == '__main__':       
    main()