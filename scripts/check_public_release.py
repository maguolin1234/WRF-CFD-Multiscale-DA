#!/usr/bin/env python3
"""Perform data-free checks on the PUBLIC candidate package. Does not execute any HPC case."""
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
text_files=[]
for p in ROOT.rglob('*'):
    if p.is_file() and p.suffix.lower() not in {'.pyc','.png','.jpg','.pdf','.zip','.o','.mod','.exe'}:
        try: s=p.read_text(encoding='utf-8')
        except (UnicodeDecodeError,PermissionError):continue
        text_files.append((p,s))
critical=[]
for p,s in text_files:
    rel=str(p.relative_to(ROOT))
    if p.resolve()!=Path(__file__).resolve() and re.search(r'/data/home/[A-Za-z0-9_.-]+|/public1/home/[A-Za-z0-9_.-]+|(?<![A-Za-z])[HIG]:\\',s):
        critical.append(rel+': original source machine path')
    if p.resolve()!=Path(__file__).resolve() and re.search(r'DIAG_OBS_WS_100M\s*=\s*[0-9]',s):
        critical.append(rel+': original observational correction values')
if (ROOT/'openfoam/case_template/constant/ABLProperties').exists(): critical.append('original ABLProperties distributed')
if list(ROOT.rglob('*_bc.dat')): critical.append('observational boundary data distributed')
if list(ROOT.rglob('*.pyc')) or list(ROOT.rglob('*.so')): critical.append('compiled artifacts distributed')
if critical:
    print('FAIL: issues:',*critical,sep='\n - ')
    sys.exit(1)
print('PASS: static release checks on %d text files' % len(text_files))
print('Reminder: not a security, licensing, or HPC runtime certification')
