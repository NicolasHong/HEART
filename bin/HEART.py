import os
import sys
import pathlib

#abspath return the absolute path, dirname return the upper path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#add dir to sys path
sys.path.append(BASE_DIR)

from core import gui_login
from core import gui_main

if __name__ == '__main__':
    L=gui_login.AppGUI_Login()
    L.mainloop()
    # app=gui_main.AppGUI()       
    # app.root.mainloop() 