def guardar_dominios(D_C, D_P):
    with open("dominios_preprocesados.txt", "w") as f:
        f.write(",".join(map(str, D_C)) + "\n")
        f.write(",".join(map(str, D_P)) + "\n")

print("--- INICIANDO PREPROCESAMIENTO ---")

# Total instalaciones <= 40
# Por lo tanto, el dominio maximo teorico inicial para ambas variables es 0 a 40.
D_C = list(range(41)) # Canchas
D_P = list(range(41)) # Picnic

# 1. NODO CONSISTENCIA (NC)
# Al menos 8 canchas (C >= 8)
print(f"Dominio inicial Canchas: {D_C[0]} a {D_C[-1]}")
D_C = [c for c in D_C if c >= 8]
print(f"Tras Nodo Consistencia (C>=8), Canchas: {D_C[0]} a {D_C[-1]}")

def cumple_restricciones_binarias(c, p):
    if c + p > 40: return False
    if 3 * p < 2 * c: return False
    if p < c: return False
    return True

modificado  = True
iteracion   = 1
while modificado:
    modificado = False
    
    # Revisar dominio de Canchas
    nuevo_D_C = []
    for c in D_C:
        # ¿Existe al menos un P que cumpla todo junto a esta C?
        if any(cumple_restricciones_binarias(c, p) for p in D_P):
            nuevo_D_C.append(c)

    if len(nuevo_D_C) != len(D_C):
        D_C         = nuevo_D_C
        modificado  = True

    # Revisar dominio de Picnics
    nuevo_D_P = []
    for p in D_P:
        # ¿Existe al menos un C que cumpla todo junto a esta P?
        if any(cumple_restricciones_binarias(c, p) for c in D_C):
            nuevo_D_P.append(p)

    if len(nuevo_D_P) != len(D_P):
        D_P         = nuevo_D_P
        modificado  = True
        
    print(f"AC-3 Iteración {iteracion} - Dominios: Canchas[{min(D_C)}-{max(D_C)}], Picnic[{min(D_P)}-{max(D_P)}]")
    iteracion += 1

guardar_dominios(D_C, D_P)
print("\nPreprocesamiento finalizado. Dominios guardados en 'dominios_preprocesados.txt'")