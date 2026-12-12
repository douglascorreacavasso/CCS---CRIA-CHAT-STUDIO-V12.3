"""Native frozen backend: bounded startup, authenticated HTTP, and restart persistence."""
import json
import os
import queue
import re
import subprocess
import tempfile
import threading
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / 'build/backend' / ('backend.exe' if os.name == 'nt' else 'backend')
NODE = ROOT / 'build/runtime' / ('node.exe' if os.name == 'nt' else 'node')


@contextmanager
def start(data, work):
    """Launch only the packaged executable, from an unrelated working directory."""
    with tempfile.TemporaryFile(mode='w+b') as errors:
        p = subprocess.Popen(
            [str(EXE), '--port', '0'], cwd=work,
            stdout=subprocess.PIPE, stderr=errors, text=True, encoding='utf-8',
            env={**os.environ, 'CRIA_CHAT_DATA': str(data), 'CRIA_CHAT_NODE': str(NODE),
                 'PYTHONUTF8': '1'},
        )
        lines = queue.Queue()
        def read():
            for line in p.stdout:
                lines.put(line)
            lines.put(None)
        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        try:
            try:
                line = lines.get(timeout=60)
            except queue.Empty as exc:
                raise AssertionError('Backend não respondeu em 60 segundos') from exc
            match = re.fullmatch(r'READY (\d+)\s*', line or '')
            assert match, 'Sinal de inicialização inválido: ' + repr(line)
            port = int(match.group(1))
            assert 1 <= port <= 65535
            url = f'http://127.0.0.1:{port}'
            html = urllib.request.urlopen(url, timeout=10).read().decode('utf-8')
            token = re.search('name="studio-token" content="([^"]+)"', html).group(1)
            def call(action, body, status=200, headers=None):
                hdr = {'Content-Type': 'application/json', 'X-Studio-Token': token}
                if headers:
                    hdr.update(headers)
                req = urllib.request.Request(url + '/api/' + action,
                    data=json.dumps(body, ensure_ascii=False).encode('utf-8'), headers=hdr)
                try:
                    response = urllib.request.urlopen(req, timeout=15)
                except urllib.error.HTTPError as exc:
                    response = exc
                with response:
                    assert response.status == status, (action, response.status, status)
                    return json.load(response)
            yield call, url, token
        except BaseException:
            errors.seek(0)
            print(errors.read()[-12000:].decode('utf-8', errors='replace'))
            raise
        finally:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=10)
            reader.join(timeout=3)
            p.stdout.close()


def main():
    fixture = (ROOT / 'PROGRAMA_V1/testes/bella_massa.txt').read_text(encoding='utf-8')
    assert subprocess.run([str(NODE), '--version'], capture_output=True, timeout=15).returncode == 0
    with tempfile.TemporaryDirectory(prefix='Cria Chat ç ') as temp:
        work = Path(temp) / 'pasta de execução'
        data = Path(temp) / 'dados preservados'
        work.mkdir()
        with start(data, work) as (call, url, first_token):
            assert call('meta', {})['clientes'] == []
            assert call('v12_exercise', {'lesson': 3, 'answer': 'horario'})['ok']
            assert json.loads(call('v25_parse_dify', {'source': 'kind: app\napp:\n  name: Teste\n'})['json'])['app']['name'] == 'Teste'
            assert urllib.request.urlopen(url + '/motor.js', timeout=10).status == 200
            assert call('aula_ler', {}) == {}
            progress = call('aula_salvar', {'index': 43, 'completed': [0, 43, 43],
                'course': {'index': 35, 'completed': [0, 35]},
                'guide': {'index': 20, 'completed': [0, 20]}})
            assert progress['completed'] == [0, 43]
            client = call('criar', {'id': 'bella', 'tipo': 'atendimento',
                'dados': call('analisar', {'texto': fixture})})
            assert client['chat']['id'] == 'bella'
            assert call('v12_full_backup', {})['arquivos'] > 0
            call('aula_salvar', {'index': 0}, status=403, headers={'X-Studio-Token': 'invalid'})
            call('aula_salvar', {'index': 0}, status=403, headers={'Origin': 'https://invalid.example'})
            call('aula_salvar', {'index': 44}, status=400)
            assert call('aula_ler', {}) == progress
        with start(data, work) as (call, url, second_token):
            assert first_token != second_token
            assert call('aula_ler', {}) == progress
            assert call('abrir', {'id': 'bella'})['chat'] == client['chat']
            assert any(x['id'] == 'bella' for x in call('meta', {})['clientes'])
            call('criar', {'id': 'bella', 'tipo': 'atendimento', 'dados': client['chat']['dados']}, status=400)
            call('aula_salvar', {'index': 0}, status=403, headers={'X-Studio-Token': first_token})
            assert call('aula_ler', {}) == progress
        assert (data / 'bella.json').is_file()
        assert (data / 'aula/progresso.json').is_file()
        assert not list(work.iterdir()), 'O motor gravou fora da pasta de dados configurada'
    print('APROVADO: motor compilado nativo, Node, Dify YAML, backup, proteção HTTP e persistência após reinício (dados fictícios).')


if __name__ == '__main__':
    main()
