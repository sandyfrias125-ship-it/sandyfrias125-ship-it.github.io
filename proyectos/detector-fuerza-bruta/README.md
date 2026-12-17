# Detector de intentos de fuerza bruta en registros de autenticación

Script en Python (solo librería estándar) que analiza registros tipo SSH y detecta:
1. IP con muchos fallos de inicio de sesión dentro de una ventana de tiempo (ventana deslizante).
2. Si esa IP logró entrar después de la ráfaga: **posible compromiso**.

```bash
python src/detector.py datos/auth_ejemplo.log
python -m pytest -q        # 8 pruebas automáticas (pip install pytest)
```

Resultado con el registro de ejemplo (sintético: tráfico normal + 2 ataques simulados):
```
203.0.113.50     20 fallos desde 09:15:00  [POSIBLE COMPROMISO]
198.51.100.23    10 fallos desde 10:40:00  [sospechosa]
```

**Limitaciones:** formato de registro fijo, sin geolocalización ni listas de reputación, y no detecta ataques distribuidos
(muchas IP con pocos intentos cada una). Es un proyecto de aprendizaje, no una herramienta de producción.
