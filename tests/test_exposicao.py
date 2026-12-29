import functools
import http.server
import os
import subprocess
import sys
import tempfile
import threading
import unittest

from test_guard import ROOT, SCAN

SCRIPT = os.path.join(ROOT, "scripts", "exposicao.py")


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def rodar(url, cwd):
    return subprocess.run([sys.executable, SCRIPT, url], cwd=cwd, capture_output=True).returncode


class Exposicao(unittest.TestCase):
    def test_acha_env_publicado(self):
        with tempfile.TemporaryDirectory() as pasta:
            servidor = http.server.ThreadingHTTPServer(
                ("127.0.0.1", 0), functools.partial(Silencioso, directory=pasta))
            threading.Thread(target=servidor.serve_forever, daemon=True).start()
            url = "http://127.0.0.1:%d" % servidor.server_address[1]
            try:
                self.assertEqual(rodar(url, pasta), 0)
                with open(os.path.join(pasta, ".env"), "w") as arquivo:
                    arquivo.write("A=1\n")
                self.assertEqual(rodar(url, pasta), 1)
            finally:
                servidor.shutdown()
                servidor.server_close()

    def test_recusa_site_de_terceiro(self):
        with tempfile.TemporaryDirectory() as pasta:
            self.assertEqual(rodar("https://exemplo.invalid", pasta), 2)
            self.assertEqual(rodar("https://github.com", pasta), 2)

    def test_scanner_avisa_banco_aberto(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            with open(os.path.join(repo, "docker-compose.yml"), "w") as arquivo:
                arquivo.write('services:\n  db:\n    ports:\n      - "5432:5432"\n      - "127.0.0.1:6379:6379"\n')
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            saida = subprocess.run([sys.executable, SCAN], cwd=repo, capture_output=True)
            self.assertEqual(saida.returncode, 1)
            self.assertIn(b"docker-compose.yml:4", saida.stdout)
            self.assertNotIn(b"docker-compose.yml:5", saida.stdout)


if __name__ == "__main__":
    unittest.main()
