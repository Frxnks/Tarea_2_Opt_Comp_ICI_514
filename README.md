# Tarea 2 - Optimización Computacional ICI 514

## Equipo de Trabajo

- **Franko Moraga** - Universidad de Valparaíso
- **Max Latuz** - Universidad de Valparaíso

## Dependencias
Para ejecutar el código de manera correcta se recomiendan las siguientes herramientas y librerías instaladas:
- Python 3.x
- `networkx` (Para la creación y manejo del grafo del árbol de búsqueda)
- `matplotlib` (Para el dibujado y exportación de la imagen del árbol)

Puedes instalar las dependencias básicas ejecutando el siguiente comando:
```bash
pip install networkx matplotlib
```

## ¿Cómo se utiliza?
El proyecto está dividido en dos etapas: reducción de dominios y búsqueda de la solución óptima.

1. **Paso 1: Preprocesamiento**
   Ejecuta primero el archivo de preprocesamiento. Esto buscará las restricciones iniciales y creará el archivo con los dominios filtrados necesarios para la búsqueda optimizada:
   ```bash
   python preprocesamiento.py
   ```

2. **Paso 2: Búsqueda y Resolución**
   Con los dominios ya preprocesados, ejecuta el árbol de búsqueda para encontrar los valores óptimos y generar el gráfico de cómo funcionó el algoritmo de toma de decisiones:
   ```bash
   python arbol_busqueda.py
   ```

---

## Archivos del Proyecto

### 1. `preprocesamiento.py`
- **Objetivo:** Aplica las técnicas de Nodo Consistencia (NC) y Arco-Consistencia (AC-3) para descartar aquellos valores que nunca serán parte de una solución factible, logrando reducir el tamaño de los dominios de las variables (Canchas y Zonas de Picnic) antes de ejecutar el algoritmo principal.
- **Entrada de datos:** Ninguna externa (los límites teóricos iniciales, por ejemplo de 0 a 40, están codificados internamente).
- **Salida de datos:** Genera un archivo de texto llamado `dominios_preprocesados.txt`, el cual contiene listas de valores válidos tanto para Canchas como para las Zonas de Picnic.

### 2. `arbol_busqueda.py`
- **Objetivo:** Recibe los dominios ya acotados para construir el árbol de decisiones. Utiliza "Backtracking Cronológico" para explorar las opciones y el algoritmo "Branch and Bound (B&B)" para realizar podas por optimalidad y factibilidad, evitando caminos inútiles y encontrando la mejor combinación que maximice la ganancia (Z). Finalmente gráfica todo el recorrido en una imagen.
- **Entrada de datos:** Lee el archivo `dominios_preprocesados.txt` creado en el paso anterior.
- **Salida de datos:** 
  - A través de la **consola**, muestra el mejor resultado encontrado, la máxima utilidad Z, y las métricas de nodos explorados y podados (por incompatibilidad pura o por no ser un óptimo mayor al ya encontrado).
  - En la **carpeta local**, crea una imagen exportada en alta calidad llamada `arbol_busqueda.png`, que ilustra visualmente el procedimiento del Backtracking y sus podas.