"""Reader of the particle-level files of the shower production (written by gen/vpolgen and gen/vpolhepmc through
gen/vpolshower.h; schema in planning/shower_production/pilot_shower.md), and an implementation of MiniAOD's packing
written from the CMSSW source independently of the writer's (the format validation compares the two).

Environment: coffea container or mambaforge dev (uproot, awkward, numpy).
"""
import awkward as ak
import numpy as np
import uproot

I16MAX = 32767
F16MAX = np.float32(65504.0)       # MiniFloatConverter::max()
PHI_RANGE = np.float32(3.2)        # PackedCandidate's 3.2f, promoted to double when packing
ETA_RANGE = np.float32(6.0)
# Truth level (ii) roles (Truth_role) and parton-system bits (Part_system), as in vpolshower.h
ROLES = {'top': 0, 'W_last': 1, 'b_decay': 2, 'W_decay': 3, 'fermion': 4, 'antifermion': 5, 'b_last': 6}
SYSTEMS = {'hadW': 1, 'lepW': 2, 'bTop': 4, 'top': 8, 'ISR': 16, 'MPI': 32, 'remnant': 64, 'other': 128}
FLAGS = {'fromB': 1, 'fromC': 2, 'fromTau': 4, 'hasVertex': 8}


def float32to16round(x):
    """uint16 half of float32 x by MiniFloatConverter::float32to16round (libminifloat.h:24-36): normal numbers round
    half up on the dropped bit 12 except at mantissa 1023 (no carry into the exponent); subnormals and overflow are
    cropped as its tables do (libminifloat.cc:56-82)."""
    u = np.asarray(x, dtype=np.float32).view(np.uint32).astype(np.int64)
    sign = (u >> 16) & 0x8000
    e = ((u >> 23) & 0xFF) - 127
    mant = u & 0x7FFFFF
    out = np.zeros_like(u)
    normal = (e >= -14) & (e <= 15)
    b2 = mant >> 12
    m10 = b2 >> 1
    out = np.where(normal, ((e + 15) << 10) + m10 + ((b2 & 1) & (m10 < 1023)), out)
    sub = (e < -14) & (e >= -24)
    es = np.where(sub, e, -15)
    out = np.where(sub, (0x400 >> (-es - 14)) + (mant >> (-es - 1)), out)
    out = np.where((e > 15) & (e < 128), 0x7C00, out)
    out = np.where(e == 128, 0x7C00 + (mant >> 13), out)
    return (out | sign).astype(np.uint16)


def float16to32(h):
    """float32 value of IEEE half bits h (MiniFloatConverter::float16to32 decodes the same)."""
    return np.asarray(h, dtype=np.uint16).view(np.float16).astype(np.float32)


def _round(x):
    """std::round: half away from zero (np.round rounds half to even)."""
    return np.sign(x) * np.floor(np.abs(x) + 0.5)


def packable(eta):
    """Whether eta fits PackedCandidate's int16 (else the particle is in the unpacked Fwd_ list)."""
    eta = np.asarray(eta, dtype=np.float64)
    return np.isfinite(eta) & (np.abs(_round(eta / 6.0 * I16MAX)) <= I16MAX)


def pack(pt, eta, phi, mass):
    """(pt16, eta16, phi16, mass16) of PackedCandidate::pack (PackedCandidate.cc:17-22) from double-precision pt, eta,
    phi, mass; eta must be packable."""
    pt32 = np.minimum(np.asarray(pt, dtype=np.float64).astype(np.float32), F16MAX)
    eta16 = _round(np.asarray(eta, dtype=np.float64) / np.float64(ETA_RANGE) * I16MAX).astype(np.int16)
    phi16 = _round(np.asarray(phi, dtype=np.float64) / np.float64(PHI_RANGE) * I16MAX).astype(np.int16)
    return (float32to16round(pt32), eta16, phi16,
            float32to16round(np.asarray(mass, dtype=np.float64).astype(np.float32)))


def unpack(pt16, eta16, phi16, mass16):
    """(pt, eta, phi, mass) in float64 of PackedCandidate::unpack (PackedCandidate.cc:60-70): float32 arithmetic
    where CMSSW's is float, and its phi shift of +-0.1 pT (pT < 1) or 0.1/pT steps that breaks degenerate angles."""
    pt = float16to32(pt16)
    with np.errstate(divide='ignore'):
        shift = np.where(pt < 1.0, 0.1 * pt.astype(np.float64), 0.1 / pt.astype(np.float64))
    sign = np.where((pt * np.float32(10)).astype(np.int64) % 2 == 0, 1.0, -1.0)
    phi = (np.asarray(phi16, dtype=np.int16).astype(np.float32) * PHI_RANGE / np.float32(I16MAX)).astype(np.float64) \
        + sign * shift * 3.2 / I16MAX
    eta = np.asarray(eta16, dtype=np.int16).astype(np.float32) * ETA_RANGE / np.float32(I16MAX)
    return pt.astype(np.float64), eta.astype(np.float64), phi, float16to32(mass16).astype(np.float64)


def ptEtaPhi(px, py, pz):
    pt = np.hypot(px, py)
    with np.errstate(divide='ignore'):
        eta = np.where(pt > 0, np.arcsinh(pz / np.where(pt > 0, pt, 1.0)), np.copysign(1e9, pz))
    return pt, eta, np.arctan2(py, px)


def events(paths, branches=None, entry_stop=None):
    """Events of one or more files as an awkward array (uproot; branches: names or patterns, default all)."""
    paths = [paths] if isinstance(paths, str) else list(paths)
    if entry_stop is not None:
        return uproot.open(paths[0])['Events'].arrays(filter_name=branches, entry_stop=entry_stop)
    return uproot.concatenate([p + ':Events' for p in paths], filter_name=branches)


def meta(paths):
    """Meta entries of the files (one per generator segment), as a list of dicts."""
    paths = [paths] if isinstance(paths, str) else list(paths)
    out = []
    for p in paths:
        m = uproot.open(p)['Meta'].arrays(library='np')
        for i in range(len(m['nEvents'])):
            out.append({k: (v[i].tolist() if hasattr(v[i], 'tolist') else v[i]) for k, v in m.items()})
    return out


def particles(ev):
    """All final-state particles of each event: the packed ones unpacked by MiniAOD's rule, then the Fwd_ ones;
    fields pt, eta, phi, mass (float64), pdgId, flags, string, system, fwd (bool)."""
    n = ak.num(ev.Part_pt)
    pt, eta, phi, m = unpack(*(ak.to_numpy(ak.flatten(ev['Part_' + c])) for c in ('pt', 'eta', 'phi', 'mass')))
    packed = {'pt': pt, 'eta': eta, 'phi': phi, 'mass': m}
    fpt, feta, fphi = ptEtaPhi(*(ak.to_numpy(ak.flatten(ev['Fwd_' + c])).astype(np.float64) for c in ('px', 'py', 'pz')))
    fwd = {'pt': fpt, 'eta': feta, 'phi': fphi, 'mass': ak.to_numpy(ak.flatten(ev.Fwd_mass)).astype(np.float64)}
    nf = ak.num(ev.Fwd_px)
    for c in ('pdgId', 'flags', 'string', 'system'):
        packed[c] = ak.to_numpy(ak.flatten(ev['Part_' + c]))
        fwd[c] = ak.to_numpy(ak.flatten(ev['Fwd_' + c]))
    packed['fwd'] = np.zeros(len(pt), bool)
    fwd['fwd'] = np.ones(len(fpt), bool)
    a = ak.unflatten(ak.zip({k: v for k, v in packed.items()}), n)
    b = ak.unflatten(ak.zip({k: v for k, v in fwd.items()}), nf)
    return ak.concatenate([a, b], axis=1)


def objects(ev, group):
    """Fixed-size object group 'Hard', 'Truth' or 'BHad' as an awkward record array with E computed from the stored
    float32 momentum and mass (in float64)."""
    keys = [k[len(group) + 1:] for k in ev.fields if k.startswith(group + '_')]
    rec = {k: ev[group + '_' + k] for k in keys}
    px, py, pz, m = (ak.values_astype(rec[c], np.float64) for c in ('px', 'py', 'pz', 'mass'))
    rec['E'] = np.sqrt(px ** 2 + py ** 2 + pz ** 2 + m ** 2)
    return ak.zip(rec)


def truth(ev, role, top):
    """(E, px, py, pz) arrays (4, n) of the truth object of `role` (ROLES key) on side `top` (0 the top, 1 the
    antitop); every event must have exactly one."""
    t = objects(ev, 'Truth')
    sel = t[(t.role == ROLES[role]) & (t.top == top)]
    if not ak.all(ak.num(sel) == 1):
        raise ValueError('%d events without exactly one %s of side %d' % (ak.sum(ak.num(sel) != 1), role, top))
    return np.stack([ak.to_numpy(ak.flatten(sel[c])).astype(np.float64) for c in ('E', 'px', 'py', 'pz')])


def eventIds(ev):
    """LHE ids N = 100000 chunk + index (lheChain.eventId) of the events."""
    from lheChain import eventId
    return eventId(ak.to_numpy(ev.lheChunk), ak.to_numpy(ev.lheIndex))


def commonEvents(idsNominal, idsVariation):
    """The lost-events rule of plan 4.5: events missing (skipped, dropped or flagged) in either sample leave both.
    Returns (keep mask of the nominal rows, keep mask of the variation rows, counts dict); ids must be unique per
    sample."""
    for ids, name in ((idsNominal, 'nominal'), (idsVariation, 'variation')):
        if len(np.unique(ids)) != len(ids):
            raise ValueError('repeated LHE ids in the %s' % name)
    common = np.intersect1d(idsNominal, idsVariation)
    kn, kv = np.isin(idsNominal, common), np.isin(idsVariation, common)
    return kn, kv, {'common': len(common), 'onlyNominal': int((~kn).sum()), 'onlyVariation': int((~kv).sum())}
