#!/usr/bin/python3
"""PreToolUse hook: denies any tool call whose input names a path on the EOS FUSE mount (/eos/...). The same path
inside an xrootd URL (root://host//eos/...) is allowed: xrootd is how EOS is read here.

Reads the hook JSON on stdin; prints a deny decision, or nothing to let the call proceed.
"""
import json
import re
import sys

# a token is a maximal run of characters that can appear in a path or URL
TOKEN = re.compile(r'[^\s\'"`;|&<>()=,]+')
EOS = re.compile(r'(^|[^\w.])/eos(/|$)')


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def fuseTokens(text):
    """Tokens that name /eos outside an xrootd URL, per simple command: in `xrdfs root://host ...` and
    `eos root://host ...` the path arguments are xrootd paths, not FUSE ones."""
    bad = []
    # a redirection target is its own part, so `xrdfs ... > /eos/...` is still checked
    for part in re.split(r'[;|&\n()`<>]', text):
        toks = TOKEN.findall(part)
        bad += [t for t in toks[xrootdArgs(toks):] if EOS.search(t) and not re.match(r'x?root://', t)]
    return bad


# what may precede the command word: wrappers, their flags and durations, VAR=value assignments (TOKEN splits at '=')
PREFIX = re.compile(r'timeout|time|nice|nohup|env|command|exec|stdbuf|-\S*|\d+[smhd]?|[A-Z_][A-Z0-9_]*|x?root://\S*')


def xrootdArgs(toks):
    """Index of the first token checked: past the arguments when the command is `xrdfs|eos root://host ...`, else 0."""
    for i, t in enumerate(toks):
        if re.fullmatch(r'(.*/)?(xrdfs|eos)', t):
            return len(toks) if i + 1 < len(toks) and re.match(r'x?root://', toks[i + 1]) else 0
        if not PREFIX.fullmatch(t):
            return 0
    return 0


# Tools whose input carries free text (file contents, search regexes): only these keys name paths. Commands are
# scanned whole, heredocs included, since a script can open any path.
PATH_KEYS = {'Read': ('file_path',), 'Edit': ('file_path',), 'Write': ('file_path',), 'NotebookEdit': ('notebook_path',),
             'Glob': ('path', 'pattern'), 'Grep': ('path', 'glob')}


def main():
    event = json.load(sys.stdin)
    inp = event.get('tool_input', {})
    keys = PATH_KEYS.get(event.get('tool_name'))
    if keys is not None:
        inp = {k: inp[k] for k in keys if k in inp}
    bad = [t for s in strings(inp) for t in fuseTokens(s)]
    if bad:
        print(json.dumps({'hookSpecificOutput': {
            'hookEventName': 'PreToolUse',
            'permissionDecision': 'deny',
            'permissionDecisionReason': ('Blocked by .claude/hooks/block_eos_fuse.py: never use the EOS FUSE mount (%s). '
                                         'Use xrootd: xrdfs root://cmseos.fnal.gov ls /store/..., '
                                         'xrdcp root://cmseos.fnal.gov//store/... .' % ', '.join(sorted(set(bad))[:3]))}}))


if __name__ == '__main__':
    main()
