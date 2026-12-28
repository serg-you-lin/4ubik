import numpy as np

# Crea ogni faccia come array 3x3 con nome faccia e posizione
faces = ['U', 'D', 'F', 'B', 'L', 'R']
cube = {}
for face in faces:
    cube[face] = np.array([[f"{face}{i}{j}" for j in range(3)] for i in range(3)])

# Funzione per stampare la netta (unwrap semplificato)
def print_net(cube, center_face='F'):
    """
    Stampa la rappresentazione netta del cubo con la faccia specificata al centro.
    
    Args:
        cube: Il dizionario del cubo
        center_face: La faccia da mostrare al centro ('F', 'B', 'U', 'D', 'L', 'R')
    """
    def row(f): return [" ".join(cube[f][i]) for i in range(3)]
    
    # Configurazioni per ogni possibile faccia centrale
    if center_face == 'F':
        top, bottom = 'U', 'D'
        left, right, opposite = 'L', 'R', 'B'
        top_idx, bottom_idx = 2, 0
        left_idx, right_idx = 2, 0
        
    elif center_face == 'B':
        top, bottom = 'U', 'D'
        left, right, opposite = 'R', 'L', 'F'
        top_idx, bottom_idx = 0, 2
        left_idx, right_idx = 2, 0
        
    elif center_face == 'U':
        top, bottom = 'B', 'F'
        left, right, opposite = 'L', 'R', 'D'
        top_idx, bottom_idx = 0, 0
        left_idx, right_idx = 0, 0
        
    elif center_face == 'D':
        top, bottom = 'F', 'B'
        left, right, opposite = 'L', 'R', 'U'
        top_idx, bottom_idx = 2, 2
        left_idx, right_idx = 2, 2
        
    elif center_face == 'L':
        top, bottom = 'U', 'D'
        left, right, opposite = 'B', 'F', 'R'
        top_idx, bottom_idx = 0, 0
        left_idx, right_idx = 2, 0
        
    elif center_face == 'R':
        top, bottom = 'U', 'D'
        left, right, opposite = 'F', 'B', 'L'
        top_idx, bottom_idx = 2, 2
        left_idx, right_idx = 2, 0
    
    # Stampa la rappresentazione netta
    print(f"Visualizzazione con faccia {center_face} al centro:")
    print("          " + row(top)[top_idx])
    print("          " + row(top)[1])
    print("          " + row(top)[2-top_idx])
    for i in range(3):
        print(row(left)[i] + " " + row(center_face)[i] + " " + row(right)[i] + " " + row(opposite)[i])
    print("          " + row(bottom)[bottom_idx])
    print("          " + row(bottom)[1])
    print("          " + row(bottom)[2-bottom_idx])

# Funzione per ruotare la faccia F (Front) in senso orario
def rotate_front_face_clockwise(cube):
    # 1. Ruota la faccia F
    cube['F'] = np.rot90(cube['F'], k=-1)  # senso orario
    
    # 2. Salva le facce adiacenti
    top = cube['U'][2, :].copy()
    right = cube['R'][:, 0].copy()
    bottom = cube['D'][0, :].copy()
    left = cube['L'][:, 2].copy()
    
    # 3. Riassegna le strisce, facendo attenzione agli ordini
    cube['U'][2, :] = left[::-1]
    cube['R'][:, 0] = top
    cube['D'][0, :] = right[::-1]
    cube['L'][:, 2] = bottom

# Funzione per ruotare la faccia B (Back) in senso orario
def rotate_back_face_clockwise(cube):
    # 1. Ruota la faccia B
    cube['B'] = np.rot90(cube['B'], k=-1)  # senso orario
    
    # 2. Salva le facce adiacenti
    top = cube['U'][0, :].copy()
    right = cube['R'][:, 2].copy()
    bottom = cube['D'][2, :].copy()
    left = cube['L'][:, 0].copy()
    
    # 3. Riassegna le strisce, facendo attenzione agli ordini
    # Nota: per B, le adiacenze sono invertite rispetto a F
    cube['U'][0, :] = right[::-1]
    cube['R'][:, 2] = bottom
    cube['D'][2, :] = left[::-1]
    cube['L'][:, 0] = top

# Funzione per ruotare la faccia U (Up) in senso orario
def rotate_up_face_clockwise(cube):
    # 1. Ruota la faccia U
    cube['U'] = np.rot90(cube['U'], k=-1)  # senso orario
    
    # 2. Salva le facce adiacenti
    back = cube['B'][0, :].copy()
    right = cube['R'][0, :].copy()
    front = cube['F'][0, :].copy()
    left = cube['L'][0, :].copy()
    
    # 3. Riassegna le strisce
    cube['B'][0, :] = left
    cube['R'][0, :] = back
    cube['F'][0, :] = right
    cube['L'][0, :] = front

# Funzione per ruotare la faccia D (Down) in senso orario
def rotate_down_face_clockwise(cube):
    # 1. Ruota la faccia D
    cube['D'] = np.rot90(cube['D'], k=-1)  # senso orario
    
    # 2. Salva le facce adiacenti
    back = cube['B'][2, :].copy()
    right = cube['R'][2, :].copy()
    front = cube['F'][2, :].copy()
    left = cube['L'][2, :].copy()
    
    # 3. Riassegna le strisce (ordine opposto a U)
    cube['B'][2, :] = right
    cube['R'][2, :] = front
    cube['F'][2, :] = left
    cube['L'][2, :] = back

# Funzione per ruotare la faccia L (Left) in senso orario
def rotate_left_face_clockwise(cube):
    # 1. Ruota la faccia L
    cube['L'] = np.rot90(cube['L'], k=-1)  # senso orario
    
    # 2. Salva le facce adiacenti
    top = cube['U'][:, 0].copy()
    front = cube['F'][:, 0].copy()
    bottom = cube['D'][:, 0].copy()
    back = cube['B'][:, 2].copy()
    
    # 3. Riassegna le strisce
    cube['U'][:, 0] = back[::-1]
    cube['F'][:, 0] = top
    cube['D'][:, 0] = front
    cube['B'][:, 2] = bottom[::-1]

# Funzione per ruotare la faccia R (Right) in senso orario
def rotate_right_face_clockwise(cube):
    # 1. Ruota la faccia R
    cube['R'] = np.rot90(cube['R'], k=-1)  # senso orario
    
    # 2. Salva le facce adiacenti
    top = cube['U'][:, 2].copy()
    front = cube['F'][:, 2].copy()
    bottom = cube['D'][:, 2].copy()
    back = cube['B'][:, 0].copy()
    
    # 3. Riassegna le strisce (ordine opposto a L)
    cube['U'][:, 2] = front
    cube['F'][:, 2] = bottom
    cube['D'][:, 2] = back[::-1]
    cube['B'][:, 0] = top[::-1]

# Demo di utilizzo
if __name__ == "__main__":
    # Stampa il cubo iniziale
    print("Cubo iniziale:")
    print_net(cube)
    
    # Esempio di rotazione di F con visualizzazione centrata su F
    print("\nDopo rotazione della faccia F:")
    rotate_front_face_clockwise(cube)
    print_net(cube, center_face='F')
    
    # Esempio di rotazione di R con visualizzazione centrata su R
    print("\nDopo rotazione della faccia R:")
    rotate_right_face_clockwise(cube)
    print_net(cube, center_face='R')
    
    # Reset del cubo per demo
    for face in faces:
        cube[face] = np.array([[f"{face}{i}{j}" for j in range(3)] for i in range(3)])
    
    # Esempio di sequenza con visualizzazioni diverse
    print("\nEsempio di sequenza con visualizzazioni diverse:")
    
    print("\n1. Rotazione F (vista da F):")
    rotate_front_face_clockwise(cube)
    print_net(cube, center_face='F')
    
    print("\n2. Rotazione R (vista da R):")
    rotate_right_face_clockwise(cube)
    print_net(cube, center_face='R')
    
    print("\n3. Rotazione U antioraria (vista da U):")
    # U' (rotazione antioraria) = 3 rotazioni orarie
    rotate_up_face_clockwise(cube)
    rotate_up_face_clockwise(cube)
    rotate_up_face_clockwise(cube)
    print_net(cube, center_face='U')
    
    print("\n4. Rotazione L2 (vista da L):")
    rotate_left_face_clockwise(cube)
    rotate_left_face_clockwise(cube)
    print_net(cube, center_face='L')
    
    print("\n5. Rotazione B (vista da B):")
    rotate_back_face_clockwise(cube)
    print_net(cube, center_face='B')
    
    # Reset del cubo per un altro esempio
    for face in faces:
        cube[face] = np.array([[f"{face}{i}{j}" for j in range(3)] for i in range(3)])
    
    # Esempio di rotazione con visualizzazione di tutte le facce
    print("\nEsempio di rotazione D con visualizzazione di tutte le facce:")
    rotate_down_face_clockwise(cube)
    
    print("\nVista da F:")
    print_net(cube, center_face='F')
    
    print("\nVista da B:")
    print_net(cube, center_face='B')
    
    print("\nVista da U:")
    print_net(cube, center_face='U')
    
    print("\nVista da D:")
    print_net(cube, center_face='D')
    
    print("\nVista da L:")
    print_net(cube, center_face='L')
    
    print("\nVista da R:")
    print_net(cube, center_face='R')