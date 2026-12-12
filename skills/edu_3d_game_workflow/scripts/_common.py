"""共用：本機靜態伺服器與 Playwright 啟動（供 *_check.py 使用）。"""
import contextlib, http.server, socketserver, sys, threading
from pathlib import Path

LAUNCH_ARGS = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required"]


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


@contextlib.contextmanager
def serve(root, port):
    root = str(Path(root).resolve())

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=root, **k)

        def log_message(self, *a, **k):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", port), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        srv.shutdown()


def wait_ready(page, timeout=90000):
    page.wait_for_function(
        "document.querySelector('#loading')?.classList.contains('done') && window.__bird", timeout=timeout)


class Report:
    def __init__(self):
        self.fails, self.warns, self.notes = [], [], []

    def ok(self, cond, msg):
        if not cond:
            self.fails.append(msg)
        return cond

    def finish(self):
        for n in self.notes:
            print("資訊：", n)
        for w in self.warns:
            print("警告：", w)
        for f in self.fails:
            print("失敗：", f)
        print("結果：", "通過" if not self.fails else f"{len(self.fails)} 項失敗")
        return 1 if self.fails else 0
