"""Runs the report step of a two-step AN script (make_X.py without --compute) under the rule of report steps: it loads
none of the record modules (FORBIDDEN, directly or through another script; anResults.lazyImport defers them to the
analysis step) and opens no record file (an .npz other than result_* and diag_*, or a <sample>_meta.json), so that its
outputs depend on the result files only. quick.py runs the report step of every --compute run through it. A violation
raises an ImportError or a PermissionError where it happens, and the run fails at the end even if the script caught
that error.

Environment: that of the script. Usage: python3 reportguard.py make_X.py [script arguments]
"""
import importlib.abc
import importlib.util
import os
import runpy
import sys

FORBIDDEN = ('records', 'lheTruth', 'ttcommon', 'vpolcommon', 'eventRecords', 'vpolio', 'slim_records')
_VIOLATIONS = []


class _Forbidden(importlib.abc.Loader):
    done = False        # set when the script has returned: exit hooks may touch a lazy module without using it

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        if _Forbidden.done:
            return
        _VIOLATIONS.append('loads %s' % module.__name__)
        raise ImportError('the report step loads %s: a report reads result files only (reportguard.py)' %
                          module.__name__)


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        return importlib.util.spec_from_loader(name, _Forbidden()) if name in FORBIDDEN else None


def _audit(event, args):
    if event == 'open' and isinstance(args[0], (str, bytes, os.PathLike)) and not _Forbidden.done:
        path = os.fsdecode(args[0])
        name = os.path.basename(path)
        if name.endswith(('.npz', '_meta.json')) and not name.startswith(('result_', 'diag_')):
            _VIOLATIONS.append('opens %s' % path)
            raise PermissionError('the report step opens the record file %s (reportguard.py)' % path)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    loaded = [m for m in FORBIDDEN if m in sys.modules]
    if loaded:
        raise SystemExit('reportguard: %s loaded before the script' % ', '.join(loaded))
    sys.meta_path.insert(0, _Finder())
    sys.addaudithook(_audit)
    sys.argv = sys.argv[1:]
    ended = None
    try:
        runpy.run_path(sys.argv[0], run_name='__main__')
    except SystemExit as e:
        ended = e
    finally:
        _Forbidden.done = True
    if _VIOLATIONS:
        raise SystemExit('reportguard: the report step %s' % '; '.join(_VIOLATIONS))
    if ended is not None:
        raise ended


if __name__ == '__main__':
    main()
