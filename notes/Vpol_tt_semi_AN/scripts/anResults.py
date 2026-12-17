"""Result files of the AN scripts, the interface between their two steps: the analysis step of a make_*.py (records and
fits, on condor) writes its numbers unrounded with writeResult, and the report step reads them with readResult and
writes the .tex tables, number macros and figures (locally, in seconds).

Files: result_<name>.json (dict; numpy arrays as nested lists, numpy scalars as numbers, inf and nan as Python's
Infinity and NaN) and, for arrays too large for JSON, result_<name>.npz. Its 'meta' dict gets the code version (env
VPOL_CODE_VERSION, set by submit_an.py and quick.py; else quickstamp.codeVersion()), the job (env VPOL_JOB; else
'local') and the UTC time.
Writing: to the directory of env VPOL_RESULTS if set, else the working directory (a submit_an.py job returns the files
in out.tar and, without --no-publish, copies them to EOSDIR). Reading: from VPOL_RESULTS if set, else from RESULTS, the
results the note is built from (the result_* files of the jobs' out.tar are copied there); VPOL_RESULTS may be an
xrootd URL (EOSDIR holds results of the hard-process mass join of before 2026-12-15), read with fsspec-xrootd, or
without it xrdcp to a temporary directory; never through the /eos mount.

The report step of a script reads result files only: it loads no record module (reportguard.py, which quick.py runs
on every report step, enforces it); a script imports those modules with lazyImport, so that they load when its
analysis step first uses them.

Environment: any python3 with numpy (reading from EOS: fsspec-xrootd or xrdcp).
"""
import datetime
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

EOS = 'root://cmseos.fnal.gov/'
EOSDIR = '/store/user/srothman/vpolresults'
RESULTS = '/uscms_data/d3/srothman/vpolgen/vpolresults'


def _plain(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, np.generic):
        return x.item()
    raise TypeError('not storable in a result file: %r' % type(x))


def writeResult(name, result, arrays=None):
    """Writes the dict `result` (its 'meta' completed) to result_<name>.json and the dict of numpy arrays `arrays`, if
    given, to result_<name>.npz; returns the path of the .json."""
    out = os.environ.get('VPOL_RESULTS') or '.'
    os.makedirs(out, exist_ok=True)
    code = os.environ.get('VPOL_CODE_VERSION') or importlib.import_module('quickstamp').codeVersion()
    meta = dict(result.get('meta', {}), code=code,
                job=os.environ.get('VPOL_JOB', 'local'),
                created=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    if arrays:
        meta['arrays'] = sorted(arrays)
        np.savez(os.path.join(out, 'result_%s.npz' % name), **arrays)
    path = os.path.join(out, 'result_%s.json' % name)
    with open(path, 'w') as f:
        json.dump(dict(result, meta=meta), f, indent=1, default=_plain)
    return path


def location(name):
    """Where readResult reads the file `name` (a path or an xrootd URL)."""
    return os.path.join(os.environ.get('VPOL_RESULTS') or RESULTS, name)


def _read(name, load):
    where = location(name)
    if not where.startswith('root://'):
        with open(where, 'rb') as f:
            return load(f)
    try:        # imported only here: the XRootD client's exit hook inspects every object, lazy modules included
        import fsspec
        import fsspec_xrootd  # noqa: F401  (registers root://)
    except ImportError:
        fsspec = None
    if fsspec is not None:
        with fsspec.open(where, 'rb') as f:
            return load(f)
    tmp = tempfile.mkdtemp()
    try:
        if subprocess.run(['xrdcp', '-s', where, tmp], check=False).returncode:
            raise FileNotFoundError(where)
        with open(os.path.join(tmp, name), 'rb') as f:
            return load(f)
    finally:
        shutil.rmtree(tmp)


def readResult(name):
    """The dict of result_<name>.json."""
    return _read('result_%s.json' % name, json.load)


def readArrays(name):
    """The arrays of result_<name>.npz, as a dict."""
    return _read('result_%s.npz' % name, lambda f: dict(np.load(f)))


def lazyImport(name):
    """The module `name`, executed only when one of its attributes is first used (importlib.util.LazyLoader)."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.find_spec(name)
    if spec is None:
        raise ImportError('no module named %r' % name)
    spec.loader = importlib.util.LazyLoader(spec.loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
