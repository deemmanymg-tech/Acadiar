from __future__ import annotations

import argparse
import json

from .chat import AcadiarChat


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Talk to ACADIAR.')
    parser.add_argument('message', nargs='*')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    chat = AcadiarChat()
    if args.message:
        response = chat.ask(' '.join(args.message))
        print(json.dumps(response.to_dict(), indent=2, sort_keys=True) if args.json else response.text)
        return 0
    print('ACADIAR chat ready. Type help, status, voice, lanes, audit release, route: <task>, or quit.')
    while True:
        try:
            message = input('you> ').strip()
        except (EOFError, KeyboardInterrupt):
            print('\nACADIAR> session closed')
            return 0
        if message.lower() in {'quit', 'exit', ':q'}:
            print('ACADIAR> session closed')
            return 0
        print('ACADIAR> ' + chat.ask(message).text)


if __name__ == '__main__':
    raise SystemExit(main())
