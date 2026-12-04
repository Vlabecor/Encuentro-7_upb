# Taller · Contrato HTTP y reservas

Usa datos ficticios. Abre `http://127.0.0.1:8000/docs` después de iniciar el proyecto según README.md. En cada operación selecciona **Try it out**, completa los campos y pulsa **Execute**. Observa el **Server response** real, no solo la lista de respuestas documentadas.

Trabajen en equipos: una persona ejecuta, otra predice, otra registra y otra explica. Roten entre retos. Cada estudiante conserva su proyecto personal.

## Antes de comenzar

Elijan una fecha libre y úsela el equipo en TODOS los cuerpos JSON. Si comparten base, cada equipo elige una fecha diferente. `2026-12-10` es solo un dato de ejemplo. Anoten fecha e ids en ACTIVIDAD.md. No borren reservas de otros equipos.

El ejemplo ya contiene la implementación; los retos 1–5 piden ejecutar, comprobar y explicar. En el reto 6 trabajan sobre una ruta de su proyecto propio.

## Reto 1 · Reconocer el contrato — 8 minutos

1. Ejecuten `GET /espacios`: 200 y dos salas.
2. Abran `ejemplos/01-valida.json`, ajusten la fecha acordada y copien el JSON en `POST /reservas`.
3. Esperado: **201** y un `id` nuevo. Copien ese id como **reserva base**.
4. En `GET /reservas/{reservation_id}`, peguen el id: **200** y la misma reserva.
5. Comparen `10:00:00-05:00` enviado con `15:00:00Z` recibido. Es el mismo instante.

```json
{
  "space_id": "sala-a",
  "requester": "Equipo 1",
  "start_at": "2026-12-10T10:00:00-05:00",
  "end_at": "2026-12-10T11:00:00-05:00",
  "purpose": "Revisión del proyecto"
}
```

Conserven esta reserva: **no la creen de nuevo en el reto 3**. Si repetir POST produce 409, revisen si ya existe; no significa que el servidor haya dejado de funcionar.

## Reto 2 · Fechas y orden — 8 minutos

Sobre el JSON válido de POST, cambien UN dato por intento y restáurenlo antes del siguiente:

| Cambio | Esperado | Explicación |
| --- | --- | --- |
| start_at = 2026-02-30T10:00:00-05:00 | 422 | Fecha inexistente |
| Quitar el offset -05:00 de start_at | 422 | No identifica la zona del instante |
| end_at igual a start_at | 422 | El intervalo no tiene duración positiva |
| end_at anterior a start_at | 422 | El orden es incorrecto |

Consulten `GET /reservas` antes y después: los rechazos no agregan documentos. Localicen las validaciones en `app/schemas.py`. Anoten qué error corresponde a un campo y cuál compara el modelo completo.

## Reto 3 · Detectar un cruce — 8 minutos

Reutilicen la **reserva base del reto 1** en la fecha acordada, sala-a, 10:00–11:00.

| Cuerpo de ejemplo | Petición | Esperado |
| --- | --- | --- |
| ejemplos/02-cruce.json | Misma fecha, sala-a, 10:30–11:30 | 409; no se guarda |
| ejemplos/03-contigua.json | Misma fecha, sala-a, 11:00–12:00 | 201; copien su id |
| ejemplos/04-otro-espacio.json | Misma fecha, sala-b, 10:30–11:30 | 201; copien su id |

Expliquen: ¿por qué el primer intento se rechaza y los otros dos se aceptan? En `app/repository.py`, `has_overlap` combina el espacio y DOS desigualdades estrictas.

## Reto 4 · CRUD por HTTP — 10 minutos

1. Ejecuten `GET /reservas` y localicen sus tres registros aceptados.
2. Usen el id de la reserva base en `PUT /reservas/{reservation_id}`.
3. Envíen TODOS sus campos editables; cambien solo `purpose` por `Revisión terminada`. Conserven su fecha y horario originales.
4. Esperado: **200**, mismo id y motivo nuevo. Comprueben con otra petición GET por id.
5. Eliminen la reserva base: `DELETE /reservas/{reservation_id}` → **204**, sin cuerpo.
6. Consulten ese id → **404**. Repitan DELETE → **404**.
7. Después de registrar la evidencia, eliminen únicamente los otros dos ids creados por el equipo.

Pregunta: ¿por qué actualizar el motivo no genera conflicto consigo misma? Busquen `exclude_id` en el servicio y `$ne` en el repositorio.

## Reto 5 · Sigue la solicitud — 8 minutos

Recorran los archivos y expliquen una responsabilidad por persona:

1. `app/main.py` → `create_reservation`: recibe el modelo validado.
2. `app/schemas.py` → `ReservationCreate`: define la entrada.
3. `app/service.py` → `_require_available`: aplica la regla.
4. `app/repository.py` → `has_overlap`, `insert`: consulta y guarda.
5. `app/main.py` → `raise_http_error`: transforma el conflicto en 409.

Conclusión: una fecha válida no garantiza disponibilidad. ¿Qué capa debe consultar el estado guardado? ¿Cuál responde al cliente?

## Reto 6 · Una ruta para tu proyecto — 8 minutos + 10 de comprobación

Completa **ACTIVIDAD.md, Parte B** en tu proyecto. Elige una sola operación y un caso válido/uno inválido. Si tu dominio no usa fechas, trabaja una regla pertinente como cantidad positiva o estado permitido.

Implementa o bosqueja un modelo de entrada y una ruta pequeña. Luego comprueba lo que lograste ejecutar y registra lo pendiente. No se requiere convertir toda la aplicación hoy ni unir los proyectos del equipo.

## Revisión y ajuste — 10 minutos

Intercambia el contrato con un compañero. Comprueben un caso válido y un rechazo. Aplica una mejora pequeña, repite la comprobación y explica una decisión individual. Conserva tu ficha y código para el encuentro 8.
