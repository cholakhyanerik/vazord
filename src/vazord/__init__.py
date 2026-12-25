"""Vazord — раннер по Еревану."""

import argparse
import socket
from pathlib import Path


def lan_address() -> str | None:
    """Адрес компьютера в домашней сети, чтобы открыть игру с телефона."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))  # пакет не отправляется, только выбирается интерфейс
        except OSError:
            return None
        return probe.getsockname()[0]


def main() -> None:
    parser = argparse.ArgumentParser(prog="vazord", description="Раннер по Еревану в браузере")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="0.0.0.0", help="127.0.0.1 — только этот компьютер")
    parser.add_argument("--debug", action="store_true", help="перезапуск при изменении файлов")
    parser.add_argument("--export", type=Path, metavar="ПАПКА", help="собрать версию без сервера и выйти")
    parser.add_argument("--yandex", action="store_true", help="собрать архив для Яндекс Игр и выйти")
    parser.add_argument("--ads", choices=("demo", "off"), help="demo — заглушка рекламы, off — без рекламных кнопок")
    args = parser.parse_args()

    if args.yandex:
        from .export import export_yandex

        print(f"Готово: {export_yandex(Path('dist/vazord-yandex.zip')).resolve()}")
        return

    if args.export:
        from .export import export

        print(f"Готово: {export(args.export, args.ads).resolve()}")
        return

    from .app import create_app

    app = create_app(ads=args.ads)
    print(f"На этом компьютере: http://localhost:{args.port}")
    if args.host == "0.0.0.0" and (address := lan_address()):
        print(f"С телефона в той же сети Wi-Fi: http://{address}:{args.port}")
    if args.debug:
        app.run(args.host, args.port, debug=True)
    else:
        from waitress import serve

        serve(app, host=args.host, port=args.port, threads=8)
