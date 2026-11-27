#=======================================
# Proyecto original: https://github.com/eduroboticave/sigepiros
# Apoyo institucional: MINCYT Venezuela - https://mincyt.gob.ve/
# VersiÃ³n Python utiizada: 3.12.3
# Proyecto de cÃ³digo abierto registrado bajo licencia Creative Commons Internacional 4.0 
# AtribuciÃ³n/Reconocimiento-NoComercial-CompartirIgual 4.0 Internacional
# https://github.com/eduroboticave/sigepiros
#========================================
#INSTRUCCIONES PARA SU USO
# 1.- Todos los archivos (imÃ¡genes y script [pista_creator5.py])deben estar dentro de una misma carpeta.
# 2.- NO cambiar el nombre de las imÃ¡genes, eso genera falla.
# 3.- Iniciar el archivo "main_1.py"
# 4.- Una vez iniciado el script, ingresar los parÃ¡metros que soliciten:
#   Ingrese dificultad: #D (1 Ã³ 2 hasta el momento)
#   Ingrese cantidad de filas: #A (el nÃºmero que desee)
#   Ingrese cantidad de columnas: #B (el nÃºmero que desee)
#   Piezas con lÃ­neas a utilizar: #V (siempre menor que #A x #B)
# 5.- Espere, el sistema mostrarÃ¡ una imagen...
# 6.- Si es mucho tiempo de espera, detenga e inicie de nuevo.
#--------------------------------------

import numpy as np
from PIL import Image
from itertools import product
from math import isqrt
import random
from collections import defaultdict
import re
import math
import traceback
from collections import deque
import os
import sys
import signal
global stop_button #Variable de control
stop_button = False

"""
num = numero pieza
difficulty = 0 pieza en blanco, 1, 2 ,3
line = 0 en blanco, 1 recta, 2 curva, 3 mixta
continuity = 0 discontinua, 1 continua
intersection = 0 no interseccion, 1 interseccion
referencia = arreglo 3x3 donde 1 representa salida o entrada y 0 nada. Se guÃ­a por Norte, Sur, Este y Oeste.

Nivel 1:
6x6
Curvas 90 - Min 4
Curvas 180 - 0
Curvas 270 - 0 
Discontinuidades - 0
Intersecciones - 0
VacÃ­os - 12

Nivel 2:
6x6
Curvas 90 - Min 6
Curvas 180 - Min 4 - Max 8
Curvas 270 - 0 
Discontinuidades - Min 2 - Max 4
Intersecciones - 1
VacÃ­os - 10

Nivel 3:
6x6
Curvas 90 - Min 8
Curvas 180 - Min 6
Curvas 270 - Min 4
Discontinuidades - Min 4
Intersecciones - Min 2
VacÃ­os - 8
"""

"""
Arreglo referencia 

array = np.array([[0,0,0],[0,0,0],[0,0,0]])

print(array)

"""

#=======================================
# INICIALIZACIÃ“N PIEZAS E IMAGENES A USAR
#========================================

#InicializaciÃ³n direcciÃ³n temporal (Solo para ejecuable 1 solo archivo, comentar si no usarÃ¡ programa asÃ­)

'''
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    print('running in a PyInstaller bundle')
    
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), 'config_pista.yaml')), 'r') as f:
        sets = yaml.safe_load_all(f)
        sets = list(sets)
        for i,ref in enumerate(sets):
            sets[i]['reference'] = np.asarray(ref.get('reference'))
        image_paths = []
        for ref in sets:
            image_paths.append(os.path.abspath(os.path.join(os.path.dirname(__file__), f'{ref.get("num")}.png')))
        images = [Image.open(path) for path in image_paths]
        print("InformaciÃ³n de Piezas cargada...")
        print('')

else:
    print('running in a normal Python process')
    
    with open('config_pista.yaml', 'r') as f:
        sets = yaml.safe_load_all(f)
        sets = list(sets)
        for i,ref in enumerate(sets):
            sets[i]['reference'] = np.asarray(ref.get('reference'))
        image_paths = []
        for ref in sets:
            image_paths.append(f'{ref.get("num")}.png')
        images = [Image.open(path) for path in image_paths]
        print("InformaciÃ³n de Piezas cargada...")
        print('')
'''
#============================================
# FUNCIONES PARA LA GENERACIÃ“N DE LOOPS (ANILLOS)
#============================================


#Generado con ayuda de IA. Sin modificaciones
#Verifica si casilla es vÃ¡lida para pieza. Se utiliza solo si se van a generar mÃ¡s de 1 loop dentro de la pista
def is_valid_move2(array, x, y, path, existing_loop, step, max_steps, start_pos):
    """Check if a move is valid considering the existing loop and step constraints."""
    rows, cols = array.shape
    if not (0 <= x < rows and 0 <= y < cols):
        return False
    if (x, y) in path:  # Now checking against list
        return False
    if step < max_steps - 1:
        return array[x, y] == 0
    else:
        return (x, y) in existing_loop and (x, y) != start_pos  # Check against list


#Generado con ayuda de IA. Sin modificaciones
#Verifica si casilla es vÃ¡lida para pieza.        
def is_valid_move(array, x, y, path):
    """Check if a move is valid (within bounds and not already in the path)."""
    rows, cols = array.shape
    return 0 <= x < rows and 0 <= y < cols and (x, y) not in path


#Generado con ayuda de IA. Con modificaciones
#Genera loop cerrado de manera aleatoria. Marca los cruces con un 7 y los caminos rectos con un 1.
#El algoritmo se parece al juego de la serpiente. Empieza en una posiciÃ³n inicial (aleatoria), y a partir de allÃ­ toma una direcciÃ³n aleatoria para
#ir construyendo el loop, hasta completarlo. Toma en consideraciÃ³n posibles posiciones futuras a la actual para evitar quedarse estancado en una esquina por ejemplo, regresando a la posiciÃ³n anterior si las posibles posiciones futuras no son Ã³ptimas.

 
def generate_closed_loop(grid, start_pos, num_elements):
    rows = grid.shape[0]
    cols = grid.shape[1] if grid.ndim > 1 else 0
#Por algun motivo esta funciÃ³n, los Ãºltimos dos valores del output path retorna la ultima cell repetida y la inicial/final
#por ejemplo: [(1,2), (1,2), (2,2)]. Se arregla con el return al final path[:-2]. Pero es raro igual.
#Ademas, retorna el camino con 2 valores menos a los pedidos, por algun otro motivo. Se arregla ingresando num_elements + 2
    num_elements = num_elements + 2
#Falta hacer que verifique si la pieza inicial/final debe ser 1 o 7
    start_pos = tuple(start_pos)
    grid[start_pos] = 0
    if not (0 <= start_pos[0] < rows and 0 <= start_pos[1] < cols):
        raise ValueError("Invalid starting position")

    def get_next_pos(current_pos, direction):
        x, y = current_pos
        if direction == 'up':
            return (x-1, y)
        elif direction == 'down':
            return (x+1, y)
        elif direction == 'left':
            return (x, y-1)
        elif direction == 'right':
            return (x, y+1)
        return current_pos

    path = []
    visited = set()

    def backtrack(current_pos, steps):
        nonlocal path
        if steps == num_elements - 1: # - 1
            dx = current_pos[0] - start_pos[0]
            dy = current_pos[1] - start_pos[1]
            if (abs(dx) == 1 and dy == 0) or (abs(dy) == 1 and dx == 0):
                path.append(current_pos)
                path.append(start_pos)
                return True
            return False

        directions = ['up', 'down', 'left', 'right']
        random.shuffle(directions)
        for dir in directions:
            next_pos = get_next_pos(current_pos, dir)
            if next_pos == start_pos and steps + 1 != num_elements:
                continue
            if next_pos in visited or not (0 <= next_pos[0] < rows and 0 <= next_pos[1] < cols):
                continue
            visited.add(next_pos)
            path.append(next_pos)
            #print(path)
            if backtrack(next_pos, steps + 1):
                return True
            visited.remove(next_pos)
            path.pop()
        return False

    path = [start_pos]
    visited.add(start_pos)
    if not backtrack(start_pos, 1):
        return grid, len(path), path
        #raise ValueError("Cannot create loop with given parameters")
    
    full_path = path[:-1]  # Exclude the duplicate start_pos added during backtracking
    full_path.append(start_pos)  # Close the loop

    # Calculate directions between consecutive positions in the full path
    directions = []
    for i in range(len(full_path) - 1):
        current = full_path[i]
        next_p = full_path[i + 1]
        dx = next_p[0] - current[0]
        dy = next_p[1] - current[1]
        if dx == 1:
            directions.append('down')
        elif dx == -1:
            directions.append('up')
        elif dy == 1:
            directions.append('right')
        elif dy == -1:
            directions.append('left')

    # Identify turn positions (where direction changes by 90 degrees)
    turn_positions = set()
    for i in range(len(directions)):
        current_dir = directions[i]
        next_dir = directions[(i + 1) % len(directions)]
        # Check if the direction change is a 90-degree turn
        if (current_dir in ['up', 'down'] and next_dir in ['left', 'right']) or \
           (current_dir in ['left', 'right'] and next_dir in ['up', 'down']):
            turn_positions.add(full_path[i + 1])  # Turn occurs at the next position

    # Mark the grid with 1s and 7s, excluding the last duplicate start_pos
    for i,pos in enumerate(full_path[:-2]): #Estaba full_path[:-1]. CorrecciÃ³n manual, verificar por quÃ© se debe hacer esta correcciÃ³n
        if pos in turn_positions:
            grid[pos[0], pos[1]] = 7
        else:
            grid[pos[0], pos[1]] = 1
            
  # Explicitly check start position's turn status
    if directions:
        last_dir = directions[-1]
        first_dir = directions[0]
        # Check if last->first direction change is a turn
        if (last_dir in ['up', 'down'] and first_dir in ['left', 'right']) or \
           (last_dir in ['left', 'right'] and first_dir in ['up', 'down']):
            grid[start_pos] = 7  # Override if start is a turn
        else:
            grid[start_pos] = 1  # Ensure it's straight if not
            
  # Se aÃ±ade condicional manual. TodavÃ­a no se ha averiguado por quÃ© se debe agregar. La pieza antes de cerrar el loop se coloca como 7 en ocasiones donde no deberÃ­a
    if directions:
      penlast_dir = directions[-2]
      last_dir = directions[-1]
      # Check if last->first direction change is a turn
      if (penlast_dir in ['up', 'down'] and last_dir in ['left', 'right']) or \
         (penlast_dir in ['left', 'right'] and last_dir in ['up', 'down']):
          grid[full_path[-3]] = 7  # Override if start is a turn
          print("cambiada penult a 7")
      else:
          grid[full_path[-3]] = 1  # Ensure it's straight if not
          print("cambiada penult a 1")
            

    return grid, len(full_path), full_path[:-2]

#Experimental, puede generar loops sin caminos rectos. Se debe mejorar si se quiere utilizar

def generate_closed_loop_experimental(grid, start_pos, num_elements, max_straight=0):
    rows = grid.shape[0]
    cols = grid.shape[1] if grid.ndim > 1 else 0

    num_elements = num_elements + 2  # Including the start position and closure

    start_pos = tuple(start_pos)
    grid[start_pos] = 0
    if not (0 <= start_pos[0] < rows and 0 <= start_pos[1] < cols):
        raise ValueError("Invalid starting position")

    def get_next_pos(current_pos, direction):
        x, y = current_pos
        if direction == 'up':
            return (x-1, y)
        elif direction == 'down':
            return (x+1, y)
        elif direction == 'left':
            return (x, y-1)
        elif direction == 'right':
            return (x, y+1)
        return current_pos

    path = []
    visited = set()
    straight_count = 0
    straight_total = 0  # Track total number of 1's

    def backtrack(current_pos, steps, last_direction=None):
        nonlocal straight_count, straight_total
        if steps == num_elements - 1:
            # Closing the loop
            dx = current_pos[0] - start_pos[0]
            dy = current_pos[1] - start_pos[1]
            if (abs(dx) == 1 and dy == 0) or (abs(dy) == 1 and dx == 0):
                path.append(current_pos)
                path.append(start_pos)
                return True
            return False
        
        # Directions to move in the order of preference (prioritizing available space)
        directions = ['up', 'down', 'left', 'right']
        random.shuffle(directions)

        # Sort directions by their proximity to the goal (lower cost = closer to goal)
        def get_direction_score(direction, current_pos):
            next_pos = get_next_pos(current_pos, direction)
            if not (0 <= next_pos[0] < rows and 0 <= next_pos[1] < cols):
                return float('inf')  # invalid direction, very high score
            if next_pos in visited:
                return float('inf')  # already visited, avoid revisiting
            return 1  # Default: all directions have the same score

        # Sort directions by "score", with best directions first
        directions.sort(key=lambda d: get_direction_score(d, current_pos))

        for direction in directions:
            next_pos = get_next_pos(current_pos, direction)
            if next_pos == start_pos and steps + 1 != num_elements:
                continue
            if next_pos in visited or not (0 <= next_pos[0] < rows and 0 <= next_pos[1] < cols):
                continue

            # Ensure we don't exceed max straight segments
            if direction == last_direction:
                if straight_total >= max_straight:
                    continue
                else:
                    straight_count += 1
                    straight_total += 1
            else:
                straight_count = 1  # Reset count for new direction
                straight_total += 1

            visited.add(next_pos)
            path.append(next_pos)

            if backtrack(next_pos, steps + 1, direction):
                return True

            visited.remove(next_pos)
            path.pop()

        return False

    # Retry mechanism for better exploration
    max_attempts = 100
    for attempt in range(max_attempts):
        path = [start_pos]
        visited.add(start_pos)
        straight_count = 0
        straight_total = 0
        if backtrack(start_pos, 1):
            break
    else:
        return grid, 0, []
        #raise ValueError("Unable to generate a closed loop after multiple attempts.")

    full_path = path[:-1]  # Exclude duplicate start_pos
    full_path.append(start_pos)  # Close the loop

    # Calculate directions between consecutive positions in the full path
    directions = []
    for i in range(len(full_path) - 1):
        current = full_path[i]
        next_p = full_path[i + 1]
        dx = next_p[0] - current[0]
        dy = next_p[1] - current[1]
        if dx == 1:
            directions.append('down')
        elif dx == -1:
            directions.append('up')
        elif dy == 1:
            directions.append('right')
        elif dy == -1:
            directions.append('left')

    # Identify turn positions (where direction changes by 90 degrees)
    turn_positions = set()
    for i in range(len(directions)):
        current_dir = directions[i]
        next_dir = directions[(i + 1) % len(directions)]
        if (current_dir in ['up', 'down'] and next_dir in ['left', 'right']) or \
           (current_dir in ['left', 'right'] and next_dir in ['up', 'down']):
            turn_positions.add(full_path[i + 1])

    # Mark the grid with 1s and 7s
    for i, pos in enumerate(full_path[:-2]): 
        if straight_total > max_straight:
            grid[pos[0], pos[1]] = 7
        elif pos in turn_positions:
            grid[pos[0], pos[1]] = 7
        else:
            grid[pos[0], pos[1]] = 1

    # Handle start position explicitly for turn marking
    if directions:
        last_dir = directions[-1]
        first_dir = directions[0]
        if (last_dir in ['up', 'down'] and first_dir in ['left', 'right']) or \
           (last_dir in ['left', 'right'] and first_dir in ['up', 'down']):
            grid[start_pos] = 7  # Override if start is a turn
        else:
            grid[start_pos] = 1  # Ensure it's straight if not

            
  # Se aÃ±ade condicional manual. TodavÃ­a no se ha averiguado por quÃ© se debe agregar. La pieza antes de cerrar el loop se coloca como 7 en ocasiones donde no deberÃ­a
    if directions:
      penlast_dir = directions[-2]
      last_dir = directions[-1]
      # Check if last->first direction change is a turn
      if (penlast_dir in ['up', 'down'] and last_dir in ['left', 'right']) or \
         (penlast_dir in ['left', 'right'] and last_dir in ['up', 'down']):
          grid[full_path[-3]] = 7  # Override if start is a turn
          print("cambiada penult a 7")
      else:
          grid[full_path[-3]] = 1  # Ensure it's straight if not
          print("cambiada penult a 1")

    return grid, len(full_path), full_path[:-2]

    
#Generado con ayuda de IA. Con modificaciones.
#FunciÃ³n muy parecida a la anterior. Solamente se utiliza cuando se quieren generar loops que inicien y cierren en posiciones de otro loop ya presente, generando de esa forma intersecciones entre dos loops (o caminos) diferentes.
def generate_attached_closed_loop(grid, existing_path, num_elements):
    if not existing_path:
        raise ValueError("Existing path is empty")
        
        num_elements = num_elements + 2 #Porque se reemplazan 2 piezas del loop ya existente por intersecciones
    
    # Ensure start and end are distinct positions from the existing loop
    unique_existing = list({tuple(pos) for pos in existing_path})
    if len(unique_existing) < 2:
        raise ValueError("Existing path does not have enough distinct positions")
    start_pos, end_pos = random.sample(unique_existing, 2)
    start_pos = tuple(start_pos)
    end_pos = tuple(end_pos)
    
    rows = grid.shape[0]
    cols = grid.shape[1] if grid.ndim > 1 else 0
    
    if not (0 <= start_pos[0] < rows and 0 <= start_pos[1] < cols):
        raise ValueError("Invalid starting position")
    if not (0 <= end_pos[0] < rows and 0 <= end_pos[1] < cols):
        raise ValueError("Invalid ending position")

    def get_next_pos(current_pos, direction):
        x, y = current_pos
        if direction == 'up':
            return (x-1, y)
        elif direction == 'down':
            return (x+1, y)
        elif direction == 'left':
            return (x, y-1)
        elif direction == 'right':
            return (x, y+1)
        return current_pos

    path = []
    visited = set()

    def backtrack(current_pos, steps):
        nonlocal path
        if steps == num_elements:
            return current_pos == end_pos

        directions = ['up', 'down', 'left', 'right']
        random.shuffle(directions)
        for dir in directions:
            next_pos = get_next_pos(current_pos, dir)
            if next_pos in visited:
                continue
            if not (0 <= next_pos[0] < rows and 0 <= next_pos[1] < cols):
                continue
            if next_pos == end_pos:
                if steps + 1 != num_elements:
                    continue  # Can only end at end_pos on the last step
            else:
                if grid[next_pos] != 0 and next_pos != start_pos:
                    continue  # Avoid existing loop except start and end
            visited.add(next_pos)
            path.append(next_pos)
            if backtrack(next_pos, steps + 1):
                return True
            visited.remove(next_pos)
            path.pop()
        return False

    path = [start_pos]
    visited.add(start_pos)
    if not backtrack(start_pos, 1):
        success = False
        return grid, len(path), path, success
        #raise ValueError("Cannot create path with given parameters")
    
    full_path = path  # Path includes start_pos and end_pos correctly

    # Calculate directions for turn detection
    directions = []
    for i in range(len(full_path) - 1):
        current = full_path[i]
        next_p = full_path[i + 1]
        dx = next_p[0] - current[0]
        dy = next_p[1] - current[1]
        if dx == 1:
            directions.append('down')
        elif dx == -1:
            directions.append('up')
        elif dy == 1:
            directions.append('right')
        elif dy == -1:
            directions.append('left')

    # Identify turn positions
    turn_positions = set()
    for i in range(len(directions) - 1):
        current_dir = directions[i]
        next_dir = directions[i + 1]
        if (current_dir in ['up', 'down'] and next_dir in ['left', 'right']) or \
           (current_dir in ['left', 'right'] and next_dir in ['up', 'down']):
            turn_positions.add(full_path[i + 1])

    #Manualmente se agregÃ³ que si se da una interseccion de 4, cambie pieza por la pieza 16
    inter_4_end = False
    inter_4_init = False
    if grid[end_pos[0], end_pos[1]] == 13:
        print("Detectada intersecciÃ³n de 4")
        inter_4_end = True
    if grid[start_pos[0], start_pos[1]] == 13:
        print("Detectada intersecciÃ³n de 4")
        inter_4_init = True 
               
    # Mark the grid
    for pos in full_path:
        if pos == start_pos or pos == end_pos:
            grid[pos[0], pos[1]] = 13 
        else:
            if pos in turn_positions:
                grid[pos[0], pos[1]] = 7
            else:
                grid[pos[0], pos[1]] = 1
                
    #Manualmente agrego pieza 16 si se da intersecciÃ³n de 4
    if inter_4_end:
        grid[full_path[-2]] = 16
    if inter_4_init:
        grid[full_path[1]] = 16
        
    success = True
    print("Inicial es: ", start_pos)
    print("Final es: ", end_pos)
    return grid, len(full_path), full_path, success
    
"""
#Esta version parece que permite empezar y terminar en el mismo punto del loop ya existente, osea interseccion de 4 en vez de 3.
def generate_attached_closed_loop(grid, existing_path, num_elements):
    if not existing_path:
        raise ValueError("Existing path is empty")
    start_pos = random.choice(existing_path)
    rows = grid.shape[0]
    cols = grid.shape[1] if grid.ndim > 1 else 0
    num_elements = num_elements + 2
    start_pos = tuple(start_pos)
    
    if not (0 <= start_pos[0] < rows and 0 <= start_pos[1] < cols):
        raise ValueError("Invalid starting position")

    def get_next_pos(current_pos, direction):
        x, y = current_pos
        if direction == 'up':
            return (x-1, y)
        elif direction == 'down':
            return (x+1, y)
        elif direction == 'left':
            return (x, y-1)
        elif direction == 'right':
            return (x, y+1)
        return current_pos

    path = []
    visited = set()

    def backtrack(current_pos, steps):
        nonlocal path
        if steps == num_elements - 1:
            dx = current_pos[0] - start_pos[0]
            dy = current_pos[1] - start_pos[1]
            if (abs(dx) == 1 and dy == 0) or (abs(dy) == 1 and dx == 0):
                path.append(current_pos)
                path.append(start_pos)
                return True
            return False

        directions = ['up', 'down', 'left', 'right']
        random.shuffle(directions)
        for dir in directions:
            next_pos = get_next_pos(current_pos, dir)
            if next_pos == start_pos and steps + 1 != num_elements:
                continue
            if next_pos in visited or not (0 <= next_pos[0] < rows and 0 <= next_pos[1] < cols):
                continue
            if grid[next_pos] != 0 and next_pos != start_pos:
                continue
            visited.add(next_pos)
            path.append(next_pos)
            if backtrack(next_pos, steps + 1):
                return True
            visited.remove(next_pos)
            path.pop()
        return False

    path = [start_pos]
    visited.add(start_pos)
    if not backtrack(start_pos, 1):
        raise ValueError("Cannot create loop with given parameters")
    
    full_path = path[:-1]  # Exclude the duplicate start_pos added during backtracking
    full_path.append(start_pos)  # Close the loop

    directions = []
    for i in range(len(full_path) - 1):
        current = full_path[i]
        next_p = full_path[i + 1]
        dx = next_p[0] - current[0]
        dy = next_p[1] - current[1]
        if dx == 1:
            directions.append('down')
        elif dx == -1:
            directions.append('up')
        elif dy == 1:
            directions.append('right')
        elif dy == -1:
            directions.append('left')

    turn_positions = set()
    for i in range(len(directions)):
        current_dir = directions[i]
        next_dir = directions[(i + 1) % len(directions)]
        if (current_dir in ['up', 'down'] and next_dir in ['left', 'right']) or \
           (current_dir in ['left', 'right'] and next_dir in ['up', 'down']):
            turn_positions.add(full_path[i + 1])

    for pos in full_path[:-1]:
        if pos in turn_positions:
            grid[pos[0], pos[1]] = 7
        else:
            grid[pos[0], pos[1]] = 1
    grid[start_pos] = 13
    success = True
    return grid, len(full_path), full_path[:-2], success
"""
"""
def generate_attached_closed_loop(array, start_pos, num_steps, existing_loop):
    rows, cols = array.shape
    x, y = start_pos
    if (x, y) not in existing_loop:  # Linear search
        return array, [], False
    
    original_start_value = array[x, y]
    array[x, y] = 13  # Mark start
    path = [(x, y)]
    prev_dir = None
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    for step in range(num_steps):
        random.shuffle(directions)
        moved = False
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            valid = is_valid_move2(array, nx, ny, path, existing_loop, step, num_steps, start_pos)
            if not valid:
                continue
            
            # Additional checks for validity of next moves (except last step)
            if step < num_steps - 1:
                valid_moves = 0
                for ddx, ddy in directions:
                    nnx, nny = nx + ddx, ny + ddy
                    if 0 <= nnx < rows and 0 <= nny < cols:
                        if (array[nnx, nny] == 0 and (nnx, nny) not in path) or (nnx == nx and nny == ny):
                            valid_moves += 1
                if valid_moves < 2:
                    continue
            
            # Check for direction change to mark 7
            if len(path) >= 1:
                current_dir = (nx - x, ny - y)
                if prev_dir is not None and prev_dir != current_dir:
                    dot = prev_dir[0] * current_dir[0] + prev_dir[1] * current_dir[1]
                    if dot == 0:
                        array[x, y] = 7
                prev_dir = current_dir
            
            # Move to next position
            x, y = nx, ny
            path.append((x, y))
            if step < num_steps - 1:
                array[x, y] = 1
            else:
                array[x, y] = 13  # Mark end
            moved = True
            break
        
        if not moved:
            # Backtracking logic
            if len(path) > 1:
                current_x, current_y = path.pop()
                if step < num_steps - 1 or (current_x, current_y) not in existing_loop:
                    array[current_x, current_y] = 0
                x, y = path[-1]
                if len(path) >= 2:
                    prev_dir = (x - path[-2][0], y - path[-2][1])
                else:
                    prev_dir = None
            else:
                break
    
    # Final validation
    success = False
    end_pos = path[-1] if len(path) > 0 else None
    if len(path) == num_steps + 1 and end_pos in existing_loop and end_pos != start_pos:
        success = True
    else:
        # Cleanup failed path
        for (px, py) in path[1:]:
            if (px, py) != end_pos:
                array[px, py] = 0
        array[start_pos[0], start_pos[1]] = original_start_value
        if end_pos and array[end_pos[0], end_pos[1]] == 8:
            array[end_pos[0], end_pos[1]] = original_start_value
        path = []
    
    return array, path, success
"""

#Repite la funciÃ³n "generate_attached_closed_loop" hasta que el resultado obtenido sea exitoso o se cumplan la mÃ¡xima cantidad de intentos.
def generate_attached_loop_with_retry(array, start_pos, num_steps, existing_loop, replace, max_retries=10):
    global stop_button
    original_array = np.copy(array)
    for _ in range(max_retries):
        temp_array = np.copy(original_array)
        result, len_path, path, success = generate_attached_closed_loop(temp_array, existing_loop, num_steps)
        if stop_button: #Temporal, manera de terminar generaciÃ³n abruptamente
            os.kill(os.getpid(), signal.SIGINT)
        if success:
            return result, path, True
    return original_array, path, False

"""
def generate_attached_loop_with_retry(array, start_pos, num_steps, existing_loop, replace, max_retries=5000):
    original_array = np.copy(array)
    for _ in range(max_retries):
        temp_array = np.copy(original_array)
        result, path, success = generate_attached_closed_loop(temp_array, start_pos, num_steps, existing_loop)
        if success:
            return result, path, True
    return original_array, path, False
"""

#Generado con ayuda de IA. Con modificaciones.
#Repite la funciÃ³n "generate_closed_loop" hasta que el resultado obtenido sea exitoso o se cumplan la mÃ¡xima cantidad de intentos.
def generate_closed_loop_with_retry(array, start_pos, num_steps, max_retries=2):
    global stop_button
    best_array = np.zeros_like(array)
    best_steps = 0  # Track the number of steps completed in the best attempt
    
    for i in range(max_retries):
        # Reset the array
        temp_array = np.zeros_like(array)
        result, steps_completed, path = generate_closed_loop(temp_array, start_pos, num_steps)
        
        # If the loop is fully completed, return it immediately
        if steps_completed >= num_steps + 1:  # +1 for the starting position
            print("Closed Loop generado al intento: ", i)
            check = True
            return result, path, check
        
        # Update the best attempt if this one is better
        if steps_completed > best_steps:
            intento = i
            best_steps = steps_completed
            best_array = result

        if stop_button: #Temporal, manera de terminar generacion abruptamente
            os.kill(os.getpid(), signal.SIGINT)
    
    # If no valid loop is found after max_retries, return the best attempt
    #print("Retornando mejor intento de los hechos, el ", intento)
    check = False
    return best_array, path, check

#Para dificultad 1 experimental
def generate_closed_loop_with_retry_experimental(array, start_pos, num_steps, max_curves, max_retries=4):
    global stop_button
    best_array = np.zeros_like(array)
    best_steps = 0  # Track the number of steps completed in the best attempt
    
    for i in range(max_retries):
        # Reset the array
        temp_array = np.zeros_like(array)
        result, steps_completed, path = generate_closed_loop_experimental(temp_array, start_pos, num_steps, max_curves)
        
        # If the loop is fully completed, return it immediately
        if steps_completed >= num_steps + 1:  # +1 for the starting position
            print("Closed Loop generado al intento: ", i)
            check = True
            return result, path, check
        
        # Update the best attempt if this one is better
        if steps_completed > best_steps:
            intento = i
            best_steps = steps_completed
            best_array = result

        if stop_button: #Temporal, manera de terminar generacion abruptamente
            os.kill(os.getpid(), signal.SIGINT)
    
    # If no valid loop is found after max_retries, return the best attempt
    #print("Retornando mejor intento de los hechos, el ", intento)
    check = False
    return best_array, path, check


#Verifica y modifica la pista (loop) generado para que cumpla con las condiciones de la dificultad elegida.    
def verify_difficulty(rand_array, difficulty, set):

    detected_curves = np.argwhere(rand_array == 7) #Detecta posiciÃ³n curvas
    detected_lines = np.argwhere(rand_array == 1) #Detecta posiciÃ³n lÃ­neas rectas
    detected_inter = np.argwhere(rand_array == 13) #Detecta posiciÃ³n intersecciones
    saved_changes = [] #Se guardan las posiciones cambiadas para no volverlas a cambiar
    saved_changes_lines = []
    rand_changes = 0 #InicializaciÃ³n temporal variable cantidad posibles cambios a realizar
    rand_changes_lines = 0
    rand_changes_lines_c = 0
    rand_changes_inter = 0
    available_to_change = []
    available_to_change_lines = []
    available_to_change_lines_c = []
    available_to_change_inter = []

    #LAS PIEZAS "ESPECIALES" SE PUEDEN DEFINIR MEJOR USANDO LAS REFERENCIAS
    #Por ejemplo si una lÃ­nea es mixta puede ser "recta" o una curva, pero la referencia te puede decir si la pieza no cruza sino que "sigue de largo". Acomodar eso

    if difficulty == 1:
        print(f"Se detectaron: {len(detected_curves)} curvas de 90Â° grados")
        if len(detected_curves) > 4:
            print("Hay mÃ¡s de 4 curvas de 90Â° grados. Cambiando algunas")
        #max_changes = len(detected_curves) - 4
        max_changes = len(detected_curves) #Modificacion por la dificultad. Acomodar mejor despuÃ©s
        if max_changes == 0:
            print("No se realizarÃ¡n cambios")
            rand_changes = 0
        else:
            #rand_changes = np.random.randint(1,max_changes+1) #NÃºmero aleatorio de curvas a cambiar, dejando el mÃ­nimo de 4 curvas en 90Â°
            rand_changes = max_changes #Modificacion por la dificultad. Acomodar mejor despuÃ©s
            print("Se cambiaran aleatoriamente ", rand_changes)

        #Encontrando piezas curvas disponibles para dificultad 1, sin incluir curvas 90Â° que tienen intersection en 1
        available_to_change = []
        for piece in set:
            if piece["difficulty"] == 1 and (piece["line"] == 2 or piece["line"] == 3) and piece["intersection"] == 0:
                available_to_change.append(piece["num"])
        available_to_change.append(5) #Manualmente se aÃ±ade la pieza 5, que no es curva pero sirve como una "curva" recta
        print("Piezas aptas para el cambio: ", available_to_change)
        verify_check = True
        
    if difficulty == 2:
        #Detectando piezas curvas
        print(f"Se detectaron: {len(detected_curves)} curvas de 90Â° grados")
        #if len(detected_curves) < 6: #Si hay menos de 6 curvas de 90Â° grados, generar otro arreglo
        #    verify_check = False 
        #    return rand_array, saved_changes, verify_check
        max_changes = len(detected_curves) - 4
        if max_changes == 0 or max_changes < 0:
            print("No se realizarÃ¡n cambios de curvas")
            rand_changes = np.choice([len(detected_curves), 0], p=[0.5, 0.5]) #O no se cambian o se cambian todas
        else:
            rand_changes = np.random.randint(1,max_changes+1) #NÃºmero aleatorio de curvas a cambiar, dejando el mÃ­nimo de 4 curvas en 90Â°
            rand_changes = max_changes #Esto para cambiar todas las curvas 7 menos el mÃ­nimo, en este caso el -4 de max_changes
            print("Se cambiaran curvas aleatoriamente ", rand_changes)
            
        #Encontrando piezas curvas disponibles para dificultad 2
        available_to_change = []
        for piece in set:
            if (piece["difficulty"] == 1 or piece["difficulty"] == 2) and (piece["line"] == 2 or piece["line"] == 3) and piece["intersection"] == 0 and piece["num"] != 8: #Quito el 8 que es lÃ­nea "recta" pero como tiene mini curva se clasifica como mixta
                available_to_change.append(piece["num"])
        available_to_change.append(5) #Manualmente se aÃ±ade la pieza 5, que no es curva pero sirve como una "curva" recta
        print("Piezas curvas aptas para el cambio: ", available_to_change)
        verify_check = True
        
        #Detectando piezas lÃ­neas rectas a cambiar a discontÃ­nuas
        print(f"Se detectaron: {len(detected_lines)} piezas lÃ­nea recta")
        max_changes = 4 #Cantidad maxima de lÃ­neas rectas contÃ­nuas a discontÃ­nuas a cambiar
        rand_changes_lines = np.random.randint(2,max_changes+1) #El mÃ­nimo es 2
        print("LÃ­neas rectas contÃ­nuas a cambiar por discontÃ­nuas: ", rand_changes_lines)
        
        #Encontrando piezas lÃ­neas recta discontÃ­nuas disponibles para dificultad 2
        available_to_change_lines = []
        for piece in set:
            if (piece["difficulty"] == 1 or piece["difficulty"] == 2) and piece["line"] == 1 and piece["intersection"] == 0 and piece["continuity"] == 0:
                available_to_change_lines.append(piece["num"])
        print("Piezas rectas discontÃ­nuas aptas para el cambio: ", available_to_change_lines)
        verify_check = True
        
        #Encontrando piezas lÃ­neas rectas contÃ­nuas para cambiar (por otras contÃ­nuas) y definiendo cuÃ¡ntas se cambiarÃ¡n
        max_changes = len(detected_lines) - 4 #MÃ¡ximos cambios son todas las lÃ­neas rectas presentes menos las que se cambiaran a discontÃ­nuas
        if max_changes < 0:
            max_changes = 0
        rand_changes_lines_c = np.random.randint(0,max_changes+1) #MÃ­nimo es ningun cambio y mÃ¡ximo el mencionado
        print("LÃ­neas rectas a cambiar por otras rectas: ", rand_changes_lines_c)
        
        available_to_change_lines_c = []
        for piece in set:
            if (piece["difficulty"] == 1 or piece["difficulty"] == 2) and piece["line"] == 1 and piece["intersection"] == 0 and piece["continuity"] == 1 and piece["num"] != 1 and piece["num"] != 5: #Excluyo la lÃ­nea recta normal y el caso especial de la pieza 5
                available_to_change_lines_c.append(piece["num"])
        available_to_change_lines_c.append(8) #Agrego manualmente pieza 8, que es "recta" pero con una mini curva y por eso en el dict dice que es mixta
        print("Piezas rectas contÃ­nuas aptas para el cambio: ", available_to_change_lines_c)
        verify_check = True
        
        
    if difficulty == 3:
        #Detectando piezas curvas
        print(f"Se detectaron: {len(detected_curves)} curvas de 90Â° grados")
        #if len(detected_curves) < 8: #Si hay menos de 6 curvas de 90Â° grados, generar otro arreglo. Creo que esto es mejor comentarlo al final
        #    verify_check = False 
        #    return rand_array, saved_changes, verify_check
        max_changes = len(detected_curves) - 4
        if max_changes == 0 or max_changes < 0:
            print("No se realizarÃ¡n cambios de curvas")
            rand_changes = 0
        else:
            #rand_changes = np.random.randint(1,max_changes+1) #NÃºmero aleatorio de curvas a cambiar, dejando el mÃ­nimo de 4 curvas en 90Â°
            rand_changes = len(detected_curves) - 4 #Comento o descomento si quiero aleatoriezar TODAS las curvas. O pongo y quito -8
            print("Se cambiaran curvas aleatoriamente ", rand_changes) 
                   
        #Encontrando piezas curvas disponibles para dificultad 3
        available_to_change = []
        for piece in set: 
            if (piece["difficulty"] == 3 or piece["difficulty"] == 2 or piece["difficulty"] == 1) and (piece["line"] == 2 or piece["line"] == 3) and piece["intersection"] == 0 and piece["num"] != 8 and piece["num"] != 16 and piece["num"] != 18: #Quito el 8 que es lÃ­nea "recta" pero como tiene mini curva se clasifica como mixta. Quito eel 16 porque es una pieza que solo tiene 1 entrada y esa entrada es la misma salida. No es una curva como tal. El 18 por la misma razÃ³n que la pieza 8.
                available_to_change.append(piece["num"])
        available_to_change.append(5) #Manualmente se aÃ±ade la pieza 5, que no es curva pero sirve como una "curva" recta
        available_to_change.append(17) #Manualmente se aÃ±ade pieza 17, que tiene "interseccion" pero sigue siendo "curva".
        print("Piezas curvas aptas para el cambio: ", available_to_change)
        verify_check = True
        
        #Detectando piezas lÃ­neas rectas a cambiar a discontÃ­nuas
        print(f"Se detectaron: {len(detected_lines)} piezas lÃ­nea recta")
        max_changes = 4 #Cantidad maxima de lÃ­neas rectas contÃ­nuas a discontÃ­nuas a cambiar
        #rand_changes_lines = max_changes #En este caso el mÃ­nimo y mÃ¡ximo es 4
        if len(detected_lines) < max_changes:
            rand_changes_lines = len(detected_lines)
            max_changes = len(detected_lines)
            rand_changes_lines = np.random.randint(0,max_changes+1)
        else:
            rand_changes_lines = np.random.randint(0,max_changes+1)
        print("LÃ­neas rectas contÃ­nuas a cambiar por discontÃ­nuas: ", rand_changes_lines)
        
        #Encontrando piezas lÃ­neas recta discontÃ­nuas disponibles para dificultad 3
        available_to_change_lines = []
        for piece in set:
            if (piece["difficulty"] == 1 or piece["difficulty"] == 2 or piece["difficulty"] == 3) and piece["line"] == 1 and piece["intersection"] == 0 and piece["continuity"] == 0:
                available_to_change_lines.append(piece["num"])
        print("Piezas rectas discontÃ­nuas aptas para el cambio: ", available_to_change_lines)
        verify_check = True        

        #Encontrando piezas lÃ­neas rectas contÃ­nuas para cambiar (por otras contÃ­nuas) y definiendo cuÃ¡ntas se cambiarÃ¡n
        max_changes = len(detected_lines) - 4 #MÃ¡ximos cambios son todas las lÃ­neas rectas presentes menos las que se cambiaran a discontÃ­nuas
        if len(detected_lines) < max_changes or max_changes < 0:
            max_changes = len(detected_lines) #Si se detectan 3 lineas, un while loop de abajo no se completa, por eso esta modificaciÃ³n
        rand_changes_lines_c = np.random.randint(0,max_changes+1) #MÃ­nimo es ningun cambio y mÃ¡ximo el mencionado
        print("LÃ­neas rectas a cambiar por otras rectas: ", rand_changes_lines_c)
        
        available_to_change_lines_c = []
        for piece in set:
            if (piece["difficulty"] == 1 or piece["difficulty"] == 2 or piece["difficulty"] == 3) and piece["line"] == 1 and piece["intersection"] == 0 and piece["continuity"] == 1 and piece["num"] != 1 and piece["num"] != 5: #Excluyo la lÃ­nea recta normal y el caso especial de la pieza 5
                available_to_change_lines_c.append(piece["num"])
        available_to_change_lines_c.append(8) #Agrego manualmente pieza 8, que es "recta" pero con una mini curva y por eso en el dict dice que es mixta
        available_to_change_lines_c.append(12) #Agrego 12 y 18 por misma razÃ³n que arriba
        available_to_change_lines_c.append(18)
        print("Piezas rectas contÃ­nuas aptas para el cambio: ", available_to_change_lines_c)
        verify_check = True            
            
    #Se tienen piezas aptas para el cambio y la cantidad de piezas a cambiar. Se eligen cuÃ¡les se cambiarÃ¡n de manera aleatoria
    
    print("Aplicando cambios...")
    #Cambios en curvas
    index_to_change = 1 #InicializaciÃ³n temporal
    for i in range(rand_changes):
        while index_to_change in saved_changes:
            index_to_change = np.random.randint(0,len(detected_curves))
        #Elige posicion aleatoria donde hay curva 90Â° grados. Se elige indice del arreglo que tiene dichas posiciones
        saved_changes.append(index_to_change)
        index_1, index_2 = detected_curves[index_to_change]
        #print(f"{index_1},{index_2}")
        piece_to_change = np.random.choice(available_to_change,1)[0] #Elige pieza aleatoria para reemplazar en esa posiciÃ³n
        #print(piece_to_change)
        rand_array[index_1][index_2] = piece_to_change
    print("Curvas cambiadas...")
    print(saved_changes)
    
    #Cambios en lÃ­neas rectas contÃ­nuas a discontÃ­nuas
    index_to_change = 1 #InicializaciÃ³n temporal
    print("Se detectaron lineas: ", detected_lines)
    for i in range(rand_changes_lines):
        temp_cont = 0 #Arreglo temporal, en ocasiones (3 lÃ­neas detectadas, de momento) el while nunca termina
        while index_to_change in saved_changes_lines:
            print("index_to_changes es: ", index_to_change)
            print("saved_hanges_lines es: ", saved_changes_lines)
            index_to_change = np.random.randint(0,len(detected_lines))
            temp_cont+=1
            if temp_cont > 20:
                break
        saved_changes_lines.append(index_to_change)
        if len(detected_lines) == 1: #Arreglo temporal, en casos que solo se detete una lÃ­nea
            print("Arreglo temporal dificultad 2 activado")
            index_to_change = 0
        index_1, index_2 = detected_lines[index_to_change]
        piece_to_change = np.random.choice(available_to_change_lines,1)[0]
        rand_array[index_1][index_2] = piece_to_change
    print("LÃ­neas rectas contÃ­nuas a discontÃ­nuas cambiadas...")
    print(saved_changes_lines)
        
    #Cambios en lÃ­neas rectas contÃ­nuas a otras contÃ­nuas
    index_to_change = 1 #InicializaciÃ³n temporal  
    for i in range(rand_changes_lines_c):
        temp_cont = 0
        while index_to_change in saved_changes_lines:
            index_to_change = np.random.randint(0,len(detected_lines))
            temp_cont += 1
            if temp_cont > 20:
                break
        saved_changes_lines.append(index_to_change)
        index_1, index_2 = detected_lines[index_to_change]
        piece_to_change = np.random.choice(available_to_change_lines_c,1)[0]
        rand_array[index_1][index_2] = piece_to_change
    print("LÃ­neas rectas cambiadas...")
    print(saved_changes_lines)
        
    return rand_array, saved_changes, verify_check
   
    
def verify_difficulty_inter(rand_array, difficulty, set):

    detected_inter = np.argwhere(rand_array == 13)
    rand_changes_inter = 0
    available_to_change_inter = []
    saved_changes = []
    
    if difficulty == 2:
        if len(detected_inter) < 1 or len(detected_inter) > 2:
            print("Hay mÃ¡s o menos intersecciones de las permitidas por la dificultad. Volver a generar loop")
            verify_check = False
            return rand_array, saved_changes, verify_check
    
    #Encontrando piezas interseccion para cambiarlas por otras piezas interseccion
    max_changes = len(detected_inter) #MÃ¡ximos cambios son todas las intersecciones presentes
        
    rand_changes_inter = np.random.randint(0,max_changes+1) #MÃ­nimo es ningun cambio y mÃ¡ximo el mencionado
    print("LÃ­neas rectas a cambiar por otras rectas: ", rand_changes_inter)

    #Modificacion hecha para la dificultad 2, modificar luego para acomodar mejor
    if difficulty == 2:
        rand_changes_inter = max_changes
        
    available_to_change_inter = []
    for piece in set:
        if (piece["difficulty"] == 1 or piece["difficulty"] == 2) and piece["intersection"] == 1 and piece["num"] != 7: #Pieza 7 es curva pero muy cerrada por eso la marcan como interseccion, pero en este caso se excluye esta pieza pues se buscan intersecciones de 3 caminos:
            available_to_change_inter.append(piece["num"])
        
    print("Piezas intersecciÃ³n aptas para el cambio: ", available_to_change_inter)
    verify_check = True

    #Cambios en intersecciones a otras intersecciones
    index_to_change = 1 #InicializaciÃ³n temporal  
    for i in range(rand_changes_inter):
        while index_to_change in saved_changes:
            index_to_change = np.random.randint(0,len(detected_inter))
        saved_changes.append(index_to_change)
        index_1, index_2 = detected_inter[index_to_change]
        piece_to_change = np.random.choice(available_to_change_inter,1)[0]
        rand_array[index_1][index_2] = piece_to_change
    print("Intersecciones cambiadas...")
    print(saved_changes)

    return rand_array, saved_changes, verify_check
 
def create_initial_loop(difficulty, dim_row, dim_col, num_randoms):

    print(f"Creando arreglo inicial {dim_row}x{dim_col} con pieza aleatoria en posiciÃ³n aleatoria para dificultad {difficulty}")
    rand_array = (np.zeros((dim_row,dim_col), dtype=np.int8))
    init_row = np.random.randint(0,dim_row)
    init_col = np.random.randint(0,dim_col)
    rand_array[init_row][init_col] = 1 #np.random.randint(1,8) #Agrego el nÃºmero aleatorio?
    print(rand_array)
    check = False
    print(f"PosiciÃ³n inicial: ({init_row}, {init_col})")
        
    #Generando primer loop completo (Se crean mÃ¡s dependiendo de la dificultad y parÃ¡metros elegidos u obtenidos aleatoriamente)
    cont_gen = 0
    sum = 0
    print("\nGenerando primer loop en base al arreglo inicial...")
    if difficulty == 4: #Esto activa dificultad 1 experimental, no es que haya dificultad 4.
        max_curves = 0
        while not check:
            print("Iterando...")
            rand_array, path, check = generate_closed_loop_with_retry_experimental(rand_array, (init_row,init_col), num_randoms, max_curves)
            if not check:
                cont_gen += 1
            if cont_gen % 3==0: #Cada 3 intentos fallidos se trata de generar el loop con una pieza menos
                sum += 1
                num_randoms -= 1
                #max_curves = 0
            if cont_gen % 2 == 0: #Cada 2 intentos se trata de agregar una recta
                #max_curves += 1
                pass
            if cont_gen == 15: #A los 12 intentos fallidos se cambia la posiciÃ³n inicial, y se reinicia el proceso
                print("240000 intentos fallidos. Cambiando posiciÃ³n de inicio de anillo aleatoriamente")
                init_row = np.random.randint(0,dim_row)
                init_col = np.random.randint(0,dim_col)
                print(f"Nueva posiciÃ³n es: ({init_row}, {init_col})")
                cont_gen = 0
                #num_randoms += sum #Se resetea num_randoms a su valor inicial original
                #max_curves = 0
                sum = 0
    else:
        while not check:
            print("Iterando...")
            rand_array, path, check = generate_closed_loop_with_retry(rand_array, (init_row,init_col), num_randoms)
            if not check:
                cont_gen += 1
            if cont_gen % 3==0: #Cada 3 intentos fallidos se trata de generar el loop con una pieza menos
                sum += 1
                num_randoms -= 1
            if cont_gen == 15: #A los 15 intentos fallidos se cambia la posiciÃ³n inicial, y se reinicia el proceso
                print("240000 intentos fallidos. Cambiando posiciÃ³n de inicio de anillo aleatoriamente")
                init_row = np.random.randint(0,dim_row)
                init_col = np.random.randint(0,dim_col)
                print(f"Nueva posiciÃ³n es: ({init_row}, {init_col})")
                cont_gen = 0
                num_randoms += sum #Se resetea num_randoms a su valor inicial original
                sum = 0
           

            
    print("")
    print("Arreglo generado:")
    print(rand_array)
    
    return rand_array, path, (init_row,init_col), sum
 
 
def create_intersection_loop(rand_array, difficulty, num_randoms, path):
    
    #Si el/los loop/loops generados deben tener intersecciones con otros. Se crea otro loop utilizando como posiciÃ³n inicial y final el camino de otro loop.
    if difficulty == 2 or difficulty == 3:
    
        #Se identifica el camino del loop generado, para definir una posiciÃ³n inicial en caso de nuevo loop a incluir en la pista
        init_pos2 = np.argwhere(rand_array == 1)
        init_pos3 = np.argwhere(rand_array == 7)
        init_pos4 = np.argwhere(rand_array == 13)
        init_pos2_available = np.concatenate((init_pos2,init_pos3))
        if len(init_pos4) > 0:
            init_pos2_available = np.concatenate((init_pos2_available,init_pos4))
        init_pos2 = np.random.randint(0,len(init_pos2_available))
        init_pos2 = init_pos2_available[init_pos2] #Este bloque del cÃ³digo se puede optimizar y hacer en menos lÃ­neas
        
        failed_attemps = 0
        check = False
        cont_gen = 0
        print("Generando un nuevo loop a incluir en la pista...")
        while not check:
            print("Iterando...")
            print("Segunda posiciÃ³n inicial: ", init_pos2)
            print("path entrante es: ", path)
            rand_array, path2, check = generate_attached_loop_with_retry(rand_array, (init_pos2[0],init_pos2[1]), num_randoms, path, True)
            if not check:
                cont_gen += 1
            if cont_gen == 3:
                print("Varios intentos fallidos. Cambiando posiciÃ³n de inicio de anillo aleatoriamente")
                print(rand_array)
                init_pos2 = np.random.randint(0,len(init_pos2_available))
                init_pos2 = init_pos2_available[init_pos2]
                print(f"Nueva posiciÃ³n es: {init_pos2}")
                cont_gen = 0
                failed_attemps += 1
            
            if failed_attemps > 5:
                 print("Muchos intentos fallidos. Reiniciando algoritmo para generar loop distinto")
                 failed_attemps = 0
                 return False, False, False, False
            
        print("")
        print("Loop generado junto al anterior: ")
        print(rand_array)
        print("Punto inicial es:  ", (init_pos2[0],init_pos2[1]))
        path1 = path
        path = path + path2
        
        return rand_array, path1, path2, path
 
#=======================================
# Funciones CreaciÃ³n de imÃ¡gen de la/las pista/s creadas
#=======================================


#Se utiliza para detectar cambios de direcciÃ³n en el loop generado.
def get_direction(current, next_point):
    """Determine the direction from current to next point."""
    dx = next_point[0] - current[0]
    dy = next_point[1] - current[1]
    
    if dx == 0 and dy == 1:
        return "right"
    elif dx == 0 and dy == -1:
        return "left"
    elif dx == 1 and dy == 0:
        return "down"
    elif dx == -1 and dy == 0:
        return "up"
    else:
        return "unknown"  # Handle other cases if needed
       

#Generado con ayuda de IA. Sin modificaciones.
#Detecta los cambios de direcciÃ³n en el loop generado y les otorga una identificaciÃ³n "verbal"    
def detect_path_segments(path):
    """Detect segments in closed loop with uniform direction tracking."""
    if len(path) < 2:
        return []
    
    segments = []
    n = len(path)
    
    # Calculate directions for all points (including last->first)
    directions = []
    for i in range(n):
        next_i = (i + 1) % n  # Wrap around for last point
        directions.append(get_direction(path[i], path[next_i]))
    
    # Track previous direction using last point's direction as initial
    prev_dir = directions[-1]  # Start with direction from last to first
    
    # Process all points in sequence
    for i in range(n):
        current_dir = directions[i]
        
        # Check if direction changed from previous segment
        if current_dir != prev_dir:
            segments.append((path[i], f"Turn from {prev_dir} to {current_dir}"))
        else:
            segments.append((path[i], f"Continue {prev_dir}"))
        
        prev_dir = current_dir
    
    return segments 


#Generado con ayuda de IA. Sin modificaciones.
#La funciÃ³n "generate_attached_closed_loop" retorna el camino seguido por el loop creado, pero no retorna el camino completo, pues parte del mismo corresponde a un segmento compartido con uno o mÃ¡s loops dentro de la pista generada. Esta funciÃ³n se encarga de completar estos caminos, con la intenciÃ³n de identificar correctamente las direcciones que toman todos los anillos generados dentro de la pista, facilitando conocer las direcciones que toman cada una de las intersecciones que se hayan generado.         
def complete_loops(paths):
    # The first path is the complete loop (assumed to be closed)
    complete_loop = paths[0].copy()
    completed_paths = [complete_loop.copy()]

    for path in paths[1:]:
        current_path = path.copy()
        if not current_path:
            completed_paths.append(current_path.copy())
            continue

        start_point = current_path[0]
        end_point = current_path[-1]

        # Find indices in the complete loop
        try:
            end_index = complete_loop.index(end_point)
            start_index = complete_loop.index(start_point)
        except ValueError:
            # No connection found; leave the path as is
            completed_paths.append(current_path.copy())
            continue

        # Generate possible connecting segments
        # Clockwise segment (end to start)
        if end_index <= start_index:
            clockwise_segment = complete_loop[end_index:start_index + 1]
        else:
            clockwise_segment = complete_loop[end_index:] + complete_loop[:start_index + 1]

        # Counter-clockwise segment (reverse direction)
        if start_index <= end_index:
            counter_clockwise_segment = complete_loop[start_index:end_index + 1][::-1]
        else:
            counter_clockwise_segment = (complete_loop[start_index:] + complete_loop[:end_index + 1])[::-1]

        # Choose the shorter segment
        if len(clockwise_segment) <= len(counter_clockwise_segment):
            connecting_segment = clockwise_segment
        else:
            connecting_segment = counter_clockwise_segment

        # Extend the current path with the connecting segment, excluding end_point and start_point
        new_path = current_path.copy()
        new_path.extend(connecting_segment[1:-1])  # Skip end_point and start_point

        completed_paths.append(new_path)

    return completed_paths
 
   
#Esta funciÃ³n se utilizÃ³, pero la lÃ³gica general fue cambiada. Se deja comentada en caso de tener que volver a la lÃ³gica anterior.
"""
def analyze_intersections(intersection_data):
    # Define the order in which directions should be listed
    direction_order = ['up', 'down', 'left', 'right']
    point_directions = defaultdict(set)
    
    for (point, instruction) in intersection_data:
        # Convert instruction to lowercase for consistent processing
        instruction_lower = instruction.lower()
        
        if instruction_lower.startswith('turn from'):
            parts = instruction_lower.split()
            from_dir = parts[2]
            to_dir = parts[4]
            point_directions[point].add(from_dir)
            point_directions[point].add(to_dir)
        elif instruction_lower.startswith('continue'):
            parts = instruction_lower.split()
            direction = parts[1]
            point_directions[point].add(direction)
    
    result = []
    for point in point_directions:
        # Sort the directions based on the predefined order
        directions = sorted(point_directions[point], key=lambda x: direction_order.index(x))
        
        # Format the directions into the required string
        if len(directions) == 1:
            direction_str = f"Intersection {directions[0]}"
        else:
            if len(directions) == 2:
                direction_str = f"Intersection {directions[0]} and {directions[1]}"
            else:
                all_but_last = ", ".join(directions[:-1])
                direction_str = f"Intersection {all_but_last} and {directions[-1]}"
        
        result.append((point, direction_str))
    
    return result
""" 


#Generado con ayuda de IA. Sin modificaciones.
#Analiza los caminos seguidos de todos los loops generados dentro de la pista, y verifica para las posiciones de interÃ©s (generalmente intersecciones) cuÃ¡les direcciones estÃ¡n conectadas, dando una identificaciÃ³n "verbal" a estas direcciones. Esto se utiliza para rotar las imÃ¡genes de las piezas para que conecten correctamente (visualmente) en la imÃ¡gen de la pista completa generada.
#ESTA FUNCIÃ“N A NIVEL PRÃCTICO NO SE UTILIZA MÃS, PERO NO SE MODIFICÃ“ PARA NO ALTERAR LA SECUENCIA DE EJECUCIÃ“N DEL PROGRAMA
#ESTO SE DEBE CAMBIAR A FUTURO
def analyze_intersections(intersection_data):
    direction_order = ['up', 'down', 'left', 'right']
    point_directions = defaultdict(set)
    
    for (point, instruction) in intersection_data:
        instruction_clean = re.sub(r'[^\w\s]', '', instruction.lower())
        
        # Parse "Turn from X to Y" and similar patterns
        turn_match = re.search(
            r'turn\s+(?:from\s+)?(\w+)\s+(?:to|towards|into)\s+(\w+)', 
            instruction_clean
        )
        if turn_match:
            from_dir, to_dir = turn_match.group(1).strip(), turn_match.group(2).strip()
            if from_dir in direction_order:
                point_directions[point].add(from_dir)
            if to_dir in direction_order:
                point_directions[point].add(to_dir)
        
        # Parse "Continue X", "Proceed X", etc.
        move_match = re.search(
            r'(continue|proceed|go|move)\s+(\w+)', 
            instruction_clean
        )
        if move_match:
            direction = move_match.group(2).strip()
            if direction in direction_order:
                point_directions[point].add(direction)
    
    # Format results
    result = []
    for point in point_directions:
        directions = sorted(
            [d for d in point_directions[point] if d in direction_order],
            key=lambda x: direction_order.index(x)
        )
        if not directions:
            continue
        
        if len(directions) == 1:
            direction_str = f"Intersection {directions[0]}"
        else:
            direction_str = "Intersection " + ", ".join(directions[:-1]) + (
                " and " + directions[-1] if len(directions) > 1 else ""
            )
        
        result.append((point, direction_str))
    
    return result


#Generada con ayuda de IA. Con modificaciones.
#Se utiliza para separar elementos de interes de un arreglo o lista. En este caso se separan las coordenadas de interÃ©s en la lista que contiene las posiciones de las piezas y las direcciones que siguen los loops generados (para cada pieza en especÃ­fico). Es decir, la lista que retorna la funciÃ³n "detect_path_segments" 
def filter_elements_by_point(arrays, target_point):
    filtered_elements = []
    for arr in arrays:
        for element in arr:
            # Check if the element is a tuple and matches the target point
            if isinstance(element, tuple) and len(element) >= 1 and element[0] == target_point:
                filtered_elements.append(element)
    return filtered_elements


#Elimina de una lista los elementos de interÃ©s. En este caso se utiliza para eliminar de la lista generada por "detect_path_segments" las posiciones repetidas, pues se reemplazan con el anÃ¡lisis de direcciÃ³n obtenido por la funciÃ³n "analyze_intersections" si en dichas posiciones se conectan dos o mÃ¡s loops (intersecciones).
def erase_elements_by_point(arr, target_point):
    return [element for element in arr if element[0] != target_point]


#Generado con ayuda de IA. Con modificaciones.
#Verifica las direcciones "verbales" para el caso de las intersecciones. Se utiliza para rotar (visualmente) de manera correcta las imÃ¡genes de la pista completa generada. Se utiliza en la funciÃ³n "rotate_image", para identificar si una intersecciÃ³n se conecta por arriba, abajo, izquierda y/o derecha.
def contains_direction(s, target_words):
    return all(re.search(rf"\b{word}\b", s, re.IGNORECASE) for word in target_words)


def define_inter_path(difficulty, rand_array, path, n_inter):

    intersections_index_list = []
    if difficulty == 2 or difficulty == 3:
        print("Definiendo el camino seguido por cada loop de manera independiente...")
        intersections_index = np.argwhere(rand_array == 13)
        for p in intersections_index:
            intersections_index_list.append((p[0],p[1])) #Puntos donde hay intersecciones
        if difficulty == 2:
            loop_paths = complete_loops([path[0], path[1]]) #Caminos separados, para retornar el camino completo de cada loop
        if difficulty == 3 and n_inter == 2:
            loop_paths = complete_loops([path[0], path[1]])
        if difficulty == 3 and n_inter == 4:
            loop_paths = complete_loops([path[0], path[1], path[2], path[3]])
        if difficulty == 3 and n_inter == 6:
            loop_paths = complete_loops([path[0], path[1], path[2], path[3], path[4], path[5]])
            
        print("Loops separados: ")
        print(loop_paths)
        print(f"Total de: {len(loop_paths)} loops")
    
        turns = []
        turns_for_inter = []
        for n, loop in enumerate(loop_paths):
            print("")
            print("Loop ", n)
            loop_turn = detect_path_segments(loop)
            turns = turns + loop_turn
            turns_for_inter.append(loop_turn)
            for turn_loop in loop_turn:
                print(f"At {turn_loop[0]}, {turn_loop[1]}")
    
        output_intersections = []
        for inter_point in intersections_index_list:
            inter_points1= filter_elements_by_point([turns_for_inter[0], turns_for_inter[1]], inter_point)
            inter_points1 = analyze_intersections(inter_points1)
            output_intersections = output_intersections + inter_points1
            turns = erase_elements_by_point(turns, inter_point) #Se borra de Turns los puntos que hay interseccion (y no estÃ¡n marcados como tal), para reemplazarlos con los analizados
        
        turns = turns + output_intersections
        
        return turns

def define_find_intersections(paths, intersection_points):
    # Convert intersection points to a set of tuples
    intersection_set = set()
    for pt in intersection_points:
        if isinstance(pt, np.ndarray):
            intersection_set.add(tuple(pt.tolist()))
        else:
            intersection_set.add(tuple(pt))

    # Build incoming directions based on path flow
    incoming_directions = defaultdict(set)
    for path in paths:
        # Convert all points in the path to tuples
        tuple_path = [tuple(point) for point in path]
        for i in range(1, len(tuple_path)):
            current_pt = tuple_path[i]
            if current_pt in intersection_set:
                prev_pt = tuple_path[i-1]
                dx = current_pt[0] - prev_pt[0]
                dy = current_pt[1] - prev_pt[1]
                # Determine direction from previous to current point
                if dx == 1:
                    incoming_directions[current_pt].add('right')
                elif dx == -1:
                    incoming_directions[current_pt].add('left')
                elif dy == 1:
                    incoming_directions[current_pt].add('down')
                elif dy == -1:
                    incoming_directions[current_pt].add('up')

    # Prepare results
    results = []
    for pt in intersection_points:
        # Convert to tuple
        pt_tuple = tuple(pt.tolist()) if isinstance(pt, np.ndarray) else tuple(pt)
        directions = incoming_directions.get(pt_tuple, set())
        
        # Order directions as up, down, left, right
        ordered = []
        for direction in ['up', 'down', 'left', 'right']:
            if direction in directions:
                ordered.append(direction)
        
        # Format description
        if not ordered:
            desc = "with no incoming directions"
        else:
            if len(ordered) == 1:
                desc = ordered[0]
            else:
                desc = ", ".join(ordered[:-1]) + (" and " + ordered[-1] if len(ordered) > 1 else "")
        
        results.append((pt_tuple, f"Intersection {desc}"))

    # Sort by coordinates
    results.sort(key=lambda x: (x[0][0], x[0][1]))
    return results

def find_valid_rotations(grid, target_index): #Esta funciÃ³n considera todas las referencias default de las intersecciones de 3 caminos como
#[0, 1, 0][0, 0 ,1][0, 1, 0]
    rows, cols = grid.shape
    target_row, target_col = target_index
    angle = 0
    derecha = False
    izquierda = False
    abajo = False
    arriba = False
    inter_derecha = False
    inter_izquierda = False
    inter_abajo = False
    inter_arriba = False
    print("Actual: ", target_index)

    if len(np.argwhere(grid[target_row, target_col] == 1)) == 1: #Pieza 16, solo tiene entrada y salida en una sola posiciÃ³n
        print("PIEZA 16 DETECTADA, CORRIGIENDO ROTACION...")
        if target_col + 1 < cols: #Si hay arreglo a la derecha y este tiene 1 en posiciÃ³n izquierda y no es interseccion
            if grid[target_row, target_col + 1][1, 0] == 1 and not len(np.argwhere(grid[target_row, target_col + 1] == 1)) == 3:
                angle = 90 #La 16 conecta en direcciÃ³n derecha
                return angle
            
        if target_col - 1 >= 0: #Si hay arreglo a la izquierda y este tiene 1 en posiciÃ³n derecha y no es interseccion
            if grid[target_row, target_col - 1][1, 2] == 1 and not len(np.argwhere(grid[target_row, target_col - 1] == 1)) == 3:
                angle = 270 #La 16 conecta en direcciÃ³n izquierda
                return angle
            
        if target_row + 1 < rows: #Si hay arreglo abajo y este tiene 1 en posiciÃ³n arribay y no es interseccion
            if grid[target_row + 1, target_col][0, 1] == 1 and not len(np.argwhere(grid[target_row + 1, target_col] == 1)) == 3:
                angle = 0 #La 16 conecta en direcciÃ³n abajo
                return angle

        if target_row - 1 >= 0: #Si hay arreglo arriba y este tiene 1 en posiciÃ³n abajo y no es interseccion
            if grid[target_row - 1, target_col][2, 1] == 1 and not len(np.argwhere(grid[target_row - 1, target_col] == 1)) == 3:
                angle = 180 #La 16 conecta en direcciÃ³n arriba
                return angle
        else:
            print("Ningun caso detectado para corregir rotaciÃ³n pieza 16, revisar")
            angle = 0
            return angle
      
    
    if target_col + 1 < cols: #Si hay arreglo a la derecha y este tiene 1 en posiciÃ³n izquierda y no es pieza 16
        if grid[target_row, target_col + 1][1, 0] == 1 and not len(np.argwhere(grid[target_row, target_col + 1] == 1)) == 1:
            print("Inter conecta derecha")
            derecha = True #La inter conecta en direcciÃ³n derecha
        if grid[target_row, target_col + 1][0, 1] == 1 and grid[target_row, target_col + 1][1, 2] == 1 and grid[target_row, target_col + 1][2, 1] == 1:
            #Hay interseccion adyacente a la derecha
            inter_derecha = True
            
    if target_col - 1 >= 0: #Si hay arreglo a la izquierda y este tiene 1 en posiciÃ³n derecha y no es pieza 16
        if grid[target_row, target_col - 1][1, 2] == 1 and not len(np.argwhere(grid[target_row, target_col - 1] == 1)) == 1:
            print("Inter conecta izquierda")
            izquierda = True #La inter conecta en direcciÃ³n izquierda
        if grid[target_row, target_col - 1][0, 1] == 1 and grid[target_row, target_col - 1][1, 2] == 1 and grid[target_row, target_col - 1][2, 1] == 1:
            inter_izquierda = True

    if target_row + 1 < rows: #Si hay arreglo abajo y este tiene 1 en posiciÃ³n arriba y no es pieza 16
        if grid[target_row + 1, target_col][0, 1] == 1 and not len(np.argwhere([target_row + 1, target_col] == 1)) == 1:
            print("Inter conecta abajo")
            abajo = True #La inter conecta en direcciÃ³n abajo
        if grid[target_row + 1, target_col][0, 1] == 1 and grid[target_row + 1, target_col][1, 2] == 1 and grid[target_row + 1, target_col][2, 1] == 1:
            inter_abajo = True
            
    if target_row - 1 >= 0: #Si hay arreglo arriba y este tiene 1 en posiciÃ³n abajo y no es pieza 16
        if grid[target_row - 1, target_col][2, 1] == 1 and not len(np.argwhere([target_row - 1, target_col] == 1)) == 1:
            print("Inter conecta arriba")
            arriba = True #La inter conecta en direcciÃ³n arriba
            if len(np.argwhere(grid[target_row - 1, target_col] == 1)) == 1:
                arriba = False
                print("Se corrigiÃ³, arriba no conecta, pero esta condiciÃ³n no deberÃ­a ser necesaria, pues arriba ya se encuentra... Revisar")
        if grid[target_row - 1, target_col][0, 1] == 1 and grid[target_row - 1, target_col][1, 2] == 1 and grid[target_row - 1, target_col][2, 1] == 1:
            inter_arriba = True

    #Tratando de acomodar intersecciones adyacentes. Solo toma en consideraciÃ³n 1 interseccion adyacente de momento.
    if inter_abajo:
        print("interseccion detectada abajo adyacente a ", target_index)
        if derecha and arriba:
            angle = 0
        elif izquierda and arriba:
            angle = 180
        elif izquierda and derecha:
            angle = 270
                       
    if inter_arriba:
        print("interseccion detectada arriba adyacente a", target_index)
        if derecha and abajo:
            angle = 0
        elif izquierda and abajo:
            angle = 180
        elif izquierda and derecha:
            angle = 90
            
    if inter_derecha:
        print("interseccion detectada derecha adyacente a", target_index)
        if arriba and abajo:
            angle = 0
        elif arriba and izquierda:
            angle = 90
        elif abajo and izquierda:
            angle = 270
            
    if inter_izquierda:
        print("interseccion detectada izquierda adyacente a", target_index)
        if arriba and derecha:
            angle = 90
        elif arriba and abajo:
            angle = 180
        elif abajo and derecha:
            angle = 270

            
    if abajo and derecha and arriba:
        angle = 0
    elif derecha and arriba and izquierda:
        angle = 90
    elif arriba and izquierda and abajo:
       angle = 180
    elif derecha and izquierda and abajo:
       angle = 270
       
    #AHORA EL PROBLEMA ES QUE SI HAY DOS INTERSECCIONES JUNTAS QUE NO SE DEBEN JUNTAR, LO HACEN. Acomodar
    #Creo que se puede solucionar ejecutando esta funciÃ³n en el array reference a medida que se va generando cada loop, y no en el loop completo final que contiene todos los loops
    
    #print(f"direcciones: izquierda {izquierda}, derecha {derecha}, arriba {arriba}, abajo {abajo} ")
    print(angle)
    return angle

#Utilizando el camino seguido y las referencias de cada pieza, arma un arreglo de la pista colocando en cada pieza su referencia correspondiente. En la funciÃ³n "find_valid_rotations" se utiliza este arreglo para verificar cuÃ¡ntos grados se debe rotar la imÃ¡gen de la pieza intersecciÃ³n para que visualmente encaje con la pista. Los grados retornados por "find_valid_rotations" son utilizados en la funciÃ³n "rotate_image" para aplicar dicha rotaciÃ³n y colocar la pieza en la imagen completa de la pista.
def complete_inter_direction(rand_array, turns, sets):
    #Se crea diccionario de posicion de las piezas y los angulos a rotar su referencia
    inter_dir = {}
    for i in range(rand_array.shape[0]):
        for j in range(rand_array.shape[1]):
            inter_dir_update, inter_check = pre_inter_rotate_image((i,j), turns, rand_array[i, j])
                
            if inter_check:
                inter_dir.update(inter_dir_update)
    
    rows, cols = rand_array.shape
    array_references = np.zeros((rows,cols),dtype='object')
    for pos,ang in inter_dir.items():
        if ang == 0:
           k = 0
        elif ang == 90:
           k = 1
        elif ang == 180:
           k = 2
        elif ang == 270:
           k = 3
        else:
           k = 0
        #Se coloca en un arreglo de arreglos las referencias rotadas de cada pieza de manera ordenada
        array_references[pos[0]][pos[1]] = np.rot90(sets[rand_array[pos[0]][pos[1]]]["reference"], k)
        
    return array_references 

def pre_inter_rotate_image(direction, turns, piece): #Entra direccion de path, arreglo turns y numero pieza (i,j), turns, rand_array[i, j]
    
    angles_rand_array = {} #Diccionario que contendrÃ¡ la posiciÃ³n y la rotaciÃ³n de cada pieza. Se ejecuta este funcion antes que rotate_image para obtener con otra funciÃ³n los Ã¡ngulos correctos de las intersecciones en base a las referencias de las piezas.
    #Se define la direcciÃ³n, con ella se define el Ã¡ngulo de la pieza correspondiente
    for turn in turns:
        if turn[0] == (direction):
            correct_path = turn[1]
            break
        else:
            correct_path = "unknown"
            
    i, j = direction
    angle = 0
    if piece == 0:
        angle = 0
        return {(i,j): angle}, True
            
    if piece == 1 or piece == 10 or piece == 8 or piece == 12 or piece == 18: #En teorÃ­a, las Ãºnicas direcciones que tiene la pieza 1 son continue up, down, left and rigth
        if correct_path == "Continue up" or correct_path == "Continue down":
            angle = 0
        else:
            angle = 90
        return {(i,j): angle}, True
            
    elif piece == 7 or piece == 2 or piece == 3 or piece == 4 or piece == 6 or piece == 5 or piece == 14 or piece == 15 or piece == 17:
        if correct_path == "Turn from right to down" or correct_path == "Turn from up to left":
            angle = 270
        elif correct_path == "Turn from down to right" or correct_path == "Turn from left to up":
            angle = 90
        elif correct_path == "Turn from right to up" or correct_path == "Turn from down to left":
            angle = 180
        elif correct_path == "Turn from up to right" or correct_path == "Turn from left to down":
            angle = 0
        else:
            angle = 0
        return {(direction[0], direction[1]): angle}, True

    #Pieza una sola entrada una sola salida
    elif piece == 16:
        if correct_path == "Turn from unknown to right":
            angle = 270
        elif correct_path == "Turn from unknown to left":
            angle = 90
        elif correct_path == "Turn from unknown to up":
            angle = 0
        elif correct_path == "Turn from unknown to down":
            angle = 180
        elif contains_direction(correct_path, ["Turn from right"]):
            angle = 0
        elif contains_direction(correct_path, ["Turn from down"]):
            angle = 90
        elif contains_direction(correct_path, ["Turn from up"]):
            angle = 180
        elif contains_direction(correct_path, ["Turn from left"]):
            angle = 270       
        elif correct_path == "Continue up":
            angle = 0
        elif correct_path == "Continue down":
            angle = 180
        elif correct_path == "Continue left":
            angle = 270
        elif correct_path == "Continue right":
            angle = 90          
        else:
            angle = 0
        angle = 0
        return {(direction[0], direction[1]): angle}, True #Agregar sin rotar
    
    #Pieza interseccion 3 caminos
    elif piece == 13 or piece == 9 or piece == 11:
        #print("intersection")
        #print(correct_path)
        if contains_direction(correct_path, ["left", "right", "down"]):
            angle = 270
        elif contains_direction(correct_path, ["up", "right", "down"]):
            angle = 180
        elif contains_direction(correct_path, ["left", "right", "up"]):
            angle = 270
        elif contains_direction(correct_path, ["up", "down", "left"]):
            angle = 0
        elif contains_direction(correct_path, ["left", "down"]):
            angle = 90
        else:
            angle = 0
        #print(angle)
        angle = 0
        return {(direction[0], direction[1]): angle}, True #No agregar interseccion al diccionario, otra funciÃ³n se encarga de definir el Ã¡ngulo correcto, esta no lo hace de manera precisa
    return {(direction[0], direction[1]): angle}, True

#FunciÃ³n para rotar las imÃ¡genes de las piezas en la imagen final de la pista completa, en funciÃ³n de la pieza utilizada y direcciÃ³n del loop en cada posiciÃ³n (o coordenada) de la pista.
def rotate_image(image, direction, turns, piece, array_references): #Entra arreglo imagenes fuente, direccion de path, arreglo turns y numero pieza
    #Primero defino la direccion
    for turn in turns:
        if turn[0] == (direction):
            correct_path = turn[1]
            break
        else:
            correct_path = "unknown"
    mirror = False #Inicializo variable que define si se aplica espejo a imagen
    
    angle = 0
            
    if piece == 1 or piece == 10 or piece == 8 or piece == 12 or piece == 18: #En teorÃ­a, las Ãºnicas direcciones que tiene la pieza 1 son continue up, down, left and rigth
        if correct_path == "Continue up" or correct_path == "Continue down":
            angle = 0
        else:
            angle = 90
        if piece == 8 or piece == 12 or piece == 18:
            mirror = np.random.choice([True, False])
            #print("Mirror es: ", mirror)
    #Agregar posibilidad de cambio (mirror) en las piezas rectas, aleatoriamente
            
    elif piece == 7 or piece == 2 or piece == 3 or piece == 4 or piece == 6 or piece == 5 or piece == 14 or piece == 15 or piece == 17:
        if correct_path == "Turn from right to down" or correct_path == "Turn from up to left":
            angle = 270
        elif correct_path == "Turn from down to right" or correct_path == "Turn from left to up":
            angle = 90
        elif correct_path == "Turn from right to up" or correct_path == "Turn from down to left":
            angle = 180
        elif correct_path == "Turn from up to right" or correct_path == "Turn from left to down":
            angle = 0
        else:
            angle = 0
            
    #Pieza una sola entrada una sola salida
    elif piece == 16:
        angle = find_valid_rotations(array_references, direction)
        if angle == 0:
           k = 0
        elif angle == 90:
           k = 1
        elif angle == 180:
           k = 2
        elif angle == 270:
           k = 3
        else:
           k = 0
        '''
        if correct_path == "Turn from unknown to right":
            angle = 270
        elif correct_path == "Turn from unknown to left":
            angle = 90
        elif correct_path == "Turn from unknown to up":
            angle = 0
        elif correct_path == "Turn from unknown to down":
            angle = 180
        elif contains_direction(correct_path, ["Turn from right"]):
            angle = 0
        elif contains_direction(correct_path, ["Turn from down"]):
            angle = 90
        elif contains_direction(correct_path, ["Turn from up"]):
            angle = 180
        elif contains_direction(correct_path, ["Turn from left"]):
            angle = 270       
        elif correct_path == "Continue up":
            angle = 0
        elif correct_path == "Continue down":
            angle = 180
        elif correct_path == "Continue left":
            angle = 270
        elif correct_path == "Continue right":
            angle = 90          
        else:
            angle = 0        
    '''
    #Pieza interseccion 3 caminos
    elif piece == 13 or piece == 9 or piece == 11:
        angle = find_valid_rotations(array_references, direction)
        if angle == 0:
           k = 0
        elif angle == 90:
           k = 1
        elif angle == 180:
           k = 2
        elif angle == 270:
           k = 3
        else:
           k = 0
        #array_references[direction[0], direction[1]] = np.rot90(array_references[direction[0], direction[1]], k)  #Actualizamos array_references para volver a ejecutar esta funciÃ³n y corregir las intersecciones que no se pudieron corregir en la primera ejecuciÃ³n. Esto es una prueba
        #print(direction)
        #print(array_references)
          
    if mirror and angle == 0:
        return image[piece].rotate(angle, expand=True).transpose(Image.FLIP_LEFT_RIGHT), array_references
        #print("Pieza Vertical mirror")
    elif mirror and angle == 90:
        return image[piece].rotate(angle, expand=True).transpose(Image.FLIP_TOP_BOTTOM), array_references
        #print("Pieza horizontal mirror")
        
    return image[piece].rotate(angle, expand=True), array_references

#==================================
# FIN FUNCIONES, INICIO PROGRAMA
#==================================

#Ingreso de parÃ¡metros por parte del usuario

def generate_pista(difficulty = 3, dim_row = 6, dim_col = 6, input_randoms = 30, sets=[], images=[]):
    global stop_button
    '''
    try:
        difficulty = abs(int(input("Ingrese dificultad: ")))
        dim_row = abs(int(input("Ingrese cantidad de filas: ")))
        dim_col = abs(int(input("Ingrese cantidad de columnas: ")))
        input_randoms = abs(int(input("NÃºmero de Fichas con lÃ­neas: ")))
        if not difficulty:
            difficulty = 1
        if not dim_row:
            dim_row = 6
        if not dim_col:
            dim_col = 6
        if not input_randoms:
            input_randoms = 23
    except:
        difficulty = 1
        dim_row = 6
        dim_col = 6
        input_randoms = 23
    ''' 
    num_randoms = 0
    num_randoms2 = 0
    num_randoms3= 0
    num_randoms4 = 0
    #VerificaciÃ³n de parÃ¡metro de dificultad para la cantidad de piezas con lÃ­nea
    if difficulty == 2:
        to_add = input_randoms % 2
        num_randoms = int(math.ceil(input_randoms / 2)) + to_add - 1 #-1 por pieza inicial ya incluida
        if to_add == 0:
            num_randoms2 = int(math.ceil(input_randoms / 2)) + 1 + 1 # +1 no lo entiendo muy bien, pero el resultado siempre le falta 1 pieza, asi que con este +1 se ""soluciona""
        else:
            num_randoms2 = int(math.ceil(input_randoms / 2))
            
        print("to_add es: ", to_add)
        print("num_randoms es: ", num_randoms)
        print("num_randoms2 es: ", num_randoms2)
        print("el total es: ", num_randoms + num_randoms2)
        
    elif difficulty == 3:
        #n_inter = np.random.choice([2, 4, 6], p=[0.2, 0.5, 0.3]) #Se hace un poco mÃ¡s probable que haya mÃ¡s de 2 intersecciones [0.2, 0., 0.3]
        n_inter = np.random.choice([2, 4], p=[0.4, 0.6])
        print("Se intentarÃ¡n intersecciones: ", n_inter)
        
        if n_inter == 4:
            divide = 3
        elif n_inter == 6:
            divide = 4
        elif n_inter == 2:
            divide = 2
        to_add = input_randoms % divide
        num_randoms = int(math.ceil(input_randoms / divide)) - 1 #Lo puse a 4 intersecciones fijo por prueba
        if to_add == 0:
            num_randoms2 = int(math.ceil(input_randoms / divide)) + 1
            num_randoms3 = int(math.ceil(input_randoms / divide)) + 2
            num_randoms4 = int(math.ceil(input_randoms / divide)) + 3
        else:
            num_randoms2 = int(math.ceil(input_randoms / divide)) + 1
            num_randoms3 = int(math.ceil(input_randoms / divide)) + 2
            num_randoms4 = int(math.ceil(input_randoms / divide)) + 3
        print("to_add es: ", to_add)
        print("num_randoms es: ", num_randoms)
        print("num_randoms2 es: ", num_randoms2)
        print("num_randoms3 es: ", num_randoms3)
        print("num_randoms4 es: ", num_randoms4)
        print("el total es: ", num_randoms + num_randoms2+num_randoms3+num_randoms4)
    
    else:
        num_randoms = input_randoms - 1 #El -1 porque se agregÃ³ primera pieza de inicio en posiciÃ³n random. Modificar por el cambio en generate_closed_loop?
    
    
    #Generando el primer loop completo (Se crean mÃ¡s dependiendo de la dificultad y parÃ¡metros elegidos u obtenidos aleatoriamente)
    enable_experimental = np.random.choice([False, True], p=[1, 0]) #Habilita generacion experimental del loop que usa pocas lineas rectas, necesita mejoras. Solo ocurre el 5% de las veces esta generacion
    if enable_experimental:
        print("LOOP EXPERIMENTAL HABILITADO")
        rand_array, path, start_pos_grid, suma = create_initial_loop(4, dim_row, dim_col, num_randoms)
    else:
        rand_array, path, start_pos_grid, suma = create_initial_loop(difficulty, dim_row, dim_col, num_randoms)
        
    rand_add = np.random.choice([2, 3, 4])
    if rand_add == 2:
        num_randoms2 += suma
    if rand_add == 3:
        num_randoms3 += suma
    if rand_add == 4:
        num_randoms4 += suma
    print("Luego de create_initial_loop sum queda: ", suma)
    print("num_randoms: ",num_randoms - suma)
    print("num_randoms2: ", num_randoms2)
    print("num_randoms3: ", num_randoms3)
    print("num_randoms4: ", num_randoms4)
    print(f"Total: {num_randoms + num_randoms2 + num_randoms3 + num_randoms4 - suma}")
    
    if difficulty == 1:
        #VerificaciÃ³n y correcciÃ³n de pista basado en la dificultad, para la dificultad 1.
        print("")
        print(f"Verificando y corrigiendo curvas y rectas dificultad {difficulty}...")
        
        rand_array, saved_changes, verify_check = verify_difficulty(rand_array, difficulty, sets)
        print("")
        print("Pista con la corregida para la dificultad elegida: ")
        print(rand_array)
        print("Cambios realizados en las posiciones: ")
        print(saved_changes)
        
        if not verify_check:
            print("VerificaciÃ³n fallida, generando nueva pista")
            #Agregar esta parte
            
        turns = detect_path_segments(path)
        array_references = [] #En dificultad 1 no hace falta utilizar el arreglo de referencias
    
    if difficulty == 2:
        #Generando loops adicionales de intersecciÃ³n si los parÃ¡metros de dificultad asi lo especifican (dificultades de 2 en adelante)
        rand_array, path1, path2, path = create_intersection_loop(rand_array, difficulty, num_randoms2, path)
        if path1 == False:
            return False, False, False #Reiniciar generaciÃ³n entera
        
        #VerificaciÃ³n dificultad para lÃ­neas rectas y curvas
        rand_array, saved_changes, verify_check = verify_difficulty(rand_array, difficulty, sets)
        print("")
        print("Pista con la corregida para la dificultad elegida: ")
        print(rand_array)
        print("Cambios realizados en las posiciones: ")
        print(saved_changes)
        
        if not verify_check:
            print("VerificaciÃ³n fallida, generando nueva pista")
            #Agregar esta parte
    
        #DefiniciÃ³n de caminos independientes seguidos por cada loop para definir los caminos que conectan los puntos de interseccion
        turns = define_inter_path(difficulty, rand_array, [path1, path2], 0)
    
        #Define_inter_path no tiene relevancia en definiciÃ³n de direcciones para las intersecciones, se utiliza esta funciÃ³n en cambio. Este fue un cambio hecho durante la programaciÃ³n, cambiar a futuro la funciÃ³n "define_inter_path" de ser necesario, pues hace algunas cosas que no tienen efecto en nada, o su efecto es reemplazado por otro.   
        array_references = complete_inter_direction(rand_array, turns, sets)
        
        #Cambios en piezas interseccion se realizan despues de haber definido los caminos seguidos. Esto facilita al futuro en caso de agregar mÃ¡s piezas interseccion, no se tendrÃ­a que modificar el cÃ³digo anterior para considerar todas las piezas intersecciÃ³n, sino solo el nÃºmero ya definido que representa una interseccion (sea cual sea su pieza o forma) en los loops creados
    
        print(f"Verificando y corrigiendo intersecciones dificultad {difficulty}...")
        rand_array, saved_changes, verify_check = verify_difficulty_inter(rand_array, difficulty, sets)
        
    if difficulty == 3:
        #Generando loops adicionales de intersecciÃ³n si los parÃ¡metros de dificultad asi lo especifican (dificultades de 2 en adelante)
        if n_inter == 2:
            rand_array, path1, path2, path = create_intersection_loop(rand_array, difficulty, num_randoms2, path)
            if path1 == False:
                return False, False, False #Reiniciar generaciÃ³n entera
        
        if n_inter == 4: # 3 loops
            print("N_INTER ES: ", n_inter)
            rand_array, path1, path2, path3 = create_intersection_loop(rand_array, difficulty, num_randoms2, path)
            if path1 == False:
                return False, False, False #Reiniciar generaciÃ³n entera          
            rand_array, path4, path5, path = create_intersection_loop(rand_array, difficulty, num_randoms3, path3)
            if path4 == False:
                return False, False, False #Reiniciar generaciÃ³n entera
            #QuizÃ¡s se puedan "perfeccionar" las intersecciones si se acomodan sus Ã¡ngulos de una vez a medida que los loops se van creando. Tratar de modificar find_valid_rotations para no tener que modificar muchas cosas. O hacer que array_references se mantenga con las modificaciones hechas, pero esto lo probÃ© y perdÃ­ mucho tiempo, pensar mejor.
            
        if n_inter == 6: # 4 loops
            rand_array, path1, path2, path3 = create_intersection_loop(rand_array, difficulty, num_randoms2, path)
            if path1 == False:
                return False, False, False #Reiniciar generaciÃ³n entera
            rand_array, path4, path5, path6 = create_intersection_loop(rand_array, difficulty, num_randoms3, path3)
            if path4 == False:
                return False, False, False #Reiniciar generaciÃ³n entera
            rand_array, path7, path8, path = create_intersection_loop(rand_array, difficulty, num_randoms4, path6)
            if path7 == False:
                return False, False, False #Reiniciar generaciÃ³n entera
            
        #VerificaciÃ³n dificultad para lÃ­neas rectas y curvas
        rand_array, saved_changes, verify_check = verify_difficulty(rand_array, 3, sets) #Coloque el 2 para prueba. Modificar funcion para agarrar el 3
        print("")
        print("Pista con la corregida para la dificultad elegida: ")
        print(rand_array)
        print("Cambios realizados en las posiciones: ")
        print(saved_changes)
    
        if not verify_check:
            print("VerificaciÃ³n fallida, generando nueva pista")
            #Agregar esta parte
    
        #DefiniciÃ³n de caminos independientes seguidos por cada loop para definir los caminos que conectan los puntos de interseccion
        if n_inter == 2: # 2 loops
            turns = define_inter_path(difficulty, rand_array, [path1, path2], n_inter)
            
        if n_inter == 4: # 3 loops  
            turns = define_inter_path(difficulty, rand_array, [path1, path2, path4, path5], n_inter)
            
        if n_inter == 6: # 4 loops            
            turns = define_inter_path(difficulty, rand_array, [path1, path2, path4, path5, path7, path8], n_inter)
        
        #Define_inter_path no tiene relevancia en definiciÃ³n de direcciones para las intersecciones, se utiliza esta funciÃ³n en cambio. Este fue un cambio hecho durante la programaciÃ³n, cambiar a futuro la funciÃ³n "define_inter_path" de ser necesario, pues hace algunas cosas que no tienen efecto en nada, o su efecto es reemplazado por otro.
        array_references = complete_inter_direction(rand_array, turns, sets)
        
        print(f"Verificando y corrigiendo intersecciones dificultad {difficulty}...")
        rand_array, saved_changes, verify_check = verify_difficulty_inter(rand_array, 3, sets) #Coloque el 2 para prueba. Modificar funcion para agarrar el 3
        print(rand_array)
    
    
    #Finalmente se inicia el proceso de creaciÃ³n de imagen de la pista generada
    print("\nEl camino seguido por los loops generados es: ")
    for turn in turns:
        print(f"At {turn[0]}, {turn[1]}")
        
    
    
    
    width = 128
    height = 128
    
    #for i,img in enumerate(images):
    #    images[i] = img.resize((width,height))
    
    
    #Crea canvas para imagen de la pista completa
    cell_size = images[1].size[0]  #Todas las imagenes deben ser del mismo tamaÃ±o
    print(f"\nCreando Canvas para imagen {dim_row}x{dim_col}...")
    canvas = Image.new('RGB', (dim_col * cell_size, dim_row * cell_size), color='white')
    
    #Diccionario de piezas
    dict_pieces = {}
    
    #Generado con ayuda de IA. Con modificaciones
    # Iterate over the array and place the images
    for i in range(rand_array.shape[0]):
        for j in range(rand_array.shape[1]):
            if ((i,j) in path) and (rand_array[i, j] != 0): #Si posiciÃ³n se encuentra en arreglo de path y pieza no es vacÃ­o(doble comprobaciÃ³n pero una sobra)
                rotated_image, array_references = rotate_image(images, (i,j), turns, rand_array[i, j], array_references)
                
                if not rand_array[i, j] in dict_pieces:
                    dict_pieces[rand_array[i, j]] = 0
                dict_pieces[rand_array[i, j]] = dict_pieces.get(rand_array[i, j]) + 1
            #elif rand_array[i, j] == 7:
                # Place the "L" shape
            #    direction = directions_array[i, j]
            #    rotated_image = rotate_image(images[7], direction)
            else:
                # Place a blank image
                rotated_image = images[0]
                if not rand_array[i, j] in dict_pieces:
                    dict_pieces[rand_array[i, j]] = 0
                dict_pieces[rand_array[i, j]] = dict_pieces.get(rand_array[i, j]) + 1    
            
            
            # Calculate the position to paste the image
            x = j * cell_size
            y = i * cell_size
            canvas.paste(rotated_image, (x, y))
    
    #Muestra info de la pista
    print("")
    print("Reporte de piezas: \n")
    for key,value in dict_pieces.items():
        print(f"Ficha {key} : {value}")
    print("")
    print(f"Dimensiones: {dim_row * 35} x {dim_col * 35} cm")
    print("")
    
    #canvas.show()
    
    return canvas, dict_pieces, start_pos_grid

#Generar pista (algoritmo completo) con re-intentos hasta intento exitoso
def generate_pista_retry(difficulty, dim_row, dim_col, input_randoms, sets, images):
    global stop_button
    start_pos = False
    cont_try = 0
    try:
        while not start_pos:
            canvas, dict_pieces, start_pos = generate_pista(difficulty, dim_row, dim_col, input_randoms, sets, images)
            cont_try += 1
            print("REINTENTO ",cont_try)

            if stop_button:
                print("DETENIDO POR BOTON EN GUI")
                return None, None, None
    except Exception as e:
        print("PROCESO DETENIDO POR ERROR O NO:")
        print(e)
        print(traceback.format_exc())
        
    return canvas, dict_pieces, start_pos

#print(input("Presione cualquier tecla para continuar... (Esto podrÃ­a cerrar la consola)"))
        
"""
images_final = []
for i,pieza in enumerate(rand_array.transpose().flatten()): #El transpose es debido a la forma en que se imprime imagen
    images_final.append(images[pieza])

x_pos = [i * width for i in range(isqrt(n_images))]
y_pos = [i * height for i in range(isqrt(n_images))]
positions = list(product(x_pos, y_pos))
#Original es positions = list(product(x_pos, y_pos))

a = Image.new('LA', (width * isqrt(n_images), height * isqrt(n_images)))
for i, img in enumerate(images_final):
    a.paste(img, positions[i])

a.show()
"""

