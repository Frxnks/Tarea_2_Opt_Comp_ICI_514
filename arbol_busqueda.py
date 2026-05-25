import networkx as nx           # type: ignore
import matplotlib.pyplot as plt # type: ignore
import sys

# 1 Cargar y Ordenar Dominios (Heurística: Largest Value First)
try:
    with open("dominios_preprocesados.txt", "r") as f:
        lineas = f.readlines()
        D_C = [int(x) for x in lineas[0].strip().split(",")]
        D_P = [int(x) for x in lineas[1].strip().split(",")]

except FileNotFoundError:
    print("Error: No se encontró 'dominios_preprocesados.txt'.")
    sys.exit()

# Ordenar de mayor a menor para potenciar la poda B&B
D_C.sort(reverse=True)
D_P.sort(reverse=True)

# 2. Variables Globales y Métricas
G               = nx.DiGraph()
id_nodo         = 0
mejor_Z         = -1
mejor_solucion  = (0, 0)

# Diccionario de métricas solicitadas
metricas = {
    "nodos_visitados"       : 0,
    "poda_inconsistencia"   : 0,    # Rojo (Hard Constraints)
    "poda_optimalidad"      : 0     # Naranja (Branch and Bound)
}

# 3. Funciones de Logica del Problema
def cumple_restricciones(c, p):
    # Evalúa las restricciones duras (Hard Constraints).
    r1 = (c + p <= 40)
    r2 = (p >= 0.4 * (c + p))
    r3 = (c >= 8)
    r4 = (15 * p >= 15 * c)
    return r1 and r2 and r3 and r4

def calcular_cota_superior(c, p=None, max_p_dominio=0):
    """
    Calcula el Z maximo teorico de una rama.
    Si P no esta definido, asume el mejor P posible (el valor mas alto del dominio).
    """
    if p is not None:
        return (30 * c) + (15 * p)
    return (30 * c) + (15 * max_p_dominio)

# 4. Algoritmo de Busqueda (Backtracking Cronologico + B&B)
def resolver(nivel, c_actual, p_actual, nodo_padre):
    global id_nodo, mejor_Z, mejor_solucion

    # Nivel 2: Solucion completa valida
    if nivel == 2:
        z = calcular_cota_superior(c_actual, p_actual)
        if z > mejor_Z:
            mejor_Z = z
            mejor_solucion = (c_actual, p_actual)
        return

    # Nivel 0: Eleccion de Canchas (C)
    if nivel == 0:
        for c in D_C:
            # 1. Calcular Cota Superior antes de profundizar
            cota_superior = calcular_cota_superior(c, p=None, max_p_dominio=D_P[0])
            
            # 2. Poda por Optimalidad (Branch and Bound)
            if mejor_Z != -1 and cota_superior <= mejor_Z:
                id_nodo += 1
                G.add_node(id_nodo, label=f"Poda B&B C\nZ max={cota_superior}", color='orange')
                G.add_edge(nodo_padre, id_nodo)
                metricas["poda_optimalidad"] += 1
                # Al estar ordenado descendente, si este 'C' no supera mejor_Z, los menores tampoco.
                break 

            # Nodo de Decision Azul
            id_nodo += 1
            G.add_node(id_nodo, label=f"C={c}", color='skyblue')
            G.add_edge(nodo_padre, id_nodo)
            metricas["nodos_visitados"] += 1
            resolver(1, c, None, id_nodo)

    # Nivel 1: Eleccion de Zonas de Picnic (P)
    elif nivel == 1:
        for p in D_P:
            # 1 Calcular Cota Superior
            cota_superior = calcular_cota_superior(c_actual, p=p)
            
            # 2 Poda por Optimalidad (Branch and Bound)
            if mejor_Z != -1 and cota_superior <= mejor_Z:
                id_nodo += 1
                G.add_node(id_nodo, label=f"Poda B&B P\nZ max={cota_superior}", color='orange')
                G.add_edge(nodo_padre, id_nodo)
                metricas["poda_optimalidad"] += 1
                break # Rompe ciclo P

            # 3. Verificacion de Factibilidad (Hard Constraints)
            if cumple_restricciones(c_actual, p):
                id_nodo += 1
                G.add_node(id_nodo, label=f"P={p}\nZ={cota_superior}", color='lightgreen')
                G.add_edge(nodo_padre, id_nodo)
                metricas["nodos_visitados"] += 1
                resolver(2, c_actual, p, id_nodo)
            else:
                id_nodo += 1
                G.add_node(id_nodo, label=f"P={p}\n(Invalido)", color='salmon')
                G.add_edge(nodo_padre, id_nodo)
                metricas["poda_inconsistencia"] += 1

# Ejecucion
G.add_node(0, label="Raíz", color='lightgrey')
resolver(0, None, None, 0)

# 5. Algoritmo de Visualizacion (Layout de Arbol Jerárquico Seguro)
def calcular_posiciones_arbol(G, raiz=0, ancho=2.0, gap_y=0.15, x_centro=0.5, y_actual=0):
    hojas = {}
    def contar_hojas(n):
        hijos = list(G.neighbors(n))
        if not hijos:
            hojas[n] = 1
            return 1
        hojas[n] = sum(contar_hojas(h) for h in hijos)
        return hojas[n]
    contar_hojas(raiz)
    def asignar_coords(n, x_centro, y_actual, ancho_disp, pos_dict):
        pos_dict[n] = (x_centro, y_actual)
        hijos = list(G.neighbors(n))
        if hijos:
            x_inicio = x_centro - (ancho_disp / 2)
            total_hijos = hojas[n]
            for h in hijos:
                ancho_h = ancho_disp * (hojas[h] / total_hijos)
                x_h = x_inicio + (ancho_h / 2)
                asignar_coords(h, x_h, y_actual - gap_y, ancho_h, pos_dict)
                x_inicio += ancho_h
        return pos_dict
    return asignar_coords(raiz, x_centro, y_actual, ancho, {})

# Configuración de Dibujo
# Aumentamos masivamente el ancho de la figura
plt.figure(figsize=(45, 14))

try:
    pos = nx.nx_agraph.graphviz_layout(G, prog='dot', args='-Grankdir=TB -Gnodesep=1.2 -Granksep=1.5')
except:
    pos = calcular_posiciones_arbol(G, raiz=0, ancho=6.0, gap_y=0.15)

etiquetas   = nx.get_node_attributes(G, 'label')
colores     = [G.nodes[n]['color'] for n in G.nodes]

aristas_validas         = [(u, v) for u, v in G.edges() if G.nodes[v]['color'] in ['skyblue', 'lightgreen']]
aristas_inconsistencia  = [(u, v) for u, v in G.edges() if G.nodes[v]['color'] == 'salmon']
aristas_optimalidad     = [(u, v) for u, v in G.edges() if G.nodes[v]['color'] == 'orange']

# 4 Reducimos el diametro del nodo y la fuente
TAMANO_NODO = 1600
nx.draw_networkx_nodes(G, pos, node_size=TAMANO_NODO, node_color=colores, edgecolors='black', linewidths=1.2)
nx.draw_networkx_labels(G, pos, labels=etiquetas, font_size=7, font_weight="bold")

# Dibujar Aristas ajustando la colision con el nuevo tamaño de nodo
nx.draw_networkx_edges(G, pos, edgelist=aristas_validas, edge_color="gray", arrows=True, width=1.5, node_size=TAMANO_NODO)
nx.draw_networkx_edges(G, pos, edgelist=aristas_inconsistencia, edge_color="red", style="dashed", arrows=True, width=1.2, node_size=TAMANO_NODO)
nx.draw_networkx_edges(G, pos, edgelist=aristas_optimalidad, edge_color="darkorange", style="dotted", arrows=True, width=2.5, node_size=TAMANO_NODO)

plt.title(f"Árbol de Búsqueda Cronológico con Branch & Bound\nMejor Z: {mejor_Z} (C={mejor_solucion[0]}, P={mejor_solucion[1]})", fontsize=24, fontweight='bold', pad=30)

# Eliminar margenes en blanco innecesarios
plt.axis('off')
plt.margins(x=0.05, y=0.05) 
plt.tight_layout()

nombre_imagen = "arbol_busqueda.png"
plt.savefig(nombre_imagen, dpi=300, bbox_inches="tight")

# 6 Salida de Metricas por consola
print("\n" + "="*40)
print(" RESULTADOS DE LA BÚSQUEDA Y PODA")
print("="*40)
print(f"Mejor Z encontrado                              : {mejor_Z} (C: {mejor_solucion[0]}, P: {mejor_solucion[1]})")
print(f"Cantidad de nodos visitados                     : {metricas['nodos_visitados']}")
print(f"Nodos podados por inconsistencia (Rojos)        : {metricas['poda_inconsistencia']}")
print(f"Nodos podados por Branch and Bound (Naranjas)   : {metricas['poda_optimalidad']}")

print(f"\nGráfico exportado como: '{nombre_imagen}'\n")
