"""
Modeling Hybrid Power-to-Hydrogen System
"""
from cmath import nan
from random import random
from tkinter.messagebox import NO, YES
from pyomo.core.base.piecewise import Bound
# from pyomo.core.base.util import Initializer
from pyomo.core.base.initializer import Initializer
import pyomo.environ as pyo
from pyomo.environ import exp,log
from pyomo.opt import SolverFactory
import numpy as np
import pandas as pd
from pandas import json_normalize
import math
import re
import os
import sys
import random
from pathlib import Path
import requests
import json


def get_solar_data(lat,lon,system_capacity=4,module_type=0,losses=14.08,array_type=0,tilt=20,azimuth=180,timeframe='hourly',dc_ac_ratio=1.2,gcr=0.1,inv_eff=96):
    website ='https://developer.nrel.gov/api/pvwatts/v6.json?'
    mykey = 'ZcpfQzix3B4lvLoyfylbv1LZ4bLLIbtTlgtZMERP'  
    url = website+'api_key='+ mykey + \
        '&format=' + 'json' + \
        '&lat=' + lat + '&lon='+ lon + \
        '&system_capacity=' + str(system_capacity) +  \
        '&module_type=' + str(module_type) +  \
        '&losses=' + str(losses) +\
        '&array_type=' + str(array_type) +  \
        '&tilt=' + str(tilt) +  \
        '&azimuth=' + str(azimuth) +  \
        '&timeframe=' + timeframe +\
        '&dc_ac_ratio=' + str(dc_ac_ratio) +\
        '&gcr=' + str(gcr) + \
        '&inv_eff=' + str(inv_eff)
    resp = requests.get(url)
    data = json.loads(resp.text)
    if 'error' in data:
        print('dataset=nsrdb')
        print(data['errors'])

    if data['errors'] == []:
        pass
    else:
        url = website+'api_key='+ mykey + \
            '&format=' + 'json' + \
            '&lat=' + lat + '&lon='+ lon + \
            '&system_capacity=' + '4' +  \
            '&module_type=' + '0' +  \
            '&losses=' + '14.08' +\
            '&array_type=' + '0' +  \
            '&tilt=' + '20' +  \
            '&azimuth=' + '180' +  \
            '&timeframe=' + 'hourly'+\
            '&dc_ac_ratio=' + '1.2'+\
            '&gcr=' + '0.1' + \
            '&inv_eff=' + '96' \
            '&dataset=' + 'intl'
        resp = requests.get(url)
        data = json.loads(resp.text)
    if 'error' in data:
        print('dataset=intl')
        print(data['errors'])

    capacity_factor = data['outputs']['capacity_factor']/100
    ac = data['outputs']['ac']
    ac_pd = pd.Series( np.array(ac)/(system_capacity*1000) )
    ac_dict = dict(ac_pd)
    _ac = {('PV',i): ac_dict[i] for i in ac_dict}
    elev = data['station_info']['elev']
    return _ac,ac_pd,capacity_factor,elev
    
# print(get_solar_data(lat='41.17',lon='80.23')[2])

def get_wind_data(lat,lon,h=90,s=0,start="20190101",end="20191231"):
    url = "https://power.larc.nasa.gov/api/temporal/hourly/point?" \
    + "parameters=WS50M,PS,WD50M" \
    + "&community=RE" \
    + "&longitude=" + lon\
    + "&latitude=" + lat \
    + "&start=" + start \
    + "&end=" + end \
    + "&format=JSON"
    resp = requests.get(url)
    data = json.loads(resp.text)
    # print(data.keys())
    # print(data["parameters"])
    # print(data["properties"]['parameter'].keys())
    vh_dict = data["properties"]['parameter']['WS50M']
    res = np.array(list(vh_dict.values()))
    vh = speed(v_ref=res,H_ref=50,H=h)
    vh_pd = pd.Series(vh)
    ph_list = []
    for i in vh_pd:
        t = power_curve(V_h=i,s=s)[1]
        ph_list.append(t)
    ph_pd = pd.Series(ph_list)  
    capacity_factor = ph_pd.sum()/8760
    ph_dict = dict(ph_pd)
    _ph = {('WT',i): ph_dict[i] for i in ph_dict}
    return _ph,ph_pd,vh_pd,capacity_factor

def speed(v_ref,H_ref,H,alpha=0.143):
    return v_ref*(H/H_ref)**alpha

def power_curve(V_h,P_m=2500000,Vtip_m=80, D=100,Cp_m=0.45,lambda_m=8,s=0,V_ci=3,V_co=25,driventrain='three_stage_planetary'):
    # V_h in m/s
    # P_m in W
    # Vtip_m  in m/s
    # D in m
    # V_ci, V_co in m/s
    C = {
        "three_stage_planetary":0.013,
        "single_stage" :0.013,
        "multi-generator" :0.015,
        "direct_drive" :0.010
        }
    L = {
        "three_stage_planetary":0.085,
        "single_stage" :0.037,
        "multi-generator" :0.044,
        "direct_drive" :0.020
        }
    Q = {
        "three_stage_planetary":0,
        "single_stage" :0.061,
        "multi-generator" :0.058,
        "direct_drive" :0.069
        }
    eta = 1-(C[driventrain]+L[driventrain]+Q[driventrain])
    P_h_m = P_m/eta
    w_m = 2*Vtip_m/D
    T_m = P_h_m/w_m
    pho = 101325*(1+0.0065*s/288.15)**(-9.80665/0.0065/287.058)/(287.058*(288.15-0.0065*s))
    k = 3.14*pho*D**5*Cp_m/64/lambda_m**3
    w_0 = w_m / (1+5/100)
    a = k
    b = - T_m/(w_m-w_0)
    c = T_m*w_0/(w_m-w_0)
    w_t = (-b-(b**2-4*a*c)**0.5)/2/a
    V_t = w_t*D/2/lambda_m
    P_t = k*w_t**3
    V_r = 1/3*(2*P_h_m/(pho*3.14*D**2/4*Cp_m))**(1/3) + 2/3*(1/(1.5*pho*3.14*D**2/4*Cp_m*V_t**2)*(P_h_m-P_t)+V_t)
    
    if V_h <= V_ci or V_h > V_co:
        P_h = 0
    elif V_h > V_ci and V_h <= V_t:
        P_h = k*(V_h*lambda_m/D*2)**3
    elif V_h > V_t and V_h < V_r:
        P_h = (V_h-V_t)/(V_r-V_t)*(P_h_m-P_t)+P_t
    else:
        P_h = P_h_m
    if P_h != 0:
        eta = (P_h/P_h_m-(C[driventrain]+L[driventrain]*P_h/P_h_m+Q[driventrain]*P_h/P_h_m*P_h/P_h_m))/(P_h/P_h_m)
    else:
        eta = 0
    P_h= P_h*eta

    return P_h,P_h/P_m,eta,(V_ci,V_t,V_r,V_co),(0,P_t,P_h_m)

# print(get_wind_data(lat='30',lon='120')[3])  

def electricity_curve(rush,peak,flat,valley,rushhours,peakhours,valleyhours,rushplus='None',peakplus='None',flatplus='None',valleyplus='None',t=8760,time_of_use='YES'):
    t = list(range(8760))
    price = {}
    if time_of_use == 'NO':
        price = {i:flat for i in t}
        price_pd = pd.DataFrame(price.items(),columns=['t','gama'])
        price_pd.set_index('t',inplace=True)
        return price_pd
    try:
        rushhours = splithours(rushhours)
        _rushhours = True
    except ValueError:
        _rushhours = False
    try:
        peakhours = splithours(peakhours)
        _peakhours = True
    except ValueError:
        _peakhours = False
    try:
        valleyhours = splithours(valleyhours)
        _valleyhours = True
    except ValueError:
        _valleyhours = False

    for _t in t:
        k = _t%24
        index = 0
        if _rushhours ==True:
            for rh in rushhours:
                if k >=rh[0] and k<rh[1]:
                    price[_t]=rush
                    index = 1
                    break
        if index == 1:
            pass
        else:
            if _peakhours ==True:
                for ph in peakhours:
                    if k >=ph[0] and k<ph[1]:
                        price[_t]=peak
                        index = 1
                        break
            if index ==1:
                pass
            else:
                if _valleyhours ==True:
                    for vh in valleyhours:
                        if k >=vh[0] and k<vh[1]:
                            price[_t]=valley
                            index = 1
                            break
                if index ==0:
                    price[_t]=flat

    price_pd = pd.Series(price.values())
    if rushplus !='None':
        rushplus = splitplushours(rushplus)
        price_pd.iloc[month_hours(rushplus)] = rush
    if peakplus !='None':
        peakplus = splitplushours(peakplus)
        price_pd.iloc[month_hours(peakplus)] = peak
    if flatplus !='None':
        flatplus = splitplushours(flatplus)
        price_pd.iloc[month_hours(flatplus)] = flat   
    if valleyplus !='None':
        valleyplus = splitplushours(valleyplus)
        price_pd.iloc[month_hours(valleyplus)] = valley
  
    return price_pd

m_days= {1:31,2:28,3:31,4:30,5:31,6:30,7:31,8:31,9:30,10:31,11:30,12:31}
m_hours = {1:0,2:744,3:1416,4:2160,5:2880,6:3624,7:4344,8:5088,9:5832,10:6552,11:7296,12:8016}
def month_hours(m_h):
    t = []
    for m in m_h:
        base = m_hours[m]
        temp = []
        for h in m_h[m]:
            temp.extend(list(range(int(h[0]),int(h[1]),1)))
        temp=np.array(temp)
        temp = temp + base
        for k in range(m_days[m]):
            t.extend(temp.tolist())
            temp = temp+24
    return t

def splitplushours(data):
    result = {}
    s1 = data.split(';')
    for i in s1:
        key = int(i.split(':')[0])
        result[key] = splithours(i.split(':')[1])

    return result

def splithours(data):
    result = []
    s1 = data.split(',')
    for i in s1:
        result.append([int(_i) for _i in i.split('-')])
    return result

# print(splitplushours('1:13-15,18-19,21-22;7:13-15'))
# print(splithours('8-9,13-15,17-22'))
# print(month_hours(splitplushours('1:13-15,18-19,21-22;7:13-15')))
# print(electricity_curve(rush=1.2396,peak=1.025,flat=0.6925,valley=0.3116,rushhours='9-11,15-17',peakhours='8-9,13-15,17-22',
# valleyhours='11-13,22-24,0-8',rushplus='1:13-15;7:13-15;8:13-15;12:18-19,21-22',peakplus='None',valleyplus='None',time_of_use=YES))


def MLCOE(alpha,beta,theta,delta,eta,sigma,epsilon,zeta=4,f=['PV','WT','BT'],fsetc=['PV','WT'],logfile=None,solver='GUROBI',gap=0):
    # Construct model
    model = pyo.ConcreteModel()

    # Sets
    model.t = pyo.RangeSet(0,8759)
    model.f = pyo.Set(initialize = f)
    model.fsetc = pyo.Set(initialize = fsetc)
    # Parameters
    model.alpha = pyo.Param(model.f, initialize = alpha)
    model.beta = pyo.Param(model.f, initialize = beta)
    model.delta = pyo.Param(model.f,model.t,initialize = delta)
    model.eta_BTC = pyo.Param(initialize = eta[0])
    model.eta_BTD = pyo.Param(initialize = eta[1])
    model.eta_DoD = pyo.Param(initialize = eta[2])    
    model.sigma = pyo.Param(initialize = sigma)
    model.theta = pyo.Param(initialize = theta)
    model.epsilon = pyo.Param(initialize = epsilon)
    model.zeta = pyo.Param(initialize = zeta)
    
    def mu_init(model):
        return (1+model.epsilon)**model.theta*model.epsilon/((1+model.epsilon)**model.theta-1)
    model.mu = pyo.Param(initialize=mu_init)

    # Variables
    model.P = pyo.Var(model.f,model.t, domain=pyo.NonNegativeReals)
    model.C = pyo.Var(model.f, domain=pyo.NonNegativeReals)
    model.PC = pyo.Var(model.fsetc, model.t, domain=pyo.NonNegativeReals)
    model.S = pyo.Var(model.t, domain=pyo.NonNegativeReals)
    model.SC = pyo.Var(model.t,domain=pyo.Binary)
    model.SR = pyo.Var(model.t,domain=pyo.Binary)

    model.LCOE = pyo.Var(domain=pyo.NonNegativeReals)
    model.CAPEX = pyo.Var(domain=pyo.NonNegativeReals)
    model.FOM = pyo.Var(domain=pyo.NonNegativeReals)
    model.VOP = pyo.Var(domain=pyo.NonNegativeReals)

    # Constraints
    def rule_P_1(model):
        return sum(sum(model.P[f,t] for f in model.f) for t in model.t) == 8760
          
    model.e_P_1 = pyo.Constraint(rule= rule_P_1)
    
    def rule_PV_1(model,t):
        return model.P['PV',t] + model.PC['PV',t] <= model.C['PV'] * model.delta['PV',t]
    def rule_WT_1(model,t):
        return model.P['WT',t] + model.PC['WT',t] <= model.C['WT'] * model.delta['WT',t]     
    if 'PV' in f:
        model.e_PV_1 = pyo.Constraint(model.t, rule= rule_PV_1)
    if 'WT' in f:
        model.e_WT_1 = pyo.Constraint(model.t, rule= rule_WT_1)

    def rule_BT_1(model,t):
        return model.S[t] <= model.C['BT']*model.zeta
    def rule_BT_2(model,t):
        return model.P['BT',t] <= model.C['BT']  
    def rule_BT_3(model,t):
        if t != 0:
            return model.S[t] == model.S[t-1]*(1-model.sigma/24) + sum(model.PC[ss,t]*model.eta_BTC for ss in model.fsetc) - model.P['BT',t]/model.eta_BTD
        elif t == 0:
            return model.S[t] == model.S[8759]*(1-model.sigma/24) + sum(model.PC[ss,t]*model.eta_BTC for ss in model.fsetc)
    def rule_BT_4(model,t):
        return model.S[t] >= model.C['BT']*model.zeta*(1-model.eta_DoD)
    def rule_BT_5(model,t):
        return sum(model.PC[ss,t] for ss in model.fsetc)*model.eta_BTC*((1-model.sigma/24)**model.zeta)*model.eta_BTD <= 8760*model.SC[t]
    def rule_BT_6(model,t):
        return model.P['BT',t] <= 8760*model.SR[t]
    def rule_BT_7(model,t):
        return model.SR[t] + model.SC[t] <= 1

    if 'BT' in f:
        model.e_BT_1 = pyo.Constraint(model.t, rule= rule_BT_1)
        model.e_BT_2 = pyo.Constraint(model.t, rule= rule_BT_2)
        model.e_BT_3 = pyo.Constraint(model.t, rule= rule_BT_3)
        model.e_BT_4 = pyo.Constraint(model.t, rule= rule_BT_4)
        model.e_BT_5 = pyo.Constraint(model.t, rule= rule_BT_5)
        model.e_BT_6 = pyo.Constraint(model.t, rule= rule_BT_6)
        model.e_BT_7 = pyo.Constraint(model.t, rule= rule_BT_7)

    model.e_CAPEX = pyo.Constraint(expr = model.CAPEX == sum(model.mu*model.alpha[f]*model.C[f] for f in model.f))
    model.e_FOM = pyo.Constraint(expr = model.FOM == sum(model.beta[f]*model.C[f] for f in model.f))
    model.e_VOP = pyo.Constraint(expr = model.VOP == 0)

    model.e_LCOE = pyo.Constraint(expr = model.LCOE == (model.CAPEX + model.FOM + model.VOP)/(8760))
    model.e_obj = pyo.Objective(expr = model.LCOE, sense = pyo.minimize)
    
    optimizer = SolverFactory('gams')
    if solver =='GUROBI':
        optimizer.solve(model, solver='GUROBI',keepfiles=True, tee=True,add_options = ['GAMS_MODEL.optfile = 1;','$onecho > GUROBI.opt', 'threads = 16', 'OptCR = 0', '$offecho'],logfile=logfile)#
    elif solver == 'CPLEX':
        optimizer.solve(model, solver='CPLEX',keepfiles=True, tee=True,add_options = ['GAMS_MODEL.optfile = 1;','$onecho > CPLEX.opt', 'threads = 16', 'OptCR = 0', '$offecho'],logfile=logfile)#

    # Output
    P = {f: {t:pyo.value(model.P[f,t]) for t in model.t} for f in model.f}
    C = {f:pyo.value(model.C[f]) for f in model.f}
    if 'BT' in f:
        S = {t:pyo.value(model.S[t]) for t in model.t}
        PC = {fsetc:{t:pyo.value(model.PC[fsetc,t]) for t in model.t} for fsetc in model.fsetc}
    LCOE=pyo.value(model.LCOE)

    df_power = pd.DataFrame(columns=['f'])
    df_power.set_index('f',inplace=True)
    
    for k in P:
        pd_new = pd.Series(P[k],name = k) #  P[k].values(), index=P[k].keys()
        df_power = df_power.append(pd_new,ignore_index=False)
   
    df_power = df_power.loc[~(df_power==0).all(axis=1)]

    return df_power,C,LCOE

def MLCOH(alpha,beta,theta,delta,eta,sigma,epsilon,gama,xi,zeta=[4,1],CEOH_C='None',TPD=1,m=1,f=['PV','WE','BT','GRID'],fsetc=['PV','GRID'],fsetwe=['PV','BT','GRID'],logfile=None,solver='GUROBI',gap=0):
    # Construct model
    model = pyo.ConcreteModel()

    # Sets
    model.t = pyo.RangeSet(0,8759)

    model.d = pyo.RangeSet(0,8760/24/zeta[1]-1)

    model.f = pyo.Set(initialize = f)
    model.fsetc = pyo.Set(initialize = fsetc) # which can charge battery
    model.fsetwe = pyo.Set(initialize = fsetwe) # which can be used for water electrolysis and compressor
    # Parameters
    model.alpha = pyo.Param(model.f, initialize = alpha)
    model.beta = pyo.Param(model.f, initialize = beta)
    model.delta = pyo.Param(model.f,model.t,initialize = delta)
    model.eta = pyo.Param(initialize = eta[0])
    model.eta_BTC = pyo.Param(initialize = eta[1])
    model.eta_BTD = pyo.Param(initialize = eta[2])
    model.eta_DoD = pyo.Param(initialize = eta[3])
    model.sigma = pyo.Param(initialize = sigma)
    model.gama = pyo.Param(model.t, initialize = gama)
    model.theta = pyo.Param(initialize = theta)
    model.epsilon = pyo.Param(initialize = epsilon)
    model.zeta = pyo.Param(initialize = zeta[0])
    model.zeta_H2 = pyo.Param(initialize = zeta[1])
    def mu_init(model):
        return (1+model.epsilon)**model.theta*model.epsilon/((1+model.epsilon)**model.theta-1)
    model.mu = pyo.Param(initialize=mu_init)
    model.xi = pyo.Param(initialize = xi)

    # Variables
    model.P = pyo.Var(model.f,model.t, domain=pyo.NonNegativeReals)
    for t in model.t:
        model.P['HS',t].fix(0)
    model.C = pyo.Var(model.f, domain=pyo.NonNegativeReals)
    model.PC = pyo.Var(model.fsetc, model.t, domain=pyo.NonNegativeReals)
    model.S = pyo.Var(model.t, domain=pyo.NonNegativeReals)
    model.SC = pyo.Var(model.t,domain=pyo.Binary)
    model.SR = pyo.Var(model.t,domain=pyo.Binary)

    model.LCOH = pyo.Var(domain=pyo.NonNegativeReals)
    model.CAPEX = pyo.Var(domain=pyo.NonNegativeReals)
    model.FOM = pyo.Var(domain=pyo.NonNegativeReals)
    model.VOP = pyo.Var(domain=pyo.NonNegativeReals)
    model.CE = pyo.Var(domain=pyo.NonNegativeReals)
    model.CEOH = pyo.Var(domain=pyo.NonNegativeReals)

    # Constraints
    def rule_WE_1(model,t):
        return model.P['WE',t] <= model.C['WE']
    def rule_WE_2(model,t):
        if 'HC' in f:
            return model.P['WE',t] + model.P['HC',t]  == sum(model.P[ss,t] for ss in model.fsetwe)
        else:
            return model.P['WE',t] == sum(model.P[ss,t] for ss in model.fsetwe)
    def rule_WE_3(model):
        return model.eta*sum(model.P['WE',t] for t in model.t) == TPD*1000*365*33.3
    # TPD, tonne per day: * 1000 to be kg per day, * 365 day/year *33.3 kWh/kg H2 to be kWh H2 per year
    def rule_WE_4(model,t):
        return model.eta*model.P['WE',t] >= TPD*1000/24*33.3*0.95
    def rule_WE_5(model,t):
        return model.eta*model.P['WE',t] <= TPD*1000/24*33.3*1.05
    def rule_WE_6(model,d):
        return sum(model.eta*model.P['WE',t] for t in range(d*24*model.zeta_H2,(d+1)*24*model.zeta_H2)) == TPD*1000*33.3*model.zeta_H2       
    def rule_HC_1(model,t):
        return model.P['HC',t] == model.eta*model.P['WE',t]/33.3*0.38
    def rule_HC_2(model,t):      
        return model.P['HC',t] <= model.C['HC']
    model.e_WE_1 = pyo.Constraint(model.t, rule= rule_WE_1)
    model.e_WE_2 = pyo.Constraint(model.t, rule= rule_WE_2)
    model.e_WE_3 = pyo.Constraint(rule= rule_WE_3)
    if 'HS' not in f:
        model.e_WE_4 = pyo.Constraint(model.t, rule= rule_WE_4)
        model.e_WE_5 = pyo.Constraint(model.t, rule= rule_WE_5)
    model.e_WE_6 = pyo.Constraint(model.d, rule= rule_WE_6)
    if 'HC' in f:
        model.e_HC_1 = pyo.Constraint(model.t, rule= rule_HC_1)
        model.e_HC_2 = pyo.Constraint(model.t, rule= rule_HC_2)

    def rule_GRID_1(model,t):
        return model.P['GRID',t] + model.PC['GRID',t] <= model.C['GRID']
    def rule_PV_1(model,t):
        return model.P['PV',t] + model.PC['PV',t] <= model.C['PV'] * model.delta['PV',t]
    def rule_WT_1(model,t):
        return model.P['WT',t] + model.PC['WT',t] <= model.C['WT'] * model.delta['WT',t]     
    def rule_HS_1(model):
        return model.C['HS'] == TPD * 1000 * model.zeta_H2
        # capacity as kg H2, according to costing equations. 

    if 'GRID' in f:
        model.e_GRID_1 = pyo.Constraint(model.t, rule= rule_GRID_1)
    if 'PV' in f:
        model.e_PV_1 = pyo.Constraint(model.t, rule= rule_PV_1)
    if 'WT' in f:
        model.e_WT_1 = pyo.Constraint(model.t, rule= rule_WT_1)
    if 'HS' in f:
        model.e_HS_1 = pyo.Constraint(rule= rule_HS_1)

    def rule_BT_1(model,t):
        return model.S[t] <= model.C['BT']*model.zeta
    def rule_BT_2(model,t):
        return model.P['BT',t] <= model.C['BT']  
    def rule_BT_3(model,t):
        if t != 0:
            return model.S[t] == model.S[t-1]*(1-model.sigma/24) + sum(model.PC[ss,t]*model.eta_BTC for ss in model.fsetc) - model.P['BT',t]/model.eta_BTD
        elif t == 0:
            return model.S[t] == model.S[8759]*(1-model.sigma/24) + sum(model.PC[ss,t]*model.eta_BTC for ss in model.fsetc)
    def rule_BT_4(model,t):
        return model.S[t] >= model.C['BT']*model.zeta*(1-model.eta_DoD)
    def rule_BT_5(model,t):
        return sum(model.PC[ss,t] for ss in model.fsetc)*model.eta_BTC*((1-model.sigma/24)**model.zeta)*model.eta_BTD <= TPD*1000/24*33.3*24/model.zeta*model.SC[t]
    def rule_BT_6(model,t):
        return model.P['BT',t] <= TPD*1000/24*33.3*24/model.zeta*model.SR[t]
    def rule_BT_7(model,t):
        return model.SR[t] + model.SC[t] <= 1

    if 'BT' in f:
        model.e_BT_1 = pyo.Constraint(model.t, rule= rule_BT_1)
        model.e_BT_2 = pyo.Constraint(model.t, rule= rule_BT_2)
        model.e_BT_3 = pyo.Constraint(model.t, rule= rule_BT_3)
        model.e_BT_4 = pyo.Constraint(model.t, rule= rule_BT_4)
        model.e_BT_5 = pyo.Constraint(model.t, rule= rule_BT_5)
        model.e_BT_6 = pyo.Constraint(model.t, rule= rule_BT_6)
        model.e_BT_7 = pyo.Constraint(model.t, rule= rule_BT_7)

    model.e_CAPEX = pyo.Constraint(expr = model.CAPEX == sum(model.mu*model.alpha[f]*model.C[f] for f in model.f))
    model.e_FOM = pyo.Constraint(expr = model.FOM == sum(model.beta[f]*model.C[f] for f in model.f))

    if 'GRID' in model.f:
        model.e_VOP = pyo.Constraint(expr = model.VOP == sum(model.gama[t]*(model.P['GRID',t]+model.PC['GRID',t]) for t in model.t))
        model.e_CE = pyo.Constraint(expr = model.CE == sum(model.xi*(model.P['GRID',t]+model.PC['GRID',t]) for t in model.t))
    else:
        model.e_VOP = pyo.Constraint(expr = model.VOP == 0)
        model.e_CE = pyo.Constraint(expr = model.CE == 0)

    model.e_LCOH = pyo.Constraint(expr = model.LCOH == (model.CAPEX + model.FOM + model.VOP)/(TPD*1000*365))
    model.e_CEOH = pyo.Constraint(expr = model.CEOH == model.CE/(TPD*1000*365))
    if CEOH_C != 'None':
        model.e_CEOH_c = pyo.Constraint(expr = model.CEOH <= CEOH_C)

    if m == 1:
        model.e_obj = pyo.Objective(expr = model.LCOH, sense = pyo.minimize)
    else:
        model.e_obj = pyo.Objective(expr = model.CEOH, sense = pyo.minimize)

    optimizer = SolverFactory('gams')
    if solver =='GUROBI':
        optimizer.solve(model, solver='GUROBI',keepfiles=True, tee=True,add_options = ['GAMS_MODEL.optfile = 1;','$onecho > GUROBI.opt', 'threads = 16', 'OptCR = 0', '$offecho'],logfile=logfile)#
    elif solver == 'CPLEX':
        optimizer.solve(model, solver='CPLEX',keepfiles=True, tee=True,add_options = ['GAMS_MODEL.optfile = 1;','$onecho > CPLEX.opt', 'threads = 16', 'OptCR = 0', '$offecho'],logfile=logfile)#

    # Output
    P = {f: {t:pyo.value(model.P[f,t]) for t in model.t} for f in model.f}
    C = {f:pyo.value(model.C[f]) for f in model.f}
    if 'BT' in f:
        S = {t:pyo.value(model.S[t]) for t in model.t}
        PC = {fsetc:{t:pyo.value(model.PC[fsetc,t]) for t in model.t} for fsetc in model.fsetc}
    LCOH=pyo.value(model.LCOH)
    CEOH=pyo.value(model.CEOH)

    df_power = pd.DataFrame(columns=['f'])
    df_power.set_index('f',inplace=True)
    
    for k in P:
        pd_new = pd.Series(P[k],name = k) #  P[k].values(), index=P[k].keys()
        df_power = df_power.append(pd_new,ignore_index=False)
    if 'HC' in f:
        PP = {f:df_power.loc[f].sum()/(df_power.loc['WE'].sum()+df_power.loc['HC'].sum()) for f in model.fsetwe}
        PTP ={f:df_power.loc[f].sum()/(df_power.loc['WE'].sum()+df_power.loc['HC'].sum()) for f in model.fsetwe}# PTP=PP is not okay because del PTP
    else:
        PP = {f:df_power.loc[f].sum()/df_power.loc['WE'].sum() for f in model.fsetwe}
        PTP ={f:df_power.loc[f].sum()/df_power.loc['WE'].sum() for f in model.fsetwe}# PTP=PP is not okay because del PTP
    PCP = {}
    if 'BT' in f:
        for k in PC:
            pd_new = pd.Series(PC[k],name = k + 'C')
            df_power = df_power.append(pd_new,ignore_index=False)
        
        pd_new = pd.Series(S,name = 'BTS') 
        df_power = df_power.append(pd_new,ignore_index=False)
        if df_power.loc['BT'].sum() !=0:
            PCP = {f:df_power.loc[f+'C'].sum()/(sum(df_power.loc[ff+'C'].sum() for ff in model.fsetc)) for f in model.fsetc}
        else:
            PCP = {f:0 for f in model.fsetc}

        del PTP['BT']
        for n in PCP:
            PTP[n] = PTP[n] + PCP[n]*PP['BT']

    df_power = df_power.loc[~(df_power==0).all(axis=1)]

    return df_power,C,LCOH,CEOH,PP,PCP,PTP

################################
################################
# The following are old versions
def MLCOH_2022_8_9(alpha,beta,theta,delta,eta,epsilon,gama,xi,TPD=1,m=1,zeta=4,f=['PV','WE','BT','GRID'],fsetc=['PV','GRID'],fsetwe=['PV','BT','GRID'],logfile=None):
    # Construct model
    model = pyo.ConcreteModel()

    # Sets
    model.t = pyo.RangeSet(0,8759)
    model.f = pyo.Set(initialize = f)
    model.fsetc = pyo.Set(initialize = fsetc) # which can charge battery
    model.fsetwe = pyo.Set(initialize = fsetwe) # which can be used for water electrolysis
    fsub = []
    for k in f:
        if k != 'BT':
            fsub.append(k)
    model.fsub = pyo.Set(initialize = fsub) # for costing, BT costing is different with others
    # Parameters
    model.alpha = pyo.Param(model.f, initialize = alpha)
    model.beta = pyo.Param(model.f, initialize = beta)
    model.delta = pyo.Param(model.f,model.t,initialize = delta)
    model.eta = pyo.Param(initialize = eta)
    model.gama = pyo.Param(model.t, initialize = gama)
    model.theta = pyo.Param(model.f, initialize = theta)
    model.epsilon = pyo.Param(initialize = epsilon)
    model.zeta = pyo.Param(initialize = zeta)
    def mu_init(model,f):
        return (1+model.epsilon)**model.theta[f]*model.epsilon/((1+model.epsilon)**model.theta[f]-1)
    model.mu = pyo.Param(model.f,initialize=mu_init)
    model.xi = pyo.Param(initialize = xi)

    # Variables
    model.P = pyo.Var(model.f,model.t, domain=pyo.NonNegativeReals)
    model.C = pyo.Var(model.f, domain=pyo.NonNegativeReals)
    model.PC = pyo.Var(model.fsetc, model.t, domain=pyo.NonNegativeReals)
    model.S = pyo.Var(model.t, domain=pyo.NonNegativeReals)
    model.S[0].fix(0)
    model.SC = pyo.Var(model.t,domain=pyo.Binary)
    model.SR = pyo.Var(model.t,domain=pyo.Binary)
    model.SR[0].fix(0)

    model.LCOH = pyo.Var(domain=pyo.NonNegativeReals)
    model.CAPEX = pyo.Var(domain=pyo.NonNegativeReals)
    model.FOM = pyo.Var(domain=pyo.NonNegativeReals)
    model.VOP = pyo.Var(domain=pyo.NonNegativeReals)
    model.CE = pyo.Var(domain=pyo.NonNegativeReals)
    model.CEOH = pyo.Var(domain=pyo.NonNegativeReals)

    # Constraints
    def rule_1(model,t):
        return model.P['WE',t] <= model.C['WE']
    def rule_2(model,t):
        return model.P['WE',t] == sum(model.P[ss,t] for ss in model.fsetwe)
    def rule_3(model,t):
        return model.P['GRID',t] + model.PC['GRID',t] <= model.C['GRID']
    def rule_4(model,t):
        return model.P['PV',t] + model.PC['PV',t] <= model.C['PV'] * model.delta['PV',t]
    def rule_5(model,t):
        return model.P['WT',t] + model.PC['WT',t] <= model.C['WT'] * model.delta['WT',t]     
    def rule_6(model):
        return model.eta*sum(model.P['WE',t] for t in model.t) == TPD*1000*365*33.3
    # TPD, tonne per day: * 1000 to be kg per day, * 365 day/year *33.3 kWh/kg H2 to be kWh H2 per year
    def rule_7(model,t):
        return model.eta*model.P['WE',t] >= TPD*1000/24*33.3*0.95
    def rule_8(model,t):
        return model.eta*model.P['WE',t] <= TPD*1000/24*33.3*1.05
    def rule_9(model,t):
        return model.S[t] <= model.C['BT']*model.zeta
    def rule_10(model,t):
        return model.P['BT',t] <= model.C['BT']  
    def rule_11(model,t):
        if t != 0:
            return model.S[t] == model.S[t-1] + sum(model.PC[ss,t] for ss in model.fsetc) - model.P['BT',t]
        elif t == 0:
            return model.S[t] == sum(model.PC[ss,t] for ss in model.fsetc)
    def rule_12(model,t):
        return sum(model.PC[ss,t] for ss in model.fsetc) <= TPD*1000/24*33.3*12*model.SC[t]
    def rule_13(model,t):
        return model.P['BT',t] <= TPD*1000/24*33.3*12*model.SR[t]
    def rule_14(model,t):
        return model.SR[t] + model.SC[t] <= 1

    model.e_c_1 = pyo.Constraint(model.t, rule= rule_1)
    model.e_c_2 = pyo.Constraint(model.t, rule= rule_2)
    if 'GRID' in f:
        model.e_c_3 = pyo.Constraint(model.t, rule= rule_3)
    if 'PV' in f:
        model.e_c_4 = pyo.Constraint(model.t, rule= rule_4)
    if 'WT' in f:
        model.e_c_5 = pyo.Constraint(model.t, rule= rule_5)
    model.e_c_6 = pyo.Constraint(rule= rule_6)
    model.e_c_7 = pyo.Constraint(model.t, rule= rule_7)
    model.e_c_8 = pyo.Constraint(model.t, rule= rule_8)
    if 'BT' in f:
        model.e_c_9 = pyo.Constraint(model.t, rule= rule_9)
        model.e_c_10 = pyo.Constraint(model.t, rule= rule_10)
        model.e_c_11 = pyo.Constraint(model.t, rule= rule_11)
        model.e_c_12 = pyo.Constraint(model.t, rule= rule_12)
        model.e_c_13 = pyo.Constraint(model.t, rule= rule_13)
        model.e_c_14 = pyo.Constraint(model.t, rule= rule_14)
    if 'BT' in f:
        model.e_CAPEX = pyo.Constraint(expr = model.CAPEX == sum(model.mu[f]*model.alpha[f]*model.C[f] for f in model.fsub) + model.mu['BT']*model.alpha['BT']*model.C['BT']*model.zeta)
    else:
        model.e_CAPEX = pyo.Constraint(expr = model.CAPEX == sum(model.mu[f]*model.alpha[f]*model.C[f] for f in model.f))
    model.e_FOM = pyo.Constraint(expr = model.FOM == sum(model.beta[f]*model.C[f] for f in model.f))
    if 'GRID' in model.f:
        model.e_VOP = pyo.Constraint(expr = model.VOP == sum(model.gama[t]*(model.P['GRID',t]+model.PC['GRID',t]) for t in model.t))
        model.e_CE = pyo.Constraint(expr = model.CE == sum(model.xi*(model.P['GRID',t]+model.PC['GRID',t]) for t in model.t))
    else:
        model.e_VOP = pyo.Constraint(expr = model.VOP == 0)
        model.e_CE = pyo.Constraint(expr = model.CE == 0)

    model.e_LCOH = pyo.Constraint(expr = model.LCOH == (model.CAPEX + model.FOM + model.VOP)/(TPD*1000*365))
    model.e_CEOH = pyo.Constraint(expr = model.CEOH == model.CE/(TPD*1000*365))

    if m == 1:
        model.e_obj = pyo.Objective(expr = model.LCOH, sense = pyo.minimize)
    else:
        model.e_obj = pyo.Objective(expr = model.CEOH, sense = pyo.minimize)

    optimizer = SolverFactory('gams')
    results = optimizer.solve(model, solver='CPLEX',keepfiles=True, tee=True,add_options = ['GAMS_MODEL.optfile = 1;','$onecho > CPLEX.opt', 'threads = 16', '$offecho'],logfile=logfile)#
    
    # Output
    P = {f: {t:pyo.value(model.P[f,t]) for t in model.t} for f in model.f}
    C = {f:pyo.value(model.C[f]) for f in model.f}
    if 'BT' in f:
        S = {t:pyo.value(model.S[t]) for t in model.t}
        PC = {fsetc:{t:pyo.value(model.PC[fsetc,t]) for t in model.t} for fsetc in model.fsetc}
    LCOH=pyo.value(model.LCOH)
    CEOH=pyo.value(model.CEOH)

    df_power = pd.DataFrame(columns=['f'])
    df_power.set_index('f',inplace=True)
    
    for k in P:
        pd_new = pd.Series(P[k],name = k) #  P[k].values(), index=P[k].keys()
        df_power = df_power.append(pd_new,ignore_index=False)
    
    PP = {f:df_power.loc[f].sum()/df_power.loc['WE'].sum() for f in model.fsetwe}
    PTP ={f:df_power.loc[f].sum()/df_power.loc['WE'].sum() for f in model.fsetwe}# PTP=PP is not okay because del PTP
    PCP = {}
    if 'BT' in f:
        for k in PC:
            pd_new = pd.Series(PC[k],name = k + 'C')
            df_power = df_power.append(pd_new,ignore_index=False)
        
        pd_new = pd.Series(S,name = 'BTS') 
        df_power = df_power.append(pd_new,ignore_index=False)
        if df_power.loc['BT'].sum() !=0:
            PCP = {f:df_power.loc[f+'C'].sum()/df_power.loc['BT'].sum() for f in model.fsetc}
        else:
            PCP = {f:0 for f in model.fsetc}

        del PTP['BT']
        for n in PCP:
            PTP[n] = PTP[n] + PCP[n]*PP['BT']

    df_power = df_power.loc[~(df_power==0).all(axis=1)]

    return df_power,C,LCOH,CEOH,PP,PCP,PTP

def MLCOH_2022_7(alpha,beta,theta,delta,eta,epsilon,gama,xi,TPD=1,m=1,f=['PV','WT','WE','BT','GRID']):
    # Construct model
    model = pyo.ConcreteModel()

    # Sets
    model.t = pyo.RangeSet(0,8759)
    model.f = pyo.Set(initialize = f)
    
    # Parameters
    model.alpha = pyo.Param(model.f, initialize = alpha)
    model.beta = pyo.Param(model.f, initialize = beta)
    model.delta = pyo.Param(model.f,model.t,initialize = delta)
    model.eta = pyo.Param(initialize = eta)
    model.gama = pyo.Param(model.t, initialize = gama)
    model.theta = pyo.Param(model.f, initialize = theta)
    model.epsilon = pyo.Param(initialize = epsilon)
    def mu_init(model,f):
        return (1+model.epsilon)**model.theta[f]*model.epsilon/((1+model.epsilon)**model.theta[f]-1)
    model.mu = pyo.Param(model.f,initialize=mu_init)
    model.xi = pyo.Param(initialize = xi)
    # Variables
    model.P = pyo.Var(model.f,model.t, domain=pyo.NonNegativeReals)
    model.C = pyo.Var(model.f, domain=pyo.NonNegativeReals)
    model.LCOH = pyo.Var(domain=pyo.NonNegativeReals)
    model.CAPEX = pyo.Var(domain=pyo.NonNegativeReals)
    model.FOM = pyo.Var(domain=pyo.NonNegativeReals)
    model.VOP = pyo.Var(domain=pyo.NonNegativeReals)
    model.CE = pyo.Var(domain=pyo.NonNegativeReals)
    model.CEOH = pyo.Var(domain=pyo.NonNegativeReals)

    # Constraints
    def rule_1(model,t):
        return model.P['WE',t] <= model.C['WE']
    def rule_2(model,t):
        return model.P['WE',t] == model.P['PV',t] + model.P['WT',t] + model.P['GRID',t]
    def rule_3(model,t):
        return model.P['GRID',t] <= model.C['GRID']
    def rule_4(model,t):
        return model.P['PV',t] <= model.C['PV'] * model.delta['PV',t]
    def rule_5(model,t):
        return model.P['WT',t] <= model.C['WT'] * model.delta['WT',t]     
    def rule_7(model,t):
        return model.eta*model.P['WE',t] >= TPD*1000/24*33.3*0.95
    def rule_8(model,t):
        return model.eta*model.P['WE',t] <= TPD*1000/24*33.3*1.05

    model.e_c_1 = pyo.Constraint(model.t, rule= rule_1)
    model.e_c_2 = pyo.Constraint(model.t, rule= rule_2)
    model.e_c_3 = pyo.Constraint(model.t, rule= rule_3)
    model.e_c_4 = pyo.Constraint(model.t, rule= rule_4)
    model.e_c_5 = pyo.Constraint(model.t, rule= rule_5)
    model.e_c_6 = pyo.Constraint(expr = model.eta*sum(model.P['WE',t] for t in model.t) == TPD*1000*365*33.3) 
    # TPD, tonne per day: * 1000 to be kg per day, * 365 day/year *33.3 kWh/kg H2 to be kWh H2 per year

    model.e_c_7 = pyo.Constraint(model.t, rule= rule_7)
    model.e_c_8 = pyo.Constraint(model.t, rule= rule_8)

    model.e_CAPEX = pyo.Constraint(expr = model.CAPEX == sum(model.mu[f]*model.alpha[f]*model.C[f] for f in model.f))
    model.e_FOM = pyo.Constraint(expr = model.FOM == sum(model.beta[f]*model.C[f] for f in model.f))
    model.e_VOP = pyo.Constraint(expr = model.VOP == sum(model.gama[t]*model.P['GRID',t] for t in model.t))

    model.e_CE = pyo.Constraint(expr = model.CE == sum(model.xi*model.P['GRID',t] for t in model.t))
    model.e_LCOH = pyo.Constraint(expr = model.LCOH == (model.CAPEX + model.FOM + model.VOP)/(TPD*1000*365))
    model.e_CEOH = pyo.Constraint(expr = model.CEOH == model.CE/(TPD*1000*365))

    if m == 1:
        model.e_obj = pyo.Objective(expr = model.LCOH, sense = pyo.minimize)
    else:
        model.e_obj = pyo.Objective(expr = model.CEOH, sense = pyo.minimize)

    optimizer = SolverFactory('gams')
    results = optimizer.solve(model, solver='CPLEX',keepfiles=True, tee=True)#
    # print(results)   # show number of varialbes/constratins etc
    # optimizer = SolverFactory('glpk')#
    # results = optimizer.solve(model)
    # model.display()

    # Output
    P = {f: {t:pyo.value(model.P[f,t]) for t in model.t} for f in model.f}
    C = {f:pyo.value(model.C[f]) for f in model.f}
    LCOH=pyo.value(model.LCOH)
    CEOH=pyo.value(model.CEOH)
    return P,C,LCOH,CEOH


from geopy.distance import geodesic
from math import sin, asin, cos, radians, fabs, sqrt

EARTH_RADIUS = 6371  # 地球平均半径，6371km

def get_distance(lat0, lng0, lat1, lng1):
    # by package
    return geodesic((lat0, lng0), (lat1, lng1)).km
    # by user-defined 
    def hav(theta):
        s = sin(theta / 2)
        return s * s
    
    def get_distance_hav(lat0, lng0, lat1, lng1):
        """用haversine公式计算球面两点间的距离。"""
        # 经纬度转换成弧度
        lat0 = radians(lat0)
        lat1 = radians(lat1)
        lng0 = radians(lng0)
        lng1 = radians(lng1)
        
        dlng = fabs(lng0 - lng1)
        dlat = fabs(lat0 - lat1)
        h = hav(dlat) + cos(lat0) * cos(lat1) * hav(dlng)
        distance = 2 * EARTH_RADIUS * asin(sqrt(h))
        return distance
 
# print(get_distance(30.28708, 120.12802999999997, 28.7427, 115.86572000000001))

def processing(data,col1,col2):
    province_max = {col1:{},col2:{}}
    province_min = {col1:{},col2:{}}
    province = {col1:{},col2:{}}
    province_ave = {col1:{},col2:{}}
    
    for i in list(data.index):
        p,c = i.split('_')
        if p not in province[col1]:
            province[col1][p] = [data.loc[i,col1]]
            province[col2][p] = [data.loc[i,col2]]
        else:
            province[col1][p].append(data.loc[i,col1])   
            province[col2][p].append(data.loc[i,col2])   
         
    for j in province[col1]:
        province_max[col1][j] = np.max(province[col1][j])
        province_max[col2][j] = province[col2][j][np.argmax(province[col1][j])]
        province_min[col1][j] = np.min(province[col1][j])
        province_min[col2][j] = province[col2][j][np.argmin(province[col1][j])]    
        province_ave[col1][j] = np.average(province[col1][j])

    # for i in list(data.index):
    #     p,c = i.split('_')
    #     # get the minimum one 
    #     if p not in province_min:
    #         province_min[p] = data.loc[i,col]
    #     else:
    #         if data.loc[i,col] < province_min[p]:
    #             province_min[p] = data.loc[i,col]
    #     # get the maximum one 
    #     if p not in province_max:
    #         province_max[p] = data.loc[i,col]
    #     else:
    #         if data.loc[i,col] > province_max[p]:
    #             province_max[p] = data.loc[i,col]
        
    return province_max,province_min,province_ave,province