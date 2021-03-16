import os
import sys

#abspath return the absolute path, dirname return the upper path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#add dir to sys path
sys.path.append(BASE_DIR)
#print(os.getcwd())
#print(os.path.abspath(__file__)) #return the path including the filename
#print(os.path.dirname(os.path.abspath(__file__)))  #this is equal to os.getcwd()

#import core 
from core import login
#from core import gui

if __name__ == '__main__':
    L=login.Login()
    L.mainloop()
    # app=gui.AppGUI()       
    # app.root.mainloop() 