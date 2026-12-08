import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler

MESSAGE = os.environ.get('MESSAGE', 'Bienvenue sur Vercel')
REDIS_URL = os.environ.get('KV_REST_API_URL') or os.environ.get('UPSTASH_REDIS_REST_URL')
REDIS_TOKEN = os.environ.get('KV_REST_API_TOKEN') or os.environ.get('UPSTASH_REDIS_REST_TOKEN')


def incrementer():
    requete = urllib.request.Request(
        REDIS_URL,
        data=json.dumps(['INCR', 'visites']).encode(),
        headers={'Authorization': 'Bearer ' + REDIS_TOKEN},
        method='POST',
    )
    with urllib.request.urlopen(requete, timeout=5) as reponse:
        return json.loads(reponse.read())['result']


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if not REDIS_URL or not REDIS_TOKEN:
            self.repondre(500, {'erreur': 'base Redis non configuree'})
            return
        try:
            self.repondre(200, {'message': MESSAGE, 'visites': incrementer()})
        except Exception as e:
            self.repondre(502, {'erreur': str(e)})

    def repondre(self, code, donnees):
        corps = json.dumps(donnees).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)
