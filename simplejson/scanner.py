"""JSON token scanner
"""
import re
from .errors import JSONDecodeError
from .compat import is_gil_enabled

def _import_c_make_scanner():
    if not is_gil_enabled():
        return None
    try:
        from ._speedups import make_scanner
        return make_scanner
    except ImportError:
        return None
c_make_scanner = _import_c_make_scanner()

__all__ = ['make_scanner', 'JSONDecodeError']

NUMBER_RE = re.compile(
    r'(-?(?:0|[1-9]\d*))(\.\d+)?([eE][-+]?\d+)?',
    (re.VERBOSE | re.MULTILINE | re.DOTALL))


def py_make_scanner(context):
    parse_object = context.parse_object
    parse_array = context.parse_array
    parse_string = context.parse_string
    match_number = NUMBER_RE.match
    encoding = context.encoding
    strict = context.strict
    parse_float = context.parse_float
    parse_int = context.parse_int
    parse_constant = context.parse_constant
    object_hook = context.object_hook
    object_pairs_hook = context.object_pairs_hook
    memo = context.memo
    allow_duplicate_keys = getattr(context, 'allow_duplicate_keys', True)
    max_nesting_depth = getattr(context, 'max_nesting_depth', None)
    key_filter = getattr(context, 'key_filter', None)

    def _scan_once(string, idx, _current_depth=0):
        errmsg = 'Expecting value'
        try:
            nextchar = string[idx]
        except IndexError:
            raise JSONDecodeError(errmsg, string, idx)

        if nextchar == '"':
            return parse_string(string, idx + 1, encoding, strict)
        elif nextchar == '{':
            _next_depth = _current_depth + 1
            if max_nesting_depth is not None and _next_depth > max_nesting_depth:
                raise JSONDecodeError(
                    "Maximum nesting depth exceeded (limit: %d)" % max_nesting_depth,
                    string, idx)
            return parse_object(
                (string, idx + 1), encoding, strict,
                lambda s, i: _scan_once(s, i, _next_depth),
                object_hook, object_pairs_hook, memo,
                allow_duplicate_keys, key_filter)
        elif nextchar == '[':
            _next_depth = _current_depth + 1
            if max_nesting_depth is not None and _next_depth > max_nesting_depth:
                raise JSONDecodeError(
                    "Maximum nesting depth exceeded (limit: %d)" % max_nesting_depth,
                    string, idx)
            return parse_array(
                (string, idx + 1),
                lambda s, i: _scan_once(s, i, _next_depth),
                max_nesting_depth, _next_depth)
        elif nextchar == 'n' and string[idx:idx + 4] == 'null':
            return None, idx + 4
        elif nextchar == 't' and string[idx:idx + 4] == 'true':
            return True, idx + 4
        elif nextchar == 'f' and string[idx:idx + 5] == 'false':
            return False, idx + 5

        m = match_number(string, idx)
        if m is not None:
            integer, frac, exp = m.groups()
            if frac or exp:
                res = parse_float(integer + (frac or '') + (exp or ''))
            else:
                res = parse_int(integer)
            return res, m.end()
        elif parse_constant and nextchar == 'N' and string[idx:idx + 3] == 'NaN':
            return parse_constant('NaN'), idx + 3
        elif parse_constant and nextchar == 'I' and string[idx:idx + 8] == 'Infinity':
            return parse_constant('Infinity'), idx + 8
        elif parse_constant and nextchar == '-' and string[idx:idx + 9] == '-Infinity':
            return parse_constant('-Infinity'), idx + 9
        else:
            raise JSONDecodeError(errmsg, string, idx)

    def scan_once(string, idx):
        if idx < 0:
            # Ensure the same behavior as the C speedup, otherwise
            # this would work for *some* negative string indices due
            # to the behavior of __getitem__ for strings. #98
            raise JSONDecodeError('Expecting value', string, idx)
        try:
            return _scan_once(string, idx)
        finally:
            memo.clear()

    return scan_once

make_scanner = c_make_scanner or py_make_scanner
