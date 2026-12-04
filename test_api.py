"""Pruebas HTTP locales: MongoDB se simula en memoria, no se usa Atlas."""
from copy import deepcopy
import mongomock
import pytest
from fastapi.testclient import TestClient
from app import main
from app.repository import ReservationRepository

@pytest.fixture
def client(monkeypatch):
    # Cada prueba recibe una colección vacía e independiente.
    repo = ReservationRepository(mongomock.MongoClient(tz_aware=True), 'prueba', 'reservas')
    monkeypatch.setattr(main, 'make_repository', lambda: repo)
    with TestClient(main.app) as client:
        yield client

@pytest.fixture
def body():
    return {'space_id':'sala-a','requester':'Equipo 1',
            'start_at':'2026-12-10T10:00:00-05:00',
            'end_at':'2026-12-10T11:00:00-05:00','purpose':'Ensayo HTTP'}

def test_crud_y_utc(client, body):
    assert client.get('/espacios').status_code == 200
    created = client.post('/reservas', json=body)
    assert created.status_code == 201
    saved = created.json(); path = '/reservas/' + saved['id']
    assert saved['start_at'] == '2026-12-10T15:00:00Z'
    assert client.get(path).json() == saved
    body['purpose'] = 'Motivo actualizado'
    changed = client.put(path, json=body)
    assert changed.status_code == 200  # No choca consigo misma.
    assert client.get(path).json()['purpose'] == body['purpose']
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404
    assert client.delete(path).status_code == 404
    assert client.get('/reservas').json() == []

@pytest.mark.parametrize('start,end,expected', [
    ('10:30','11:30',409),('09:30','10:30',409),('09:00','12:00',409),
    ('10:15','10:45',409),('10:00','11:00',409),('11:00','12:00',201),
    ('09:00','10:00',201),('12:00','13:00',201)])
def test_limites_cruce(client,body,start,end,expected):
    assert client.post('/reservas',json=body).status_code == 201
    body['start_at']=f'2026-12-10T{start}:00-05:00'
    body['end_at']=f'2026-12-10T{end}:00-05:00'
    assert client.post('/reservas',json=body).status_code == expected
    assert len(client.get('/reservas').json()) == (1 if expected == 409 else 2)

@pytest.mark.parametrize('changes', [
    {'start_at':'2026-02-30T10:00:00-05:00'},
    {'start_at':'2026-12-10T10:00:00'},
    {'end_at':'2026-12-10T11:00:00'},
    {'end_at':'2026-12-10T10:00:00-05:00'},
    {'end_at':'2026-12-10T09:00:00-05:00'},
    {'space_id':'sala-inexistente'}, {'requester':' '}, {'purpose':'x'}])
def test_rechazo_no_guarda(client,body,changes):
    body.update(changes)
    assert client.post('/reservas',json=body).status_code == 422
    assert client.get('/reservas').json() == []

def test_otro_espacio_y_actualizacion_conflictiva(client,body):
    first=client.post('/reservas',json=body).json()
    other=deepcopy(body);other['space_id']='sala-b'
    second=client.post('/reservas',json=other)
    assert second.status_code == 201
    path='/reservas/'+second.json()['id']
    assert client.put(path,json=body).status_code == 409
    assert client.get(path).json()['space_id'] == 'sala-b'
    assert client.put('/reservas/ausente',json=body).status_code == 404

def test_openapi(client):
    spec=client.get('/openapi.json').json()
    assert '/reservas' in spec['paths']
    assert '201' in spec['paths']['/reservas']['post']['responses']
    assert client.get('/docs').status_code == 200
