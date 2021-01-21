# -*- coding: utf-8 -*-
"""
Connecting gams with python
"""

from __future__ import print_function   # With this, we can fuction in other versions, if more than one systems exist. 

import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk
from tkinter import messagebox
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

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
docs_dir = os.path.join(BASE_DIR,'docs\\')
docs_dir_gams = os.path.join(docs_dir,'GAMS\\')  

def run_gams(filename):
    #wdir=os.getcwd()
    if len(sys.argv) > 1:        
        ws = GamsWorkspace(system_directory = sys.argv[1])
    else:
        ws = GamsWorkspace(docs_dir_gams)


    plants   = [ "Seattle", "San-Diego" ]
    markets  = [ "New-York", "Chicago", "Topeka" ]
    capacity = { "Seattle": 350.0, "San-Diego": 600.0 } 
    demand   = { "New-York": 325.0, "Chicago": 300.0, "Topeka": 275.0 }
    distance = { ("Seattle",   "New-York") : 2.5,
                 ("Seattle",   "Chicago")  : 1.7,
                 ("Seattle",   "Topeka")   : 1.8,
                 ("San-Diego", "New-York") : 2.5,
                 ("San-Diego", "Chicago")  : 1.8,
                 ("San-Diego", "Topeka")   : 1.4
               }
               
    db = ws.add_database() #prepare a gdx database for gams
    #
    # refer to transport4.py about importing data from python data strucuture
    #
    
    i = db.add_set("i", 1, "canning plants")
    for p in plants:
        i.add_record(p)
    
    j = db.add_set("j", 1, "markets")
    for m in markets:
        j.add_record(m)
        
    a = db.add_parameter_dc("a", [i], "capacity of plant i in cases")
    for p in plants:
        a.add_record(p).value = capacity[p]

    b = db.add_parameter_dc("b", [j], "demand at market j in cases")
    for m in markets:
        b.add_record(m).value = demand[m]
    
    d = db.add_parameter_dc("d", [i,j], "distance in thousands of miles")
    for k, v in iter(distance.items()):
        d.add_record(k).value = v
    
    f = db.add_parameter("f", 0, "freight in dollars per case per thousand miles")
    f.add_record().value = 90
    
    opt = ws.add_options()
    opt.all_model_types = "xpress"        
    file = open(os.path.join(ws.working_directory, "xpress.opt"), "w")
    file.write("algorithm=barrier")
    file.close()         
    opt.defines["gdxincname"] = db.name    
    
    
    t1 = ws.add_job_from_file(filename)  # Need to save .gms file in docs_dir
    # t1 = ws.add_job_from_string(get_model_text())   # Need to define a get_model_text function
    opt.optfile = 1    
    t1.run(opt, databases = db)
    
    read_gams_result(t1)

def read_gams_result(t1):
    #pass
    print("Ran with XPRESS with non-default option:")
    for rec in t1.out_db["x"]:
        print("x(" + rec.key(0) + "," + rec.key(1) + "): level=" + str(rec.level) + " marginal=" + str(rec.marginal))


def get_model_text():
    return '''
  Sets
       i   canning plants
       j   markets

  Parameters
       a(i)   capacity of plant i in cases
       b(j)   demand at market j in cases
       d(i,j) distance in thousands of miles
  Scalar f  freight in dollars per case per thousand miles;

$if not set gdxincname $abort 'no include file name for data file provided'
$gdxin %gdxincname%
$load i j a b d f
$gdxin

  Parameter c(i,j)  transport cost in thousands of dollars per case ;

            c(i,j) = f * d(i,j) / 1000 ;

  Variables
       x(i,j)  shipment quantities in cases
       z       total transportation costs in thousands of dollars ;

  Positive Variable x ;

  Equations
       cost        define objective function
       supply(i)   observe supply limit at plant i
       demand(j)   satisfy demand at market j ;

  cost ..        z  =e=  sum((i,j), c(i,j)*x(i,j)) ;

  supply(i) ..   sum(j, x(i,j))  =l=  a(i) ;

  demand(j) ..   sum(i, x(i,j))  =g=  b(j) ;

  Model transport /all/ ;

  Solve transport using lp minimizing z ;

  Display x.l, x.m ; '''

if __name__ == '__main__':
    # run_gams("transport1.gms")
    pass
    