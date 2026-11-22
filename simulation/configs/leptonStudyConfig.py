"""Loads the lepton-study configuration YAML of leptonStudy_cfg.py (written by make_step2_config.py): no CMSSW needed."""
import yaml

REQUIRED = {'inputs', 'particleLevel', 'muonCorrections', 'electronCorrections', 'sources', 'muonVariables',
            'electronVariables', 'variants', 'triggers', 'output'}
OPTIONAL = {'lheVptMax', 'dressing'}


class ConfigError(ValueError):
    pass


def load(path):
    """The configuration dict; raises ConfigError for unknown or missing top-level keys or a variant naming no source."""
    with open(path) as f:
        cfg = yaml.safe_load(f)
    keys = set(cfg)
    if keys - REQUIRED - OPTIONAL or REQUIRED - keys:
        raise ConfigError('%s: unknown keys %s, missing keys %s' % (path, sorted(keys - REQUIRED - OPTIONAL),
                                                                    sorted(REQUIRED - keys)))
    sources = {s['name'] for s in cfg['sources']}
    schemes = cfg.get('dressing', {})
    bad = ['source %s: unknown dressing %s' % (s['name'], s['dressing']) for s in cfg['sources'] if s.get('dressing') and s['dressing'] not in schemes]
    bad += ['source %s: unknown base %s' % (s['name'], s['base']) for s in cfg['sources'] if s.get('base') and s['base'] not in sources]
    names = [v['name'] for v in cfg['variants']]
    problems = bad + ['variant %s: unknown source %s' % (v['name'], v['source']) for v in cfg['variants'] if v['source'] not in sources]
    if len(names) != len(set(names)):
        problems.append('duplicate variant names')
    if problems:
        raise ConfigError('%s: %s' % (path, '; '.join(problems)))
    return cfg
