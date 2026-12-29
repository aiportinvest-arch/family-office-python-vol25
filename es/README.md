# Family Office: ahorre y retire solo lo que respalda la evidencia — código de la edición en Python, tomo 19

Autor: Jason Lee. Los scripts de los experimentos del libro y sus resultados, por capítulo.

| Carpeta | Capítulo | Scripts |
|---|---|---|
| `ch01/` | Capítulo 1  Primeros pasos: orientarse desde la primera pantalla | ch01_engine.py, ch01_tag.py |
| `ch02/` | Capítulo 2  Tres formas de ingresar: con palabras, con documentos y escribiendo | ch02_engine.py, ch02_ledger.py |
| `ch03/` | Capítulo 3  Armar el plan de jubilación familiar: los seis bloques del ingreso de datos | ch03_engine.py, ch03_guard.py |
| `ch04/` | Capítulo 4  Cómo leer el resultado: qué significan las cifras y qué no | ch04_calc.py, ch04_engine.py |
| `ch05/` | Capítulo 5  Cambiar el plan: una cosa a la vez | ch05_engine.py, ch05_grid.py |
| `ch06/` | Capítulo 6  Pantalla sencilla y pantalla experta: las mismas pestañas, otra forma | ch06_engine.py, ch06_replay.py, ch06_screens.py |
| `ch07/` | Capítulo 7  Reglas de impuestos y pensiones y su respaldo: ¿cuánto puede confiar en un número? | ch07_claim.py, ch07_engine.py |
| `ch08/` | Capítulo 8  Guardar y compartir: informes, tablas y lectura junto a un profesional | ch08_engine.py, ch08_export.py |
| `ch09/` | Capítulo 9  Cómo leer las Soluciones de producto: de su plan a los tipos de producto | ch09_engine.py, ch09_map.py, ch09_rules.py |
| `ch10/` | Capítulo 10  Revisar una cotización y el estado de las fuentes: desarmar los números y evitar que envejezcan | ch10_quote.py, ch10_site.py |
| `ch11/` | Capítulo 11  Lo que usted tiene: composición de activos y conexión con el hogar | ch11_assets.py, ch11_engine.py |
| `ch12/` | Capítulo 12  Transmitir los bienes: estructura del impuesto sucesorio y parte de cada heredero | ch12_engine.py, ch12_estate.py |
| `ch13/` | Capítulo 13  Una casa: tenerla, venderla y comprarla | ch13_engine.py, ch13_formula.py |
| `ch14/` | Capítulo 14  Dar en vida: la suma de diez años y las deducciones | ch14_engine.py, ch14_formula.py |
| `ch15/` | Capítulo 15  Calcular y ver las «partidas no incluidas» | ch15_engine.py, ch15_formula.py |
| `ch16/` | Capítulo 16  La base estadounidense: Activos y herencia en las pantallas en inglés y español | ch16_engine.py, ch16_formula.py |
| `ch17/` | Capítulo 17  Qué recibe el sitio y qué no hace: campos del libro de datos y límites | ch17_fields.py, ch17_mask.py, ch17_record.py |
| `ch18/` | Capítulo 18  Las pantallas en inglés y en español | ch18_engine.py, ch18_screen.py, ch18_translate.py |
| `ch19/` | Capítulo 19  Preguntas frecuentes | ch19_check.py, ch19_join.py, ch19_panel.py |

La carpeta `out/` de cada capítulo guarda la salida obtenida al ejecutar los scripts.

## Cómo ejecutar

Python 3.10 o posterior. Algunos scripts también usan Node.js (`node` en el PATH).

```
python -B ch01/ch01_engine.py
```

- Los scripts que usan datos inventados funcionan solos.
- Los scripts que leen el sitio necesitan la variable de entorno `AIPORT_ROOT` con la ubicación del código del sitio. Este repositorio no incluye el código del sitio ni los datos recopilados; lea los archivos de `out/`.
- Los resultados son para investigación y educación. No son asesoría de inversión.

## Licencia

MIT (ver LICENSE)
