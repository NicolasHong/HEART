# -*- coding: utf-8 -*-
"""
Functions for Widget Treeview, including displaying, revising, reading data
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 
# Standard
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
import math
import re
import os
import pathlib
import sys
# Third party
import numpy as np
import pandas as pd

BASE_DIR = pathlib.Path(__file__).parent.parent
sys.path.append(str(BASE_DIR))
# Local
from core import custom

def treeview_current_selection(tv,value=False,index=1):
    """
    Return row_val (value==True) or row number (value=False) of current seletions as list
    """
    items = tv.selection()
    index_list = [0,1,2,3,4,5]
    
    if value == False:
        items_list = [int(i) for i in items]
    else:
        if index!=1:
            items_list = [tuple([tv.set(i,j) for j in index_list[0:index]]) for i in items]
        else:
            items_list = [tv.set(i,0) for i in items]
    return items_list


def treeview_set_value(event,tv,first_col_width,col_width,controller_fun,controller,index=1):
    """
    Revise data by binding a Double Click with Tree. 
    Refresh display and Save input.
    Not allowed to revise first column.
    """
    
    if isinstance(first_col_width,list):
        f_l = len(first_col_width)
        first_col_width = sum(first_col_width)
    else:
        f_l = 1
    col_list = ['#1','#2','#3','#4','#5']
    index_list = [0,1,2,3,4,5]

    item = tv.selection()
    # item_text = tv.item(item, "values") # print(item_text)
    column= tv.identify_column(event.x)
    row = tv.identify_row(event.y) # row = item
    if column not in col_list[0:f_l] and row != '':
        value = tv.set(row, column)    # find the current value in the selected cell
        if index !=1:
            row_val = tuple([tv.set(row,i) for i in index_list[0:index]])  #find row name
        else:
            row_val = tv.set(row,0)   #find row name
        col_val = tv["columns"][int(column.strip('#'))-1] #find column name
        # x, y, width, height = tv.bbox(row, column) # find location of selected cell
        rn=(event.y-25)//25
        cn=1+(event.x-first_col_width)//col_width+1 if event.x>first_col_width else 1 
        c_style = custom.C_Style()

        def saveedit(row,column):
            newvalue=entryedit.get()
            try:
                f = float(newvalue)                
            except ValueError:
                # win32api.MessageBox(0, "Please enter a value", "Warning",win32con.MB_ICONWARNING)      
                messagebox.showinfo('Warning','Please enter a value')          
                return 1
            tv.set(item, column=column, value=newvalue)
            
            # controller_fun(controller,int(row),int(_column)-2,newvalue)
            controller_fun(controller,row_val,col_val,newvalue)
            entryedit.destroy()
            # yesb.destroy()
            # nob.destroy() 
        def canceledit():
            entryedit.destroy()
            # yesb.destroy() 
            # nob.destroy() 

        entryedit = ttk.Entry(tv,font=c_style.f3,justify='center') 
        entryedit.place(x=first_col_width+(cn-2)*col_width if cn>1 else 0, y=25+rn*25,anchor="nw",width=col_width,height=25) # width=col_width-50  -50 for b and n button

        entryedit.insert(0, value) 
        entryedit.bind('<FocusOut>', lambda event: canceledit())  #This c=one can not exist with b and n buttton
        entryedit.bind('<Return>', lambda event: saveedit(row,column))  # validate with Enter
        # yesb = ttk.Button(tv, text='Y',command=lambda :saveedit(row,column),style='SgEC2.TButton')#,style='SgEC1.TButton'
        # nob = ttk.Button(tv, text='N', command=lambda :canceledit(),style='SgEC2.TButton')#,style='SgEC1.TButton'
        # yesb.place(x=(cn-1)*col_width+first_col_width-25 if cn>1 else first_col_width-25, y=25+rn*25,anchor="ne",width=25,height=25)
        # nob.place(x=(cn-1)*col_width+first_col_width if cn>1 else first_col_width, y=25+rn*25,anchor="ne",width=25,height=25)   
        
        return None


def treeview_show(tv,data,first_col_width,col_width,selected=None,all=True,sort_col=True):
    """
    Display data in treeview, with specific column widths.
    first_col_width means index's col width. It can be list
    selected can be val or index
    """
    if isinstance(selected,list):
        try:
            data = data.iloc[selected,:]  #np.r_ [0,2,5,8,11,14]
        except IndexError:
            data = data.loc[selected]
    data = data.reset_index(drop=False)
    for item in tv.get_children():  #delete all existing items
        tv.delete(item)
        
    tv_column = data.columns.values.tolist()    
    tv_column = [str(x) for x in tv_column]
    tv["columns"]=tv_column            

    if not isinstance(first_col_width,list):
        first_col_width = [first_col_width]
    f_l = len(first_col_width)      
    for index,col in enumerate(tv_column):  
        tv.column(col,width=col_width if index>=f_l else first_col_width[index],anchor="center")
        if sort_col ==True:
            if index ==0:
                tv.heading(col,text=col) 
            else:
                tv.heading(col,text=col, command=lambda _col=col: treeview_sort_column(tv, _col, False)) 
        else:
            tv.heading(col,text=col) 
    (m,n)=data.shape
    for j in range(m):
        values=[]        
        for k in range(n):    
            temporary=data.values[j][k] if k!=0 else data.values[j][k]            
            values.append(temporary)                        
        tv.insert('','end',iid=j,values=values) 

def treeview_sort_column(tv, col, reverse):
    """
    Sorting data in treeview
    """

    try:
        l = [(float(tv.set(k, col)), k) for k in tv.get_children('')]                
    except ValueError:
        # win32api.MessageBox(0, "Cannot be sorted", "Warning",win32con.MB_ICONWARNING)
        messagebox.showinfo('Warning','Cannot be sorted!')    
        return
    l.sort(reverse=reverse) # reverse=True decreasing order reverse=False increasing order
    for index, (val, k) in enumerate(l):
        tv.move(k, '', index)
    tv.heading(col, command=lambda: treeview_sort_column(tv, col, not reverse))

def treeview_right_click(event,tv,self):
    """
    Provide options to insert, delete columns.
    """

    def cancel():
        button_insert_above.destroy()
        button_insert_below.destroy() 
        button_cancel.destroy()  
        button_delete.destroy()  
    def insert_above():   # The problem is when we insert new row, the rowid will numbered following the last row. If we use absolute y to insert, then when we scrolldown ....
        print(x,y,rw,row,e) 
        tv.insert('', e)
        tv.update()
        cancel()        
    def insert_below():
        print(rw,row,e+1)               
        tv.insert('', e+1)
        tv.update()  
        cancel()
    def delete():
        tv.delete(row)
        tv.update()  
        cancel()        
        
    x= event.x    
    y = event.y
    row = tv.identify_row(event.y)
    rw = int(str(row).replace('I',''),16)   
    e=(y-25)//25
    button_insert_above = ttk.Button(tv,text="Insert_A",style="SgEC2.TButton", command=insert_above)
    button_insert_above.place(x=x, y=y,anchor="nw",width=80,height=25)
    button_insert_below = ttk.Button(tv,text="Insert_B",style="SgEC2.TButton", command=insert_below) 
    button_insert_below.place(x=x, y=y+25,anchor="nw",width=80,height=25)    
    button_cancel = ttk.Button(tv,text="Cancel",style="SgEC2.TButton",command=cancel) 
    button_cancel.place(x=x, y=y+50,anchor="nw",width=80,height=25)        
    button_delete = ttk.Button(tv,text="Delete",style="SgEC2.TButton",command=delete) 
    button_delete.place(x=x, y=y+70,anchor="nw",width=80,height=25)    
    
def treeview_read(tv):
    """
    Reading data from treeview. Return as Dataframe
    """

    columns = list(tv["columns"])
    l = []
    for item in tv.get_children():  #delete all existing items
        item_text = tv.item(item, "values") 
        l.append(list(item_text))
    l_n = np.array(l)
    data = l_n[:,:]
    df = pd.DataFrame(data,columns=columns)
    df=df.set_index('c',drop=True)

    return df

if __name__ == "__main__":   
    pass