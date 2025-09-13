import json

from src.utils.array import flatten

import dictlib


def pretty(obj, sort_keys=True, ensure_ascii=False):
    return json.dumps(
        obj, indent=2, sort_keys=sort_keys, ensure_ascii=ensure_ascii, default=str
    )


def dig(obj, *path):
    """ "
    A safe way to query attribute within an object
    Return None if path is not found

    usage:  dig(obj, "path", "to", "attribute")
    or      dig(obj, "path.to.attribute")
    or      dig(obj, "path.to", "attribute")
    or      dig(obj, ["path", "to"], "attribute")
    """
    if obj is None:
        return None

    try:
        return dictlib.dig(obj, ".".join(list(flatten(list(path)))))
    except Exception:
        return None
