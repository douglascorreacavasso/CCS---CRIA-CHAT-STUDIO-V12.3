"""Backend for the Windows self-installing source distribution."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'PROGRAMA_V1'))
from studio_server import Handler
from http.server import ThreadingHTTPServer
if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    print('READY ' + str(server.server_port), flush=True)
    server.serve_forever()
