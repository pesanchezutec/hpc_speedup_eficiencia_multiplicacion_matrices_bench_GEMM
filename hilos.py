import os, psutil
print("Cores físicos:", psutil.cpu_count(logical=False))
print("Hilos lógicos:", psutil.cpu_count(logical=True))
