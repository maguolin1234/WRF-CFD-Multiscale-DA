#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paper 2 local SCI plots. Requires numeric NPZ exports from HPC 02 v4.
Site 1: 4-set means of WRF-Nudge-CFD / CFD-DA3 / CFD-DA3+IC, 2x4 U2-D1.
Site 2 04: both cases use four-set means (not time-matched differences).
Site 2 20: all three cases use four-set means; 2x4 layout.
No station labels or station vertical lines are drawn.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(r'C:\PAPER2_DATA\2022.3\paper\中微尺度耦合_资料同化——微尺度\figure\tu7\3.4\yuntu\paper2_CFD_3case_cloud_HPC')
OUT = ROOT / 'COMPARISONS_LOCAL_SITE1_v9_LIDAR_EXTERNAL_COLORBARS'
FIELDS = [('WS','Wind speed (m s$^{-1}$)','turbo'),
          ('TKE','Total LES TKE (m$^2$ s$^{-2}$)','viridis'),
          ('SourceU_mean_mag','Mean $|SourceU|$ (solver units)','magma')]
plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','DejaVu Serif'],
 'font.size':13,'axes.labelsize':14,'axes.titlesize':15,'xtick.labelsize':11,
 'ytick.labelsize':11,'pdf.fonttype':42,'savefig.bbox':'tight'})

# Matches the nested outputs of 02_plot_VTK_HPC_v4_ALL_SETS_AND_MEAN.
# A missing numerical export causes an explicit error, never a silent fallback.
CASE_TIMESETS = {
    'S1_15_NoDA': (1790,2390,2990,3600),
    'S1_15_DA': (2981,3581,4181,4781),
    'S1_15_IC': (2981,3581,4181,4781),
    'S2_04_NoDA': (5300,5900,6500,7100),
    'S2_04_modk_inflow': (5390,5990,6590,7190),
    'S2_20_NoDA': (5390,5990,6590,7190),
    'S2_20_DA': (5390,5990,6590,7190),
    'S2_20_IC': (5390,5990,6590,7190),
}

def read_case(case, times):
    times = tuple(int(t) for t in times)
    if len(times) == 1:
        tag = 'set%d' % times[0]
    elif times == CASE_TIMESETS[case]:
        tag = 'mean%dsets' % len(times)
    else:
        raise ValueError('Unsupported group of sets for %s: %s' % (case,times))
    if case == 'S2_04_modk_inflow' and len(times) == 4:
        return build_modk_four_mean(case, times)
    export_key = case + '_' + tag
    p = ROOT / case / tag / (export_key + '_cloud_fields.npz')
    if not p.exists():
        raise FileNotFoundError(
            'Missing export: %s\\nOn HPC, ensure the VTK for this set exists, '
            'then run 02_plot_VTK_HPC_v4_ALL_SETS_AND_MEAN. '
            'The original V3 extract did not request Site 1 DA set5381.' % p)
    with np.load(p,allow_pickle=False) as fp:
        data = {k:fp[k] for k in fp.files}
    actual = np.asarray(data['actual_times'],float)
    if actual.size != len(times) or not np.allclose(actual,np.asarray(times,float),
                                                     rtol=0,atol=30):
        raise ValueError('%s: times are %s, expected %s' % (p,actual,times))
    print('READ',case,tag,'times',actual.tolist())
    return data


def build_modk_four_mean(case, times):
    """Create a four-time numerical mean from the *single-set* HPC exports.

    The existing mean6sets export MUST NOT be used here. All fields must live
    on identical grids, or we fail loudly instead of averaging misaligned data.
    """
    inputs=[]
    for t in times:
        key=case+'_set'+str(t)
        path=ROOT / case / ('set'+str(t)) / (key+'_cloud_fields.npz')
        if not path.exists():
            raise FileNotFoundError('Missing single-set numerical export for mod_k_inflow: '+str(path))
        with np.load(path,allow_pickle=False) as fp:
            data={k:fp[k] for k in fp.files}
        actual=np.asarray(data['actual_times'],float)
        if actual.size!=1 or abs(actual[0]-t)>30:
            raise ValueError('Incorrect time in %s: %s; expected %s'%(path,actual,t))
        inputs.append(data)

    reference=inputs[0]
    for d in inputs[1:]:
        for k in ('terrain_s','terrain_z','station_s','WS_s','WS_z',
                  'TKE_s','TKE_z','SourceU_mean_mag_s','SourceU_mean_mag_z'):
            if k in reference or k in d:
                if k not in reference or k not in d or not np.allclose(
                        reference[k],d[k],rtol=1e-6,atol=1e-5,equal_nan=True):
                    raise ValueError('mod_k_inflow grid mismatch for '+k)
        if str(reference['period'].item())!=str(d['period'].item()):
            raise ValueError('mod_k_inflow period mismatch')
    mean=dict(reference)
    for field in ('WS','TKE','SourceU_mean_mag'):
        gkey=field+'_grid'
        available=[gkey in d for d in inputs]
        if any(available) and not all(available):
            raise ValueError('Field %s missing in some mod_k_inflow sets'%field)
        if all(available):
            a=np.stack([np.asarray(d[gkey],float) for d in inputs])
            count=np.sum(np.isfinite(a),axis=0)
            total=np.nansum(a,axis=0)
            mean[gkey]=np.divide(total,count,out=np.full_like(total,np.nan),where=count>0)
    mean['actual_times']=np.asarray(times,float)
    print('BUILT four-set mean (not six-set):',case,list(times))
    return mean

def station(d,label):
    loc={str(k):float(x) for k,x in zip(d['station_labels'],d['station_s'])}
    if label not in loc:
        raise ValueError('Missing station '+label)
    return loc[label]

def limits_for(d):
    x0,x1=station(d,'U2'),station(d,'D1')
    if x1<=x0:raise ValueError('U2 and D1 order is reversed')
    ts=np.asarray(d['terrain_s'],float);tz=np.asarray(d['terrain_z'],float)
    m=(ts>=x0)&(ts<=x1)
    if not m.any():raise ValueError('No terrain in U2-D1')
    return ((x0,x1),(float(np.nanmin(tz[m]))-20,
                     float(np.nanmax(tz[m]))+float(d['cloud_zmax_agl'])+15))

def scale(ds,field,ext):
    lo,hi=ext[0]; bottom,top=ext[1]; arrays=[]
    for d in ds:
        if field+'_grid' not in d:continue
        s=np.asarray(d[field+'_s'],float);z=np.asarray(d[field+'_z'],float)
        a=np.asarray(d[field+'_grid'],float)
        mm=(s>=lo)&(s<=hi);nn=(z>=bottom)&(z<=top)
        if mm.any() and nn.any():
            v=a[np.ix_(nn,mm)];v=v[np.isfinite(v)]
            if len(v):arrays.append(v)
    if not arrays:return None
    v=np.concatenate(arrays);low=float(np.quantile(v,.005));high=float(np.quantile(v,.995))
    if field!='WS':low=0.0
    if high<=low:high=low+1e-8
    return low,high

def panel(ax,d,field,extent,clim,cmap):
    xlim,ylim=extent
    ax.set_xlim(*xlim);ax.set_ylim(*ylim)
    mappable=None
    if field+'_grid' in d and clim is not None:
        s=np.asarray(d[field+'_s'],float);z=np.asarray(d[field+'_z'],float)
        g=np.asarray(d[field+'_grid'],float)
        # Render native grid and crop using axis limits, avoiding empty contours.
        mappable=ax.contourf(s,z,g,levels=np.linspace(*clim,51),cmap=cmap,extend='both')
    else:
        ax.text(.5,.55,'N/A — field unavailable',transform=ax.transAxes,
                ha='center',va='center',fontsize=11)
    ts=np.asarray(d['terrain_s'],float);tz=np.asarray(d['terrain_z'],float)
    m=(ts>=xlim[0])&(ts<=xlim[1]);
    ax.fill_between(ts[m],ylim[0]-100,tz[m],color='0.65',zorder=7)
    ax.plot(ts[m],tz[m],color='0.13',linewidth=1.5,zorder=8)
    # LiDAR location; unlike the old station markers this is the only vertical reference.
    ax.axvline(0.0, color='white', ls='--', lw=1.5, alpha=.94, zorder=9)
    ax.text(0.0, .965, 'LiDAR', transform=ax.get_xaxis_transform(),
            ha='center', va='top', fontsize=11, color='black', zorder=11,
            bbox=dict(facecolor='white', edgecolor='none', alpha=.78, pad=1.3))
    return mappable

def save(fig,name):
    OUT.mkdir(parents=True,exist_ok=True)
    fig.savefig(OUT/(name+'.png'),dpi=600,bbox_inches='tight')
    fig.savefig(OUT/(name+'.pdf'),bbox_inches='tight')
    plt.close(fig)
    print('SAVED',name)

def three_case(site, variant='main'):
    keys=[site+'_'+x for x in ('NoDA','DA','IC')]
    if site=='S1_15':
        choices={
            'main': ((1790,2390,2990,3600),(5381,),(4181,)),
            'single': ((3600,),(5381,),(4181,)),
            'four': ((1790,2390,2990,3600),
                     (2981,3581,4181,4781),(2981,3581,4181,4781)),
        }
        selected=choices[variant]
    elif site=='S2_20':
        selected=tuple(CASE_TIMESETS[k] for k in keys)
        variant='mean4sets'
    else:
        raise ValueError(site)
    ds=[read_case(k,t) for k,t in zip(keys,selected)]
    if len({str(d['period'].item()) for d in ds})!=1:
        raise ValueError('Different time periods among compared CFD cases')
    if np.ptp([float(d['obs_wd_deg']) for d in ds])>1e-5:
        raise ValueError('The compared planes have different orientations')
    extent=limits_for(ds[0])
    fig,axs=plt.subplots(2,4,figsize=(24.5,9.5),sharex=True,sharey=True)
    captions=['WRF-Nudge-CFD',
              'WRF-Nudge-CFD + CFD-DA3',
              'WRF-Nudge-CFD + CFD-DA3 + IC']
    # Allocate fixed, non-overlapping margins BEFORE creating detached colorbars.
    fig.subplots_adjust(left=.145,right=.902,top=.915,bottom=.105,
                        wspace=.11,hspace=.20)
    for row,(field,title,cmap) in enumerate(FIELDS[:2]):
        clim=scale(ds,field,extent)
        if clim is None:
            raise ValueError('No valid data for '+field)
        handles=[]
        for col,d in enumerate(ds):
            im=panel(axs[row,col],d,field,extent,clim,cmap)
            if im is not None:handles.append(im)
            if row==0:axs[row,col].set_title(captions[col],fontweight='bold',fontsize=14)
            if col==0:axs[row,col].set_ylabel('Elevation (m)',fontsize=14,labelpad=5)
        if handles:
            # Detached colorbar at the LEFT of the full figure, aligned to its row.
            pos=axs[row,0].get_position()
            cax=fig.add_axes([.055,pos.y0,.012,pos.height])
            cb=fig.colorbar(handles[-1],cax=cax)
            cb.set_label(title,fontsize=12,labelpad=6)
            cb.ax.yaxis.set_ticks_position('left')
            cb.ax.yaxis.set_label_position('left')
            cb.ax.tick_params(labelsize=10)
    clim=scale(ds[1:],'SourceU_mean_mag',extent)
    src_handles=[]
    for row,d in enumerate(ds[1:]):
        im=panel(axs[row,3],d,'SourceU_mean_mag',extent,clim,'magma')
        axs[row,3].set_title('CFD-DA3: SourceU' if row==0
                             else 'CFD-DA3 + IC: SourceU',
                             fontweight='bold',fontsize=14)
        if im is not None:src_handles.append(im)
    if src_handles:
        # Detached SourceU scale at extreme RIGHT, spanning both subplot rows.
        ptop=axs[0,3].get_position(); pbot=axs[1,3].get_position()
        cax=fig.add_axes([.938,pbot.y0,.012,ptop.y1-pbot.y0])
        cb=fig.colorbar(src_handles[-1],cax=cax)
        cb.set_label(FIELDS[2][1],fontsize=12,labelpad=7)
        cb.ax.tick_params(labelsize=10)
    for ax in axs[1,:]:
        ax.set_xlabel('Distance from LiDAR (m)',fontsize=13)
    save(fig,'S1_15_four_WRF_Nudge_CFD_DA3_IC_U2_D1_2x4_LIDAR_600DPI')

def modk_pair():
    keys=['S2_04_NoDA','S2_04_modk_inflow']
    ds=[read_case(k,CASE_TIMESETS[k]) for k in keys]
    if len({str(d['period'].item()) for d in ds})!=1:raise ValueError('Period mismatch')
    # Both use four samples, but their native CFD clock values differ by up to
    # 90 s. This is an illustrative cloud comparison, not a time-matched difference.
    extent=limits_for(ds[0]);fig,axs=plt.subplots(2,3,figsize=(16,8),sharex=True,sharey=True)
    for j,(field,title,cmap) in enumerate(FIELDS):
        clim=scale(ds,field,extent); handles=[]
        for i,d in enumerate(ds):
            im=panel(axs[i,j],d,field,extent,clim,cmap)
            if im is not None: handles.append(im)
            if i==0:axs[i,j].set_title(title,fontsize=14,fontweight='bold')
            if j==0:
                case_name=('WRF-Nudge-CFD' if i==0
                           else 'WRF-Nudge-CFD (mod_k_inflow)')
                axs[i,j].set_ylabel(case_name+'\nElevation (m)',fontsize=12)
        if handles:
            cb=fig.colorbar(handles[-1],ax=axs[:,j].tolist(),fraction=.02,pad=.012);cb.set_label(title)
    for ax in axs[1,:]:ax.set_xlabel('Distance from LiDAR (m)')
    fig.subplots_adjust(left=.07,right=.97,top=.93,bottom=.10,wspace=.24,hspace=.21)
    save(fig,'S2_04_WRF_Nudge_CFD_vs_modk_MEAN4_U2_D1_2x3')

def main():
    # Only the requested first figure; no Site 2 processing in this version.
    three_case('S1_15','four')

if __name__=='__main__':
    main()
