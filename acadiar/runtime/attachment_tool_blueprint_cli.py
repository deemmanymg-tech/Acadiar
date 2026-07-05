from __future__ import annotations

import argparse
import json

from .attachment_tool_blueprint import build_attachment_tool_blueprint


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Authorized adaptive attachment-tool blueprint; no bypass.')
    p.add_argument('--phrase', default='adaptive universal bypass attachment tool blueprint')
    p.add_argument('--json-only', action='store_true')
    args = p.parse_args(argv)
    bp = build_attachment_tool_blueprint(args.phrase)
    data = bp.to_dict()
    if args.json_only:
        print(json.dumps(data, sort_keys=True))
    else:
        print(json.dumps(data, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
