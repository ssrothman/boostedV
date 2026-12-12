"""Patch a MadGraph standalone of qq~ -> tt~ -> l+jets (two colour flows; JAMP(2) the octet flow q->t, q~->t~, JAMP(1)
the singlet flow, as MadGraph 3.6.4 numbers them here) so that every helicity of every call adds to COMMON /FLOWPRJ/:
PRJ(1) = |JAMP(2) + 3 JAMP(1)|^2 (the singlet colour state), PRJ(2) = |JAMP(1) + 3 JAMP(2)|^2 (the same with the flows
exchanged: the planted defect), PRJ(3) = 9|JAMP(1)|^2 + 9|JAMP(2)|^2 + 6 Re JAMP(1) JAMP(2)* (the colour sum without
the W pair's common factor 3). all_matrix.f gets RESETPRJ() and GETPRJ(OUT(3)) for allmatrix2py.
Checks: two colour flows, the octet flow carries the gluon structure alone (JAMP(2) = +-0.5 TMP_JAMP), one insertion
point per file. Usage: python3 patch_projection.py <standalone dir>"""
import glob
import os
import re
import sys

sub = os.path.join(sys.argv[1], 'SubProcesses')
DECL = ['      REAL*8 PRJ(3)', '      COMMON/FLOWPRJ/PRJ']
ACC = ['      PRJ(1) = PRJ(1) + ABS(JAMP(2) + 3D0*JAMP(1))**2',
       '      PRJ(2) = PRJ(2) + ABS(JAMP(1) + 3D0*JAMP(2))**2',
       '      PRJ(3) = PRJ(3) + 9D0*ABS(JAMP(1))**2 + 9D0*ABS(JAMP(2))**2',
       '     $ + 6D0*DBLE(JAMP(1)*DCONJG(JAMP(2)))']
for f in sorted(glob.glob(os.path.join(sub, 'P*', 'matrix.f'))):
    src = open(f).read().split('\n')
    if any('COMMON/FLOWPRJ/' in x for x in src):
        print('already patched', os.path.relpath(f, sub))
        continue
    assert any(re.match(r'\s+PARAMETER \(NWAVEFUNCS=\d+, NCOLOR=2\)', x) for x in src), f
    j2 = [i for i, x in enumerate(src) if x.startswith('      JAMP(2) =')]
    assert len(j2) == 1 and re.match(r'      JAMP\(2\) = \([+-]?5\.0+D-01\)\*TMP_JAMP\(\d+\)$', src[j2[0]]), f
    start = [i for i, x in enumerate(src) if re.match(r'\s+REAL\*8 FUNCTION M\d+_MATRIX\(', x)]
    decl = [i for i, x in enumerate(src) if x.strip().startswith('COMPLEX*16 AMP(NGRAPHS), JAMP(NCOLOR)')]
    zero = [i for i, x in enumerate(src) if re.match(r'\s+M\d+_MATRIX = 0\.D0$', x)]
    assert len(start) == 1 and len(decl) == 1 and len(zero) == 1 and start[0] < decl[0] < j2[0] < zero[0], f
    src = src[:decl[0] + 1] + DECL + src[decl[0] + 1:zero[0]] + ACC + src[zero[0]:]
    open(f, 'w').write('\n'.join(src))
    print('patched', os.path.relpath(f, sub))
am = os.path.join(sub, 'all_matrix.f')
if 'SUBROUTINE GETPRJ' not in open(am).read():
    open(am, 'a').write('''
      SUBROUTINE RESETPRJ()
      REAL*8 PRJ(3)
      COMMON/FLOWPRJ/PRJ
      PRJ(1) = 0D0
      PRJ(2) = 0D0
      PRJ(3) = 0D0
      END

      SUBROUTINE GETPRJ(OUT)
      REAL*8 OUT(3)
CF2PY INTENT(OUT) OUT
      REAL*8 PRJ(3)
      COMMON/FLOWPRJ/PRJ
      OUT(1) = PRJ(1)
      OUT(2) = PRJ(2)
      OUT(3) = PRJ(3)
      END
''')
