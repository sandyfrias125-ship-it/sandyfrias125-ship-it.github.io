# Asistente de preguntas frecuentes (Diplomado de Desarrollo Web e IA)
Buscador de FAQ de un banco **ficticio** con **TF-IDF y similitud coseno** hecho a mano. La misma lógica corre en Python (índice y pruebas) y en JavaScript (la demo web, sin servidor).
- **No es un modelo de lenguaje**: solo recupera la respuesta más parecida entre 10 preguntas y dice «no sé» si nada se parece.
- 8 pruebas automáticas (acentos, frases informales, preguntas fuera de tema).
- Límites: sin sinónimos ni comprensión semántica; solo 10 preguntas de ejemplo.
```
python src/buscador.py && pytest -q tests
```
