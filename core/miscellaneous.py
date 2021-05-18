# -*- coding: utf-8 -*-
"""
Miscellaneous functions and classes for others to use
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
import math
import re
import time
import os
import shutil
import pathlib
import sys
import zipfile
import tarfile
import gzip
from functools import wraps
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
# Third party
import numpy as np
import pandas as pd
import xlrd

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import custom
from core import tree

docs_dir = BASE_DIR / "docs"
docs_dir_default = docs_dir / "default"
docs_dir_default_basic = docs_dir_default /"basic_information"
         
def read_set(filename):
    """
    Read 'Set' from a csv file, given by filename
    """

    default_sets=pd.read_excel(filename,engine='openpyxl')

    default_sets_c=default_sets['country']
    default_sets_g=default_sets['location']
    default_sets_p=default_sets['production']
    default_sets_e=default_sets['energy']
    default_sets_i=default_sets['form']
    default_sets_t=default_sets['year']
    default_sets_d=default_sets['demand']
    default_sets_ng=default_sets['ng']
    default_sets_coal=default_sets['coal']
    default_sets_biomass=default_sets['biomass']
    default_sets_lcoe=default_sets['lcoe']    
    default_c_b=pd.notnull(default_sets_c)    
    default_c=[]   
    default_g_b=pd.notnull(default_sets_g)
    default_g=[]       
    default_p_b=pd.notnull(default_sets_p)
    default_p=[]
    default_e_b=pd.notnull(default_sets_e)
    default_e=[]   
    default_i_b=pd.notnull(default_sets_i)
    default_i=[] 
    default_t_b=pd.notnull(default_sets_t)
    default_t=[]        
    default_d_b=pd.notnull(default_sets_d)
    default_d=[]    
    default_ng_b=pd.notnull(default_sets_ng)
    default_ng=[] 
    default_coal_b=pd.notnull(default_sets_coal)
    default_coal=[] 
    default_biomass_b=pd.notnull(default_sets_biomass)
    default_biomass=[] 
    default_lcoe_b=pd.notnull(default_sets_lcoe)
    default_lcoe=[]        
    def hahaha(sets,b_l,l):
        for i in range(len(sets)):
            if b_l[i] == True:
                l.append(sets[i])
            else:
                pass
        return l  
    default_c = hahaha(default_sets_c,default_c_b,default_c)       
    default_g = hahaha(default_sets_g,default_g_b,default_g)       
    default_p = hahaha(default_sets_p,default_p_b,default_p)       
    default_e = hahaha(default_sets_e,default_e_b,default_e)       
    default_i = hahaha(default_sets_i,default_i_b,default_i)       
    for i in range(len(default_sets_t)):
        if default_t_b[i] == True:
            default_t.append(int(default_sets_t[i]))
        else:
            pass  
    default_d = hahaha(default_sets_d,default_d_b,default_d)       
    default_ng = hahaha(default_sets_ng,default_ng_b,default_ng)       
    default_coal = hahaha(default_sets_coal,default_coal_b,default_coal)       
    default_biomass = hahaha(default_sets_biomass,default_biomass_b,default_biomass)       
    default_lcoe = hahaha(default_sets_lcoe,default_lcoe_b,default_lcoe)       
                          
    return default_c,default_g,default_p,default_e,default_i,default_t,default_d,default_ng,default_coal,default_biomass,default_lcoe

def read_green_gray_blue(filename):
    """
    Read green, gray, blue H2 production technologies and resources.
    """

    data = read_set(docs_dir_default_basic / 'DefaultSets.xlsx')
    default_p = data[2]
    default_e = data[3]
    graybluegreen = pd.read_excel(filename,engine='openpyxl')

    graylist = graybluegreen['gray'].tolist() 
    bluelist = graybluegreen['blue'].tolist()
    greenlist = graybluegreen['green'].tolist()    
    grayp=[]
    bluep=[]
    greenp=[]
    for i in range(len(default_p)):
        if default_p[i] in graylist:
            grayp.append(i)
        if default_p[i] in bluelist:
            bluep.append(i)    
        if default_p[i] in greenlist:
            greenp.append(i)   
    graye=[]
    bluee=[]
    greene=[]
    for i in range(len(default_e)):
        if default_e[i] in graylist:
            graye.append(i)
        if default_e[i] in bluelist:
            bluee.append(i)    
        if default_e[i] in greenlist:
            greene.append(i) 
    return grayp,bluep,greenp,graye,bluee,greene

 
def read_csv(filename,method=1,index=1,default=None): 
    """
    Read data from filename. 
    method = 1, do not combine columns
    method = 2, combine columns
    
    When file does not exist, return default.
    Default as None because no default data is required when loading default data.
    """
    
    if pathlib.Path.exists(filename) == False:
        default_blank = default.drop(default.index,axis=0)
        return default_blank
    pd_data =pd.read_csv(filename) 

    if method == 1:
        pd_data = pd_data.set_index(pd_data.columns.tolist()[0:index],drop=True)  
    elif method == 2 and index > 1:
        f_col = pd_data.columns.tolist()[0]
        for i in range(index-1):
            pd_data.iloc[:,0] = pd_data.iloc[:,0] + '_'+ pd_data.iloc[:,i+1]
            col_new = f_col + '_'+ pd_data.columns.tolist()[i+1] 
        for i in range(index-1):
            col_d = pd_data.columns.tolist()[i+1]
            pd_data = pd_data.drop(columns= col_d)
        pd_data = pd_data.rename(columns={f_col:col_new})
        pd_data = pd_data.set_index(col_new,drop=True)          
    
    return pd_data 


def read_excel(filename,sheet_name=0,method=1,index=1,default=None): 
    """
    Read data from filename. 
    method = 1, do not combine columns
    method = 2, combine columns
    
    When file does not exist, return default.
    Default as None because no default data is required when loading default data.
    """
    
    if pathlib.Path.exists(filename) == False:
        default_blank = default.drop(default.index,axis=0)
        return default_blank
    pd_data =pd.read_excel(filename,sheet_name=sheet_name,engine='openpyxl') 
    if method == 1:
        pd_data = pd_data.set_index(pd_data.columns.tolist()[0:index],drop=True)  
    elif method == 2 and index > 1:
        f_col = pd_data.columns.tolist()[0]
        for i in range(index-1):
            pd_data.iloc[:,0] = pd_data.iloc[:,0] + '_'+ pd_data.iloc[:,i+1]
            col_new = f_col + '_'+ pd_data.columns.tolist()[i+1] 
        for i in range(index-1):
            col_d = pd_data.columns.tolist()[i+1]
            pd_data = pd_data.drop(columns= col_d)
        pd_data = pd_data.rename(columns={f_col:col_new})
        pd_data = pd_data.set_index(col_new,drop=True)          
    
    return pd_data 

def get_lf_ndarray(columns,lf):
    """
    Find columns, whose name include capex.
    Then create a location factor ndarray.
    """

    n = len(columns)
    lfnp = np.ones((n,))
    for i,v in enumerate(columns):
        if 'capex' in v:
            lfnp[i] = lf
    return lfnp

def round_df(df,d):
    """
    Round dataframe df accorading d.
    If d is a list, then round up df correspondingly. 
    """

    df = df.loc[:,:].astype(float)
    columns = df.columns.tolist()
    n = len(columns)
    if isinstance(d,list): # d is list
        while len(d)<n:
            d.append(None)
        d_list = d
        decimals = pd.Series(d_list,index=columns)
        decimals = decimals.dropna()
        decimals = decimals[:].astype(int)
        df = df.round(decimals)
    else:     # d is int
        df = df.round(d)
    return df

def list_index(l,sub_l):
    res = []
    for i in sub_l:
        res.append(l.index(i))
    return res

def delivery_mode(form):
    if form.endswith('S'):
        return 'ship'
    elif form.endswith('P'):
        return 'pipe' 
    elif form.endswith('T'):
        return 'truck'

def search_default_lf(user_df,index_list,default_df,user_pr,default_val):
    columns_list = default_df.columns.tolist()
    if user_df.empty != True: #user_df.values != []
        diff = list(set(user_df.index.tolist()).difference(set(index_list)))
        user_df = user_df.drop(diff,axis=0)    
    new_index = list(set(index_list).difference(set(user_df.index.tolist())))
    for n in new_index:
        temp =tuple(n.split('_'))
        g = temp[0]
        i_ii = temp[1]
        if len(temp)>2:
            for k in temp[2:]:
                i_ii = i_ii + '_' + k
        lf = user_pr.loc[(g,'LF')][0] 
        lfnp = get_lf_ndarray(columns_list,lf)
        try:
            teda = default_df.loc[i_ii]
            user_df = user_df.append(pd.Series(teda*lfnp,name=n),ignore_index=False)   
        except KeyError:
            user_df = user_df.append(pd.Series(np.ones(len(columns_list))*default_val,index=columns_list,name=n),ignore_index=False)   
            text =  n + ' is not in "Terminal" data bank. Please provide"'
            messagebox.showinfo('Warning',text)    
    return user_df

def find_default(user_df,index_list,g_country,default_df,columns_list=None,default_val=None,index_name=None):
    """
    Serach data for user_df 's index_list from default_df.
    columns_list is the user_df 's columns. Since user_df may be empty, columns_list has to be provided.
    default_val is default value, if not found in default_df
    index_name is user_df 's index name. 
    """
    if columns_list == None:
        columns_list = default_df.columns.tolist()
    #remove the deleted items from user data 
    old_index_list = [i[0] for i in user_df.index.tolist()]
    if user_df.empty != True:
        diff = list(set(old_index_list).difference(set(index_list)))
        if diff != []:
            diff_index = user_df.loc[pd.IndexSlice[diff,:],:].index
            user_df = user_df.drop(diff_index,axis=0)
    #find new index
    new_index = list(set(index_list).difference(set(old_index_list)))
    if new_index != []:
        for k in new_index:
            try:
                new = default_df.loc[pd.IndexSlice[k,:],columns_list]
            except KeyError:
                k_g = g_country.loc[k,'country']
                try:
                    new = default_df.loc[pd.IndexSlice[k_g,:],columns_list]
                    new = new.rename(index={k_g:k})
                except KeyError:
                    new = default_df.loc[pd.IndexSlice['Default',:],columns_list]
                    new = new.rename(index={'Default':k})
            user_df = user_df.append(new,ignore_index=False)     
    return user_df  

def search_default(user_df,index_list,default_df,columns_list,default_val,index_name):
    """
    Serach data for user_df 's index_list from default_df.
    columns_list is the user_df 's columns. Since user_df may be empty, columns_list has to be provided.
    default_val is default value, if not found in default_df
    index_name is user_df 's index name. 
    """

    #remove the deleted items from user data 
    if user_df.empty != True:
        diff = list(set(user_df.index.tolist()).difference(set(index_list)))
        user_df = user_df.drop(diff,axis=0)
    
    #find new index
    new_index = list(set(index_list).difference(set(user_df.index.tolist())))
    if new_index != []:
        try: #if new index is all in default data bank and columns_list is within the range.
            user_df = user_df.append(default_df.loc[new_index,columns_list],ignore_index=False)
        except KeyError: # if one of index is not in the data bank or columns_list is out of the range.
            new_df = pd.DataFrame(columns=columns_list,index=new_index)
            new_df.index.name=index_name
            default_columns = default_df.columns.tolist()
            default_index = default_df.index.tolist()
            col_inter = list(set(columns_list).intersection(set(default_columns)))
            ind_inter = list(set(new_index).intersection(set(default_index)))
            diff_inter = list(set(new_index).difference(set(default_index)))
            new_df.loc[ind_inter,col_inter]=default_df.loc[ind_inter,col_inter] # first step is to get data exits in default databank
            new_df.loc[diff_inter,columns_list]=default_val # second step is to add rows for index which doesn't exist in default databank.
            if not isinstance(default_val,list): # The third step is add default data for columns which are out of the range (only for column as years)
                f = lambda x: x.dropna()[-1]
                fill_val = new_df.apply(f,axis=1)
                fill_val.fillna(default_val)
                new_df = new_df.T.fillna(fill_val.to_dict()).T  # Currently only can fill with dict/Series column by column
            user_df = user_df.append(new_df,ignore_index=False)
    return user_df  


def copy_default(user_df,index_list,gcountry,clocation):
    """
    Cope data for user_df 's index_list from 
    """
    #find new index
    diff = list(set(index_list).difference(set(user_df.index.tolist())))
    diff_t =diff[0].split('_')
    if len(diff_t)>1:
        g = diff_t[0]
        k = diff_t[1]
    else:
        g = diff_t[0]
    country = gcountry.loc[g,'country']
    location = clocation[country][0]
    
    if len(diff_t)>1:
        g_k = location + '_' + k 
    else:
        g_k = location
    ref = user_df.loc[g_k] # ref is a Serie
    ref = ref.rename(diff[0])
    user_df = user_df.append(ref,ignore_index=False)
    return user_df  

def update_by_columns(user_df,to_add,default_df,default_val):
    """ 
    update user_df for new columns (to_add) from default_df.
    default_val is default value, if not found in defalut_df.

    This function will be called when analysis years are revised. e.g. 2050 to 2060. All parameters are required to updated to include 2051-2060.
    """

    new = user_df.columns.tolist() + to_add
    user_df = user_df.reindex(columns=new)
    index= user_df.index.tolist()
    default_columns = default_df.columns.tolist()
    default_index = default_df.index.tolist()
    col_inter = list(set(to_add).intersection(set(default_columns)))
    ind_inter = list(set(index).intersection(set(default_index)))
    user_df.loc[ind_inter,col_inter]=default_df.loc[ind_inter,col_inter]        

    if isinstance(default_val,list):
        user_df.loc[:,to_add]=default_val
    else:
        f = lambda x: x.dropna()[-1]
        fill_val = user_df.apply(f,axis=1)
        fill_val.fillna(default_val)
        user_df = user_df.T.fillna(fill_val.to_dict()).T  # Currently only can fill with dict/Series column by column
    return user_df  

def tuple_list_to_df(l,name_l):
    df = pd.DataFrame(index=pd.MultiIndex.from_tuples(l, names=name_l))
    return df

def list_to_df(l,name='indexname'):
    df = pd.DataFrame(columns=[name])
    df.set_index(name,inplace=True)  
    for m in l:
        newpd = pd.DataFrame({name:[m]})
        newpd.set_index(name,inplace=True)   
        df = df.append(newpd)
    return df

def i_ii_dict(i_ii):
    r_dict = {}
    for m in i_ii:
        i,ii = m.split('_')
        if i not in r_dict:
            r_dict[i] = [ii]
        else:
            temp = r_dict[i]
            temp.append(ii)
            r_dict[i] = temp
    return r_dict

def h2_eq_f(carrier):
    if 'MCH' in carrier: #
        return 0.178
    elif 'NH3' in carrier:
        return 0.061
    elif 'CH3OH' in carrier:
        return 0.126
    else:
        return 1
        
def h2_eq(h2,carrier):
    if 'MCH' in carrier: #
        new = h2 / 0.178
    elif 'NH3' in carrier:
        new = h2 / 0.061
    elif 'CH3OH' in carrier:
        new = h2 / 0.126
    else:
        new = h2
    return new

def remove_nan(l):
    if isinstance(l,list):
        arr = np.array(l)
    else:
        arr = l
    new_arr = arr[~np.isnan(arr)]
    new_l = new_arr.tolist()
    return new_l

def remove_none(arr):
    """
    remove 'None' from arr
    """

    ind = np.where(arr == 'None')
    new_arr = np.delete(arr,ind)
    return new_arr

def split_by_(data):
    """
    split data, whose form is a_b_c, to a, b, c
    """

    if isinstance(data,list):
        l = np.array(list(np.char.split(data,'_')))
        a = l[:,0]
        b = l[:,1]
        c = l[:,2]
    else:
        a,b,c = data.split('_')
    return a,b,c

def split_cpe(cpe):
    """
    split cpe, whose form is c_p_e, to c, p, and e.
    then return c, p, e, pe, and ce
    """

    if isinstance(cpe,list):
        l = np.array(list(np.char.split(cpe,'_')))
        l.astype('str')
        c = l[:,0]
        p = l[:,1]
        e = l[:,2]
        pe = np.char.add(np.char.add(p,'_'),e)
        ce = np.char.add(np.char.add(c,'_'),e)
    else:
        c,p,e = cpe.split('_')
        pe = p + '_' + e
        ce= c + '_' + e
    return c,p,e,pe,ce

def rewrite_txt(filename,new):  
    """
    clean filename(txt) and write new
    """

    f=open(filename, "w+")  # w+ read and wirte, when file doesn't exist, create new one.
    f.truncate()
    f.write(new)

def read_txt(filename): 
    """
    read filename (txt) from beginning
    """
    f=open(filename, "r+") # read from beginning 
    content = f.readline()
    return content

def import_file(initialdir,initialfile,filetypes=[('Excel','*.csv')],method=1,index=1):
    """
    import initalfile file from initaldir as df. 
    return True and df, if loaded. 
    """

    selected = tk.filedialog.askopenfile(title='Please choose a file', initialdir=initialdir, initialfile=initialfile, filetypes=filetypes) 
    if selected != None:
        df =pd.read_csv(selected)
        df = df.set_index(df.columns.tolist()[0:index],drop=True) 
        return True,df      
    return False,None 

def create_dir(source_dir):
    """
    create path for user.
    check existence first.
    return path.
    """

    basic_information = source_dir/"basic_information"
    h2_production = source_dir/"h2_production"
    h2_demand = source_dir/"h2_demand"
    h2_transport = source_dir/"h2_transport"
    optimization = source_dir/"optimization"
    tool = source_dir/"tool" 

    try:
        os.mkdir(basic_information)
    except FileExistsError:
        pass
    try:
        os.mkdir(h2_production)
    except FileExistsError:
        pass
    try:
        os.mkdir(h2_demand)
    except FileExistsError:
        pass        
    try:
        os.mkdir(h2_transport)
    except FileExistsError:
        pass
    try:
        os.mkdir(optimization)   
    except FileExistsError:
        pass     
    try:
        os.mkdir(tool)
    except FileExistsError:
        pass
    return basic_information,h2_production,h2_demand,h2_transport,optimization,tool

def remove_all_file(source_dir):
    """
    remove all existing files in source_dir.
    """

    for parent, dirnames, filenames in os.walk(source_dir, topdown=False):
        for name in filenames:
            try:
                os.remove(os.path.join(parent, name))
            except PermissionError:
                messagebox.showinfo('Warning','PermissionError') 
        for name in dirnames:
            try:
                # os.rmdir(os.path.join(parent, name)) 
                shutil.rmtree(os.path.join(parent, name), ignore_errors=True)
            except PermissionError:
                messagebox.showinfo('Warning','PermissionError') 
                
def pack(source_dir,output_filename):
    """
    pack all file in source_dir as output_filename
    Three options are available. 
    """

    file_type = os.path.splitext(output_filename)[-1]
    if file_type == '.zip':
        make_zip(source_dir,output_filename)
    elif file_type == '.tar':
        make_tar(source_dir,output_filename)
    elif file_type == '.gz':
        make_targz(source_dir,output_filename)  
    else:
        messagebox.showinfo('Warning','Unsupported file!')    

def make_zip(source_dir,output_filename):
    zipf = zipfile.ZipFile(output_filename, 'w')
    pre_len = len(str(source_dir))
    for parent, _, filenames in os.walk(source_dir): #_ is dirnames
        for filename in filenames:
            pathfile = os.path.join(parent, filename)
            arcname = pathfile[pre_len:].strip(os.path.sep)   #相对路径
            zipf.write(pathfile, arcname)
    zipf.close()    

def make_tar(source_dir,output_filename ):
    with tarfile.open(output_filename, "w:") as tar:
        tar.add(source_dir, arcname=os.path.basename(source_dir))

def make_targz(source_dir,output_filename ):
    with tarfile.open(output_filename, "w:gz") as tar:
        tar.add(source_dir, arcname=os.path.basename(source_dir))

def unpack(source_filename,output_dir):
    """
    unpack compressed source_filename to output_dir
    """

    file_type = os.path.splitext(source_filename)[-1]
    if file_type == '.zip':
        un_zip(source_filename,output_dir)
    elif file_type == '.tar' or '.gz':
        un_tar(source_filename,output_dir)
    else:
        messagebox.showinfo('Warning','Unsupported file!')

def un_zip(source_filename,output_dir):
    zip_file = zipfile.ZipFile(source_filename)
    for names in zip_file.namelist():
        zip_file.extract(names,output_dir)
    zip_file.close()

def un_tar(source_filename,output_dir):
    tar = tarfile.open(source_filename)
    for name in tar.getnames():
        tar.extract(name, output_dir)
    tar.close()    

def save_fig(event,figure,dir,initialfile=''):
    """
    A callback function to save figure to anywhere as anyname. 
    event can be '', if it is not triggered. 
    """

    filename = tk.filedialog.asksaveasfilename(title='Save Figure', initialdir=dir,initialfile=initialfile,filetypes=[('PNG','.png')], defaultextension='*.png' ) #,initialdir=initialdir, initialfile=initialfile, 
    if filename != '': 
        figure.savefig(filename,dpi=100,bbox_inches='tight')

class ScrollableFrame(ttk.Frame):
    def __init__(self, parent, *args, **kwargs):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()
        self.w_actual,self.w_display, self.h_actual, self.h_display = args
        self.canvas = tk.Canvas(parent,bg='white')
        self.y_scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.canvas.yview)
        self.x_scrollbar = ttk.Scrollbar(parent, orient="horizontal", command=self.canvas.xview)
        ttk.Frame.__init__(self,self.canvas,style='SgEC.TFrame')
        self.config(width=self.w_actual,height=self.h_actual)
        self.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas.create_window((0, 0), window=self, anchor="nw")
        self.canvas.configure(yscrollcommand=self.y_scrollbar.set,xscrollcommand=self.x_scrollbar.set)
        self.canvas.place(x=0,y=0,width=self.w_display,height=self.h_display)
        if self.h_display < self.h_actual:
            self.y_scrollbar.pack(side="right", fill="y")
        if self.w_display < self.w_actual:
            self.x_scrollbar.pack(side=tk.BOTTOM,fill=tk.X)

    def refresh_canvas(self,new_w,new_h):
        """
        When the size  of root changes, the size of canvas and frames should be changed accordingily. 
        """
        self.canvas.place(x=0,y=0,width=new_w,height=new_h)
        if new_w <1280:
            self.config(width=1280)
        if new_h < self.h_actual:
            self.y_scrollbar.pack(side="right", fill="y")
        else:
            try:
                self.y_scrollbar.pack_forget()
            except AttributeError:
                pass
        if new_w < self.w_actual:
            self.x_scrollbar.pack(side=tk.BOTTOM,fill=tk.X)
        else:
            try:
                self.x_scrollbar.pack_forget()
            except AttributeError:
                pass

class FrameTreeButton(ttk.LabelFrame):
    """
    Custom Frame, which includes a tree and two buttons.
    Two buttons are optional and customed. 
    Two callback functions are required. 
    """

    def __init__(self, parent, *args, x_tree=True,y_tree=True,**kwargs):
        self.c_style = custom.C_Style()
        self.c_style.ttk_style()

        width = kwargs['width']
        height = kwargs['height']
        text = kwargs['text']
        ttk.LabelFrame.__init__(self,parent,style='SgEC.TLabelframe')
        self.config(width = width,height =height,text = text)
        self.tree= Custom_Tree(self,style='SgEC.Treeview',x_tree=x_tree,y_tree=y_tree)          
        self.tree.place(x=0,y=0,anchor="nw",width=width,height = height-30)   
        try:
            fun_1_n = kwargs['fun_1_n']   
            fun_1 = kwargs['fun_1']         
            self.button1 = ttk.Button(self,text=fun_1_n,style='SgEC2.TButton',command=fun_1)    
            self.button1.place(x=width-1-90,y=0,anchor="se",width=80) 
        except KeyError:
            pass

        try:
            fun_2_n = kwargs['fun_2_n']   
            fun_2 = kwargs['fun_2']           
            self.button2 = ttk.Button(self,text=fun_2_n,style='SgEC2.TButton',command=fun_2)    
            self.button2.place(x=width-1,y=0,anchor="se",width=80) 
        except KeyError:
            pass
        try:  # box convering frame title
            box_val = kwargs['box_val']
            self.box = ttk.Combobox(self,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
            self.box.place(x=0,y=0,anchor="sw",width= width-120,height=26)    
            self.box["values"]= box_val
        except KeyError:
            pass

        try:  # box convering first column
            # box_val_1 = kwargs['box_val_1']
            box_width_1 = kwargs['box_width_1']
            self.box_1 = ttk.Combobox(self,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
            self.box_1.place(x=0,y=0,anchor="nw",width= box_width_1,height=25)    
            # self.box_1["values"]= box_val_1
        except KeyError:
            pass
        try:  # box convering second column
            # box_val_2 = kwargs['box_val_2']
            box_width_2 = kwargs['box_width_2']
            self.box_2 = ttk.Combobox(self,font=self.c_style.f3,style='SgEC.TCombobox',state = 'readonly') 
            self.box_2.place(x=box_width_1,y=0,anchor="nw",width=box_width_2,height=25)    
            # self.box_2["values"]= box_val_2
        except KeyError:
            pass

class Custom_Tree(ttk.Treeview):
    """
    Custom treeview, which includes x and y scrollbar
    """

    def __init__(self, parent, *args, x_tree=True,y_tree=True, **kwargs):
        ttk.Treeview.__init__(self,parent,show="headings",style=kwargs['style'])       
        self.tree_bar_y = ttk.Scrollbar(self,orient = 'vertical')
        self.tree_bar_x = ttk.Scrollbar(self,orient = 'horizontal')      
        self.configure(yscrollcommand=self.tree_bar_y.set,xscrollcommand=self.tree_bar_x.set)
        # try:
        #     self.x_tree = kwargs['x_tree']
        # except KeyError:
        #     self.x_tree = True
        if x_tree == True:
            self.tree_bar_x.config(command=self.xview)      
            self.tree_bar_x.pack(side=tk.BOTTOM,fill=tk.X)   
        # try:
        #     self.y_tree = kwargs['y_tree']
        # except KeyError:
        #     self.y_tree = True

        if y_tree == True:
            self.tree_bar_y.config(command=self.yview)      
            self.tree_bar_y.pack(side=tk.RIGHT,fill=tk.Y)  

def run_time(a_func):
    """
    a function decorator
    """
    @wraps(a_func)
    def wrapper(*args,**kwargs):
        start = time.time()    
        print(a_func.__name__ + " was called.")
        print('From ',time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()) )
        a_func(*args,**kwargs)
        end = time.time()
        print("To ",time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()) )
        print(a_func.__name__, ' was run for',a_func.__name__,':',end-start)         
          
    return wrapper


def logit(func): 
    logfile='log.txt'
    @wraps(func)
    def wrapped_function(*args, **kwargs):
        start = time.time()    
        log_string = func.__name__ + " was called from " + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        func(*args,**kwargs)
        log_string = log_string + ' till ' + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()) + '.'
        end = time.time()
        # print(func.__name__, ' was run for',func.__name__,':',end-start)         
        log_string = log_string + '\n' + func.__name__ + ' was run for: ' + str(end-start)
        with open(logfile, 'a') as opened_file:
            opened_file.write(log_string + '\n')
        # return func(*args, **kwargs)  # func has been run above.
    return wrapped_function

# def logit(logfile='log.txt'):  #
#     def decorator(func):
#         @wraps(func)
#         def wrapped_function(*args, **kwargs):
#             start = time.time()    
#             log_string = func.__name__ + " was called from " + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
#             func(*args,**kwargs)
#             log_string = log_string + ' till ' + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()) + '.'
#             end = time.time()
#             # print(log_string)
#             # print(func.__name__, ' was run for',func.__name__,':',end-start)         
#             log_string = log_string + '\n' + func.__name__ + ' was run for: ' + str(end-start)
#             with open(logfile, 'a') as opened_file:
#                 opened_file.write(log_string + '\n')
#             # notify() 
#             return func(*args, **kwargs)
#         return wrapped_function
#     return decorator

#     # def notify():
#     #     pass

def send_mail(my_user='80787645@qq.com'):
    my_sender='80787645@qq.com'  
    my_pass = 'rwvllbnicoxxxlasjchihbbhhc'            
    ret=True
    try:
        msg=MIMEText('Welcome!','plain','utf-8')
        msg['From']=formataddr(["Admin",my_sender]) 
        msg['To']=formataddr(["New",my_user])             
        msg['Subject']="Registration"              
 
        server=smtplib.SMTP_SSL("smtp.qq.com", 465)  
        server.login(my_sender, my_pass)  
        server.sendmail(my_sender,[my_user,],msg.as_string())  
        server.quit()  
        print("Send!")
    except Exception:  
        ret=False
        print("Fail!")
    return ret
 

if __name__ == "__main__":   
    pass