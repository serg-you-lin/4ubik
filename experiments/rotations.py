def update_after_front_rotation_clockwise(cube, size):
    """Aggiorna le facce adiacenti dopo la rotazione della faccia frontale"""
    # Salva le facce adiacenti
    up_b_row = cube['Up'][size-1, :].copy()
    right_l_col = cube['Right'][:, 0].copy()
    down_t_row = cube['Down'][0, :].copy()
    left_r_col = cube['Left'][:, size-1].copy()
    
    
    # Riassegna le strisce, facendo attenzione agli ordini
    cube['Up'][size-1, :] = left_r_col[::-1]
    cube['Right'][:, 0] = up_b_row
    cube['Down'][0, :] = right_l_col[::-1]
    cube['Left'][:, size-1] = down_t_row

def update_after_back_rotation_clockwise(cube, size):
    """Aggiorna le facce adiacenti dopo la rotazione della faccia postaeriore"""
    size = size
    # Salva le facce adiacenti
    up_t_row = cube['Up'][0, :].copy()
    left_l_col = cube['Left'][:, 0].copy()
    down_b_row = cube['Down'][size-1, :].copy()
    right_r_col = cube['Right'][:, size-1].copy()
    
    # Riassegna le strisce, facendo attenzione agli ordini
    cube['Up'][0, :] = right_r_col
    cube['Right'][:, size-1] = down_b_row[::-1]
    cube['Down'][size-1, :] = left_l_col
    cube['Left'][:, 0] = up_t_row[::-1]

def update_after_up_rotation_clockwise(cube, size):
    """Aggiorna le facce adiacenti dopo la rotazione della faccia superiore"""
    size = size
    # Salva le facce adiacenti
    front_t_row = cube['Front'][0, :].copy()
    right_t_row = cube['Right'][0, :].copy()
    back_b_row = cube['Back'][size-1, :].copy()
    left_t_row = cube['Left'][0, :].copy()
    
    # Riassegna le strisce
    cube['Front'][0, :] = right_t_row
    cube['Right'][0, :] = back_b_row[::-1]
    cube['Back'][size-1, :] = left_t_row[::-1]
    cube['Left'][0, :] = front_t_row

def update_after_down_rotation_clockwise(cube, size):
    """Aggiorna le facce adiacenti dopo la rotazione della faccia inferiore"""
    size = size
    # Salva le facce adiacenti
    front_b_row = cube['Front'][size-1, :].copy()
    right_b_row = cube['Right'][size-1, :].copy()
    back_t_row = cube['Back'][0, :].copy()
    left_b_row = cube['Left'][size-1, :].copy()
    
    # Riassegna le strisce, facendo attenzione agli ordini
    cube['Front'][size-1, :] = left_b_row
    cube['Right'][size-1, :] = front_b_row
    cube['Back'][0, :] = right_b_row[::-1]
    cube['Left'][size-1, :] = back_t_row[::-1]

def update_after_left_rotation_clockwise(cube, size):
    """Aggiorna le facce adiacenti dopo la rotazione della faccia sinistra"""
    size = size
    # Salva le facce adiacenti
    up_l_col = cube['Up'][:, 0].copy()
    front_l_col = cube['Front'][:, 0].copy()
    down_l_col = cube['Down'][:, 0].copy()
    back_l_col = cube['Back'][:, 0].copy()
    
    # Riassegna le strisce, facendo attenzione agli ordini
    cube['Front'][:, 0] = up_l_col
    cube['Down'][:, 0] = front_l_col
    cube['Back'][:, 0] = down_l_col
    cube['Up'][:, 0] = back_l_col

def update_after_right_rotation_clockwise(cube, size):
    """Aggiorna le facce adiacenti dopo la rotazione della faccia destra"""
    # Salva le facce adiacenti
    up_r_col = cube['Up'][:, size-1].copy()
    back_r_col = cube['Back'][:, size-1].copy()
    down_r_col = cube['Down'][:, size-1].copy()
    front_r_col = cube['Front'][:, size-1].copy()
    
    # Riassegna le strisce, facendo attenzione agli ordini
    cube['Back'][:, size-1] = up_r_col
    cube['Down'][:, size-1] = back_r_col
    cube['Front'][:, size-1] = down_r_col
    cube['Up'][:, size-1] = front_r_col




#################################################################################################################### 
#################################################################################################################### 
#################################################################################################################### 

def update_front_cube_after_x_axis_rot_clockwise(cube, size):
    """Aggiorna i cubi adiacenti dopo la rotazione del cubo sul suo asse x"""
    # Salva le facce adiacenti
    
    up_b_row = cube['Up'][size-1, :].copy()
    right_l_col = cube['Right'][:, 0].copy()
    down_t_row = cube['Down'][0, :].copy()
    left_r_col = cube['Left'][:, size-1].copy()
    
    
    # Riassegna le strisce, facendo attenzione agli ordini
    cube['Up'][size-1, :] = left_r_col[::-1]
    cube['Right'][:, 0] = up_b_row
    cube['Down'][0, :] = right_l_col[::-1]
    cube['Left'][:, size-1] = down_t_row

