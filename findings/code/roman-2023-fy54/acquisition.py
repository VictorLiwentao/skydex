"""Download public Roman source catalogs in original order, then the CRDS reference profiles."""
import sys
import cover,psf_library
from pathlib import Path
import pandas as pd

def collect(mode):
    r=pd.read_csv('receipts/catalogues.csv')
    failures=0
    for row in r.itertuples():
        e=row.product.replace('_cat.parquet','')
        det=int(e[-7:-5]);dither=int(e[-12]);band=e[-4:]
        assert cover.filename(det,dither,band)==e
        if mode=='pilot' and cover.bands.index(band)>=4:continue
        if mode=='late' and cover.bands.index(band)<4:continue
        if mode=='target' and (det,dither)!=(17,2):continue
        if cover.get(det,dither,band):failures=0
        else:failures+=1
        if failures>=2:raise SystemExit('Two failures. Stop for now.')
    cover.save()

if __name__=='__main__':
    for mode in sys.argv[1:]:
        if mode=='psf':
            for band in cover.bands:psf_library.retrieve('WFI17',band.upper())
        elif mode in ('pilot','late','target'):collect(mode)
        else:raise ValueError(mode)
