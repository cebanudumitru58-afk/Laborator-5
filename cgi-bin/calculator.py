#!python
# -*- coding: utf-8 -*-

import os
import json
import datetime
import sys
import urllib.parse

# Forteaza UTF-8 pe Windows
sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'calcule_salvate.txt')

def salveaza_date(tensiune, rezistenta, curent, putere):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Fara caracterul Omega - evitam probleme de encoding
    linie = "[{}] U={}V | R={}Ohm | I={:.4f}A | P={:.4f}W\n".format(
        timestamp, tensiune, rezistenta, curent, putere)
    with open(DATA_FILE, 'a', encoding='utf-8') as f:
        f.write(linie)

def citeste_calcule(n=5):
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        linii = f.readlines()
    return [l.strip() for l in linii[-n:]]

def raspunde_json(data, status="ok"):
    rezultat = {"status": status}
    rezultat.update(data)
    corp = json.dumps(rezultat, ensure_ascii=True)
    print("Content-Type: application/json")
    print("")
    print(corp)

def get_params():
    method = os.environ.get('REQUEST_METHOD', 'GET').upper()
    if method == 'POST':
        length = int(os.environ.get('CONTENT_LENGTH', 0) or 0)
        body = sys.stdin.read(length) if length > 0 else ''
        return dict(urllib.parse.parse_qsl(body))
    else:
        query = os.environ.get('QUERY_STRING', '')
        return dict(urllib.parse.parse_qsl(query))

try:
    params = get_params()

    if params.get('action') == 'istoric':
        raspunde_json({"istoric": citeste_calcule(10)})
        sys.exit(0)

    tensiune_str = params.get('u', '').strip()
    rezistenta_str = params.get('r', '').strip()

    try:
        tensiune = float(tensiune_str)
    except (ValueError, TypeError):
        raspunde_json({"mesaj": "Tensiunea nu este un numar valid."}, status="eroare")
        sys.exit(0)

    try:
        rezistenta = float(rezistenta_str)
    except (ValueError, TypeError):
        raspunde_json({"mesaj": "Rezistenta nu este un numar valid."}, status="eroare")
        sys.exit(0)

    if rezistenta <= 0:
        raspunde_json({"mesaj": "Rezistenta trebuie sa fie mai mare decat 0."}, status="eroare")
        sys.exit(0)

    if tensiune < 0:
        raspunde_json({"mesaj": "Tensiunea nu poate fi negativa."}, status="eroare")
        sys.exit(0)

    curent = tensiune / rezistenta
    putere = tensiune * curent

    salveaza_date(tensiune, rezistenta, curent, putere)
    istoric = citeste_calcule(5)

    raspunde_json({
        "curent": round(curent, 4),
        "putere": round(putere, 4),
        "tensiune": tensiune,
        "rezistenta": rezistenta,
        "istoric": istoric
    })

except Exception as e:
    raspunde_json({"mesaj": "Eroare interna: " + str(e)}, status="eroare")
