"""Check UTF-8 SRT files offline and preview or write conservative repairs."""
import argparse
import json
import re
import sys
from dataclasses import dataclass, replace
from pathlib import Path

STAMP = re.compile(r'([0-9]{2,8}):([0-5][0-9]):([0-5][0-9])[,.]([0-9]{3})')
LIMIT = 8 * 1024 * 1024


@dataclass(frozen=True)
class Cue:
    number: int
    start: int
    end: int
    text: str


def parse_stamp(value):
    match = STAMP.fullmatch(value.strip())
    if not match:
        raise ValueError('invalid timestamp')
    h, m, s, ms = map(int, match.groups())
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def stamp(value):
    seconds, ms = divmod(value, 1000)
    minutes, s = divmod(seconds, 60)
    h, m = divmod(minutes, 60)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def blocks(content):
    lines = []
    for line in content.removeprefix('\ufeff').replace('\r\n', '\n').replace('\r', '\n').split('\n'):
        if line.strip():
            lines.append(line)
        elif lines:
            yield lines
            lines = []
    if lines:
        yield lines


def parse(content):
    cues, errors = [], []
    for i, lines in enumerate(blocks(content), 1):
        try:
            if len(lines) < 3 or not re.fullmatch(r'[0-9]{1,12}', lines[0].strip()):
                raise ValueError('missing or invalid number, timing or text')
            parts = lines[1].split('-->')
            if len(parts) != 2:
                raise ValueError('invalid timing separator')
            start, end = map(parse_stamp, parts)
            if end <= start:
                raise ValueError('end must be later than start')
            text = '\n'.join(lines[2:])
            if '-->' in text:
                raise ValueError('unexpected arrow in text; check blank line between cues')
            if '\x00' in text:
                raise ValueError('NUL in text')
            cues.append(Cue(int(lines[0]), start, end, text))
        except ValueError as exc:
            errors.append(f'Block {i}: {exc}')
    if not cues and not errors:
        errors.append('Empty subtitle file')
    return cues, errors


def inspect(cues):
    issues = []
    for i, cue in enumerate(cues):
        if cue.number != i + 1:
            issues.append(f'Cue {i+1}: expected number {i+1}, got {cue.number}')
        if i and cue.start < cues[i-1].start:
            issues.append(f'Cue {i+1}: out-of-order start')
    # Keep the longest active interval, even across nested shorter cues.
    latest = -1
    for position, cue in sorted(enumerate(cues, 1), key=lambda item: item[1].start):
        if cue.start < latest:
            issues.append(f'Cue {position}: overlaps cue {owner}')
        if cue.end > latest:
            latest, owner = cue.end, position
    return issues


def repair(cues, trim=False):
    result = [replace(c, number=i) for i, c in
              enumerate(sorted(cues, key=lambda c: c.start), 1)]
    if trim:
        for i, b in enumerate(result[1:]):
            a = result[i]
            if a.start == b.start:
                raise ValueError('same-start overlap cannot be trimmed safely')
            if a.end > b.start:
                result[i] = replace(a, end=b.start)
    return result


def serialize(cues):
    return '\n\n'.join(
        f'{c.number}\n{stamp(c.start)} --> {stamp(c.end)}\n{c.text}'
        for c in cues
    ) + '\n'


def process(path, args, report):
    if not path.is_file():
        raise ValueError('expected a regular file')
    with path.open('rb') as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError('file exceeds 8 MiB')
    cues, errors = parse(raw.decode('utf-8'))
    report.update(cues=len(cues), errors=errors)
    if errors:
        return 2
    report['issues'] = inspect(cues)
    if not (args.fix or args.preview):
        return int(bool(report['issues']))
    fixed = repair(cues, args.trim_overlaps)
    if inspect(fixed):
        report['errors'].append('Overlaps remain. Review before using --trim-overlaps.')
        return 1
    data = serialize(fixed).encode('utf-8')
    if len(data) > LIMIT or parse(data.decode('utf-8')) != (fixed, []):
        raise ValueError('output failed round-trip verification')
    ordered = sorted(enumerate(cues, 1), key=lambda item: item[1].start)
    report['changes'] = [
        dict(block=i, old_number=c.number, new_number=f.number,
             old_end_ms=c.end, new_end_ms=f.end)
        for (i, c), f in zip(ordered, fixed) if c != f or i != f.number
    ]
    report['bytes_changed'] = data != raw
    if args.fix:
        with args.fix.open('xb') as stream:
            stream.write(data)
        report['written'] = str(args.fix)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('inputs', nargs='+', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--fix', type=Path, metavar='NEW_FILE')
    mode.add_argument('--preview', action='store_true', help='plan changes without writing')
    parser.add_argument('--trim-overlaps', action='store_true', help='allow shorter cues')
    parser.add_argument('--json', action='store_true', help='one JSON array on stdout')
    args = parser.parse_args(argv)
    if args.fix and len(args.inputs) != 1:
        parser.error('--fix takes a single input')
    if args.trim_overlaps and not (args.preview or args.fix):
        parser.error('--trim-overlaps requires --preview or --fix')
    status = 0
    if args.json:
        print('[', end='')
    for index, path in enumerate(args.inputs):
        report = dict(path=str(path), issues=[], errors=[])
        try:
            code = process(path, args, report)
        except (OSError, ValueError) as exc:
            report['errors'].append(str(exc))
            code = 2
        status = max(status, code)
        if args.json:
            print(',' if index else '', json.dumps(dict(report, status=code)), sep='')
            continue
        print(ascii(str(path)), f'status={code}')
        for issue in report['issues']:
            print(' ', issue)
        for error in report['errors']:
            print(' ', ascii(error), file=sys.stderr)
        if 'changes' in report:
            print('  Bytes changed:', report['bytes_changed'])
            for change in report['changes']:
                print('  Block {block}: #{old_number} -> #{new_number}, '
                      'end {old_end_ms} -> {new_end_ms} ms'.format(**change))
        if 'written' in report:
            print('  Wrote', ascii(report['written']))
    if args.json:
        print(']')
    return status


if __name__ == '__main__':
    sys.exit(main())
