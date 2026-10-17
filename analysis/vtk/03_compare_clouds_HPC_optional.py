#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paper 2: NoDA / DA3 / DA3+IC, vertical-plane WS/TKE/SourceU comparisons on HPC.
Run after 01_extract_VTK and 02_plot_VTK. Reads their exported numerical NPZ files.
No fabricated SourceU: missing field is explicitly marked N/A.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path.cwd() / 'paper2_CFD_3case_cloud_HPC'
OUT = ROOT / 'COMPARISONS'
STATIONS = ('IN','U2','U1','LD','D1','D2')
FIELDS = [('WS','Wind speed (m s$^{-1}$)','turbo'),
          ('TKE','Total LES TKE (m$^2$ s$^{-2}$)','viridis'),
          ('SourceU_mean_mag','Mean |SourceU| (solver units)','magma')]
plt.rcParams.update({'font.family':'serif','font.size':13,'axes.labelsize':14,
                         'axes.titlesize':14,'xtick.labelsize':11,'ytick.labelsize':11,
                         'pdf.fonttype':42,'savefig.bbox':'tight'})

def load(site,variant):
    key=f'{site}_{variant}'
    path=ROOT/key/(key+'_cloud_fields.npz')
    if not path.exists():
        raise FileNotFoundError('Missing plot export: '+str(path))
    with np.load(path,allow_pickle=False) as fp:
        data={k:fp[k] for k in fp.files}
    return data

def axes_bounds(d):
    stations={str(k):float(x) for k,x in zip(d['station_labels'],d['station_s'])}
    if 'D2' not in stations: raise ValueError('D2 station not found')
    sleft=min(float(d['WS_s'][0]),float(np.min(d['terrain_s'])))
    sright=stations['D2'] + 0.025*(stations['D2']-sleft)
    zs=np.asarray(d['terrain_z'],float)
    zl=float(np.nanmin(zs))-18
    zh=float(np.nanmax(zs))+float(d['cloud_zmax_agl'])+15
    return (sleft,sright),(zl,zh)

def shared_limits(datas,field,xlim,ylim):
    vals=[]
    for d in datas:
        grid=field+'_grid'
        if grid not in d: continue
        s=d[field+'_s']; z=d[field+'_z']; v=d[grid]
        a=v[np.ix_((z>=ylim[0])&(z<=ylim[1]), (s>=xlim[0])&(s<=xlim[1]))]
        good=a[np.isfinite(a)]
        if good.size: vals.append(good)
    if not vals:return None
    x=np.concatenate(vals)
    lo=float(np.nanquantile(x,0.005)); hi=float(np.nanquantile(x,0.995))
    if field in ('TKE','SourceU_mean_mag'): lo=0.0
    if hi<=lo: hi=lo+1e-8
    return lo,hi

def draw(ax,d,field,lim,limits,cm):
    if field+'_grid' not in d:
        ax.text(.5,.5,'N/A — field not available',transform=ax.transAxes,
                va='center',ha='center',fontsize=13)
        ax.set_xlim(*lim[0]);ax.set_ylim(*lim[1]);return None
    s=d[field+'_s']; z=d[field+'_z']; v=d[field+'_grid']
    m=(s>=lim[0][0])&(s<=lim[0][1]); n=(z>=lim[1][0])&(z<=lim[1][1])
    im=ax.contourf(s[m],z[n],v[np.ix_(n,m)],levels=np.linspace(*limits,51),
                   cmap=cm,extend='both')
    terrain_s=np.asarray(d['terrain_s'],float);terrain_z=np.asarray(d['terrain_z'],float)
    k=(terrain_s>=lim[0][0])&(terrain_s<=lim[0][1])
    ax.fill_between(terrain_s[k],lim[1][0]-100,terrain_z[k],color='0.63',zorder=7)
    ax.plot(terrain_s[k],terrain_z[k],color='.2',lw=1.5,zorder=8)
    for lab,x in zip(d['station_labels'],d['station_s']):
        if str(lab) in STATIONS and lim[0][0]<=x<=lim[0][1]:
            ax.axvline(x,c='white',lw=.65,alpha=.8)
            ax.text(float(x),.97,str(lab),transform=ax.get_xaxis_transform(),
                    ha='center',va='top',fontsize=9,
                    bbox={'fc':'white','ec':'none','alpha':.75,'pad':1})
    ax.axvline(0,color='black',ls='--',lw=1)
    ax.set_xlim(*lim[0]);ax.set_ylim(*lim[1]);return im

def compare(site):
    names=['NoDA','DA','IC']; ds=[load(site,n) for n in names]
    # Verify identical intended site and period, selected time count, and plane angle.
    for d in ds:
        if len(d['actual_times'])!=4:
            raise ValueError(site+' requires four complete VTK time samples per case')
    if len(set(str(d['period'].item()) for d in ds))!=1: raise ValueError('Mismatched periods')
    angles=[float(d['obs_wd_deg']) for d in ds]
    if max(angles)-min(angles)>1e-6:raise ValueError('Inconsistent section orientation')
    # Coordinates for comparison use NoDA (expected same LiDAR and plane for DA/IC).
    xlim,ylim=axes_bounds(ds[0]); fig,axs=plt.subplots(3,3,figsize=(19,12),
                                                      sharex=True,sharey=True)
    audit=[]
    for r,(field,unit,cm) in enumerate(FIELDS):
        rng=shared_limits(ds,field,xlim,ylim)
        images=[]
        for j,d in enumerate(ds):
            ax=axs[r,j]
            if rng is not None: im=draw(ax,d,field,(xlim,ylim),rng,cm)
            else: im=None;ax.text(.5,.5,'N/A — field not available',transform=ax.transAxes,ha='center',va='center')
            if im is not None: images.append(im)
            if r==0:ax.set_title(names[j],weight='bold',fontsize=17)
            if j==0:ax.set_ylabel('Elevation (m)\n'+field,fontsize=14)
            if r==2:ax.set_xlabel('Distance from LiDAR (m)')
            audit.append(dict(site=site,case=names[j],field=field,
                              available=(field+'_grid' in d),
                              sampled_times=';'.join(map(str,d['actual_times'])),
                              source_dimensions=';'.join(map(str,d.get('SourceU_dimensions',[])))))
        if images:
            cb=fig.colorbar(images[-1],ax=axs[r,:].tolist(),fraction=.017,pad=.012)
            cb.set_label(unit,fontsize=12)
    fig.subplots_adjust(left=.075,right=.9,top=.93,bottom=.07,wspace=.10,hspace=.17)
    OUT.mkdir(parents=True,exist_ok=True)
    name=f'{site}_NoDA_DA_IC_WS_TKE_SourceU_3x3'
    fig.savefig(OUT/(name+'.pdf'),bbox_inches='tight')
    fig.savefig(OUT/(name+'.png'),dpi=350,bbox_inches='tight')
    plt.close(fig)
    return audit

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    audit=[];errors=[]
    for site in ('S1_15','S2_20'):
        try:
            audit.extend(compare(site));print('OK',site)
        except Exception as e:
            errors.append((site,str(e)));print('FAILED',site,repr(e))
    with (OUT/'3case_cloud_audit.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['site','case','field','available','sampled_times','source_dimensions'])
        w.writeheader();w.writerows(audit)
    if errors:raise SystemExit('Incomplete: '+repr(errors))
if __name__=='__main__':main()
