#!anaconda/2-Python2.7.16-new-wxl/bin/python
# -*- coding: utf-8 -*-
"""
Height-wise measured TKE scaling with trend-decay extrapolation above top level.

- 有数据的高度: 分段线性插值 k_used(z)
- 高于最高实测高度: 用顶端若干点对 ln(k) = a + b z 做最小二乘拟合, 外推 k(z)=exp(a+b z)
- 低于最低高度: 钳制为最低高度的 k
- 以 k_used 合成脉动, 保证 E[u'^2+v'^2+w'^2] = 2 k_used

Usage:
    ./data_rewrite.py <oldVectorFile> <kFile> <zFile> <newFile> <measProfileFile> [seed] [tailN]

Inputs:
    oldVectorFile: 采样得到的速度向量文件 (N,(,(Ux Uy Uz),...))
    kFile        : 原始 k 列表 (N,(,k,...)) 仅用于长度校验
    zFile        : 每个样点高度 (N,(,z,...))
    newFile      : 输出 vectorAverageField
    measProfileFile: 实测剖面:
        M
        (
        z1  k1
        z2  k2
        ...
        )

Options:
    seed  : 随机种子(可重复)
    tailN : 顶部用于外推拟合的点数 (默认 3; 至少 2 才能拟合)

Note:
    采用 U(-1,1) 独立噪声，(a_x,a_y,a_z)=(1,0.8,0.5)，F=sqrt(6/sum(a_i^2))，
    从而 E[u'^2+v'^2+w'^2]=2k_used。
"""

from __future__ import print_function
import sys, math, random

# ==== constants ====
A_X, A_Y, A_Z = 1.0, 0.8, 0.5
SUM_A2 = A_X**2 + A_Y**2 + A_Z**2      # 1.89
F_CONST = math.sqrt(6.0 / SUM_A2)      # ~1.781  (for U(-1,1): Var=1/3)
EPS_K   = 1e-12

# ==== IO helpers ====
def _read_first_count(fid):
    line = '\n'
    while line == '\n':
        line = fid.readline()
        if line == '':
            raise ValueError("Empty/EOF before count")
    return int(line.strip())

def _maybe_skip_paren(fid):
    pos = fid.tell()
    line = '\n'
    while line == '\n':
        line = fid.readline()
        if line == '':
            return
    if line.strip() != '(':
        fid.seek(pos)

def _read_vectors(path):
    vecs=[]
    with open(path,'r') as f:
        n=_read_first_count(f)
        _maybe_skip_paren(f)
        for i in range(n):
            s=f.readline()
            if s=='': raise ValueError("Unexpected EOF @vectors i=%d"%i)
            s=s.strip()
            if s.startswith('('): s=s[1:]
            if s.endswith(')'): s=s[:-1]
            p=s.split()
            if len(p)<3: raise ValueError("Bad vector line @%d: %r"%(i,s))
            vecs.append([float(p[0]),float(p[1]),float(p[2])])
    return vecs

def _read_scalars(path):
    vals=[]
    with open(path,'r') as f:
        n=_read_first_count(f)
        _maybe_skip_paren(f)
        for i in range(n):
            s=f.readline()
            if s=='': raise ValueError("Unexpected EOF @scalars i=%d"%i)
            s=s.strip()
            if s.startswith('(') and s.endswith(')'):
                s=s[1:-1].strip()
            if not s: raise ValueError("Empty scalar line @%d"%i)
            vals.append(float(s.split()[0]))
    return vals

def _read_profile_2col(path):
    zs, ks=[],[]
    with open(path,'r') as f:
        m=_read_first_count(f)
        _maybe_skip_paren(f)
        for i in range(m):
            s=f.readline()
            if s=='': raise ValueError("Unexpected EOF @profile i=%d"%i)
            s=s.strip()
            if s.startswith('(') and s.endswith(')'):
                s=s[1:-1].strip()
            p=s.split()
            if len(p)<2: raise ValueError("Bad profile line @%d: %r"%(i,s))
            z=float(p[0]); k=max(float(p[1]), EPS_K)
            zs.append(z); ks.append(k)
    # sort by z
    pairs=sorted(zip(zs,ks), key=lambda t:t[0])
    return [z for z,_ in pairs], [k for _,k in pairs]

def _write_vectorAverageField(path, vecs):
    n=len(vecs)
    with open(path,'w') as f:
        f.write('/*--------------------------------*- C++ -*----------------------------------*\\\n')
        f.write('| =========                 |                                                 |\n')
        f.write('| \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |\n')
        f.write('|  \\\\    /   O peration     | Version:  1.6                                   |\n')
        f.write('|   \\\\  /    A nd           | Web:      http://www.OpenFOAM.org               |\n')
        f.write('|    \\\\/     M anipulation  |                                                 |\n')
        f.write('\\*---------------------------------------------------------------------------*/\n')
        f.write('FoamFile\n{\n    version 2.0;\n    format ascii;\n')
        f.write('    class vectorAverageField;\n    object values;\n}\n')
        f.write('// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n')
        f.write('// Average\n(0 0 0)\n\n\n')
        f.write(str(n)+'\n(\n')
        for u in vecs:
            f.write('({} {} {})\n'.format(repr(u[0]), repr(u[1]), repr(u[2])))
        f.write(')\n')

# ==== interpolation / extrapolation helpers ====
def _interp_linear(zq, ztab, ktab):
    """Piecewise-linear interpolation within range; caller guarantees zq in [min,max]."""
    # 顺序遍历足够快
    for j in range(len(ztab)-1):
        z0,z1 = ztab[j], ztab[j+1]
        if zq <= z1:
            k0,k1 = ktab[j], ktab[j+1]
            t = (zq - z0) / max(z1 - z0, 1e-12)
            return k0 + t*(k1 - k0)
    return ktab[-1]

def _fit_log_linear_top(ztab, ktab, tailN):
    """
    用顶部 tailN 个点拟合 ln(k) = a + b z.
    返回 (a,b, ok)
    """
    m = len(ztab)
    tailN = max(2, min(tailN, m))
    zs = ztab[-tailN:]
    ks = ktab[-tailN:]
    # 过滤掉非正值（已在读入时做过 EPS_K，理论不会<=0，这里再防御一次）
    X=[]; Y=[]
    for z,k in zip(zs,ks):
        if k>0.0:
            X.append(z); Y.append(math.log(k))
    if len(X) < 2:
        return (0.0, 0.0, False)
    # 普通最小二乘
    n=len(X)
    sx=sum(X); sy=sum(Y)
    sxx=sum([x*x for x in X]); sxy=sum([X[i]*Y[i] for i in range(n)])
    denom = n*sxx - sx*sx
    if abs(denom) < 1e-12:
        return (0.0, 0.0, False)
    b = (n*sxy - sx*sy)/denom
    a = (sy - b*sx)/n
    return (a,b,True)

def _k_used_from_profile(z, ztab, ktab, tail_fit):
    """
    组合：下端钳制 + 区间线性插值 + 上端对数线性外推
    tail_fit: (a,b,ok) from ln k = a + b z
    """
    if z <= ztab[0]:
        return ktab[0]
    if z < ztab[-1]:
        return _interp_linear(z, ztab, ktab)
    # z >= top
    a,b,ok = tail_fit
    if ok:
        k = math.exp(a + b*z)
        # 防止数值极端
        return max(k, EPS_K)
    else:
        # 拟合失败则退化为顶层常值
        return ktab[-1]

# ==== main ====
def main(argv):
    if len(argv) < 6:
        print("Usage: ./data_rewrite.py <oldVectorFile> <kFile> <zFile> <newFile> <measProfileFile> [seed] [tailN]")
        sys.exit(1)

    oldVec, kFile, zFile, newFile, profFile = argv[1], argv[2], argv[3], argv[4], argv[5]
    seed  = int(argv[6]) if len(argv)>=7 else None
    tailN = int(argv[7]) if len(argv)>=8 else 3
    if seed is not None:
        random.seed(seed)

    base_vecs = _read_vectors(oldVec)   # Nx3
    k_vals    = _read_scalars(kFile)    # N (仅作长度校验)
    z_vals    = _read_scalars(zFile)    # N
    if not (len(base_vecs)==len(k_vals)==len(z_vals)):
        raise ValueError("Counts mismatch: vecs={}, k={}, z={}".format(len(base_vecs),len(k_vals),len(z_vals)))

    ztab, ktab = _read_profile_2col(profFile)
    if len(ztab) < 2:
        raise ValueError("Measured profile must have at least 2 valid points for interpolation/extrapolation.")

    a,b,ok = _fit_log_linear_top(ztab, ktab, tailN)
    msg = "[Info] Top-fit: "
    if ok:
        msg += "ln k = {:.4f} + ({:.4f}) z  (tailN={})".format(a,b,tailN)
    else:
        msg += "FAILED, will clamp to top value"
    print(msg)
    print("[Info] Profile: z in [{:.2f},{:.2f}] m, levels={}"
          .format(ztab[0], ztab[-1], len(ztab)))

    # 逐点得到 k_used
    k_used=[]
    for z in z_vals:
        ku = _k_used_from_profile(z, ztab, ktab, (a,b,ok))
        k_used.append(max(ku, EPS_K))

    # 合成脉动
    out_vecs=[]
    for i in range(len(base_vecs)):
        Ux0,Uy0,Uz0=base_vecs[i]
        k = k_used[i]
        scale = F_CONST * math.sqrt(k)
        rx,ry,rz = random.uniform(-1,1), random.uniform(-1,1), random.uniform(-1,1)
        u = Ux0 + A_X*scale*rx
        v = Uy0 + A_Y*scale*ry
        w = Uz0 + A_Z*scale*rz
        out_vecs.append([u,v,w])

    _write_vectorAverageField(newFile, out_vecs)
    print("[Done] Wrote {}\n[Summary] N={} | z-range: [{:.2f},{:.2f}] -> k_used(min,max)=({:.4g},{:.4g})"
          .format(newFile, len(out_vecs), min(z_vals), max(z_vals), min(k_used), max(k_used)))

if __name__ == "__main__":
    main(sys.argv)
