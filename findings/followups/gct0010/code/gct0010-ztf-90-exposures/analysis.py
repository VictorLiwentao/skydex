from solar import *
from astropy.io import fits
from scipy.ndimage import map_coordinates
import os, json

def load(name):
    with np.load(str(name)+'.npz') as f:
        return f['x'],float(f['T']),f['C']
