import sys, os, argparse
from pathlib import Path
from http.server import ThreadingHTTPServer
import studio_server
import manual_pdf  # ensures frozen PDF dependencies
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, required=True)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), studio_server.Handler)
    print('READY '+str(server.server_port), flush=True)
    server.serve_forever()
