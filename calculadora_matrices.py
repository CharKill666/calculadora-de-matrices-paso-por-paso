import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np

git add .
git commit -m "Primera versión: calculadora de matrices con pasos detallados"

 # tkinter as tk: proporciona los elementos básicos de la interfaz gráfica
 # rom tkinter import ttk: widgets más modernos y estilizados 
 # from tkinter import messagebox: ventanas emergentes para mostrar mensajes de error o información.
 # import numpy as np: biblioteca para cálculos numéricos eficientes y manejo de matrices.
 #__init__(self, root): el constructor se ejecuta al crear una instancia de la clase. Recibe root, que es la ventana principal (objeto tk.Tk()).
 # self.root = root: guarda la referencia a la ventana principal para usarla en toda la clase.
 # self.root.title(...): establece el título de la ventana.
 # self.root.geometry("1000x800"): tamaño de la ventana
 # elf.root.configure(bg='#f0f0f0'): color de fondo de la ventana

class MatrixCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora de Matrices - Álgebra Lineal (con pasos)")
        self.root.geometry("1000x800")
        self.root.configure(bg='#f0f0f0')
        
        # Variables para dimensiones
        self.rows_a = tk.IntVar(value=2)
        self.cols_a = tk.IntVar(value=2)
        self.rows_b = tk.IntVar(value=2)
        self.cols_b = tk.IntVar(value=2)
        
        # Contenedores de entradas
        self.entries_a = []
        self.entries_b = []
        
        # Matriz actual para entrada numérica
        self.current_matrix = "A"
        self.current_row = 0
        self.current_col = 0
        
        self.create_widgets()
        self.update_matrix_display("A")
        self.update_matrix_display("B")
        
        # Atajos de teclado
        self.root.bind('<Return>', lambda e: self.calculate_current())
        self.root.bind('<KP_Enter>', lambda e: self.calculate_current())
        
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Panel izquierdo: matrices
        left_frame = tk.Frame(main_frame, bg='#f0f0f0')
        left_frame.pack(side='left', fill='both', expand=True)
        
        # Matriz A
        self.create_matrix_panel(left_frame, "A", 0)
        # Matriz B
        self.create_matrix_panel(left_frame, "B", 1)
        
        # Panel derecho: operaciones y resultados
        right_frame = tk.Frame(main_frame, bg='#e0e0e0', relief='ridge', bd=2)
        right_frame.pack(side='right', fill='both', expand=True, padx=10)
        
        # Área de resultados con scrollbar
        tk.Label(right_frame, text="RESULTADOS Y PROCEDIMIENTO", font=('Arial', 14, 'bold'), bg='#e0e0e0').pack(pady=5)
        text_frame = tk.Frame(right_frame, bg='#e0e0e0')
        text_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.result_text = tk.Text(text_frame, wrap=tk.WORD, font=('Courier', 10), height=20, width=50)
        scrollbar = tk.Scrollbar(text_frame, command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        self.result_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Botones de operaciones
        ops_frame = tk.Frame(right_frame, bg='#e0e0e0')
        ops_frame.pack(fill='x', pady=10)
        
        operations = [
            ("Determinante A", self.det_a),
            ("Inversa A", self.inv_a),
            ("Transpuesta A", self.trans_a),
            ("A + B", self.add_mat),
            ("A - B", self.sub_mat),
            ("A × B", self.mul_mat),
            ("Resolver A·X=B", self.solve_system),
            ("Limpiar", self.clear_result)
        ]
        
        for i, (text, cmd) in enumerate(operations):
            btn = tk.Button(ops_frame, text=text, command=cmd, width=14, bg='#4CAF50', fg='white', font=('Arial', 9, 'bold'))
            btn.grid(row=i//2, column=i%2, padx=5, pady=5, sticky='ew')
        
        # Teclado numérico virtual
        self.create_numpad(right_frame)
    
    def create_matrix_panel(self, parent, name, row):
        frame = tk.LabelFrame(parent, text=f"Matriz {name}", bg='#f0f0f0', font=('Arial', 12, 'bold'))
        frame.pack(fill='both', expand=True, pady=5)
        
        # Controles de dimensión
        dim_frame = tk.Frame(frame, bg='#f0f0f0')
        dim_frame.pack(fill='x', padx=5, pady=5)
        
        tk.Label(dim_frame, text="Filas:", bg='#f0f0f0').pack(side='left', padx=2)
        rows_var = self.rows_a if name == "A" else self.rows_b
        rows_spin = tk.Spinbox(dim_frame, from_=1, to=6, textvariable=rows_var, width=3, command=lambda: self.update_matrix_display(name))
        rows_spin.pack(side='left', padx=2)
        
        tk.Label(dim_frame, text="Columnas:", bg='#f0f0f0').pack(side='left', padx=2)
        cols_var = self.cols_a if name == "A" else self.cols_b
        cols_spin = tk.Spinbox(dim_frame, from_=1, to=6, textvariable=cols_var, width=3, command=lambda: self.update_matrix_display(name))
        cols_spin.pack(side='left', padx=2)
        
        tk.Button(dim_frame, text="Ceros", command=lambda: self.reset_matrix(name), bg='#ff9800').pack(side='left', padx=5)
        
        # Frame para la cuadrícula de la matriz
        grid_frame = tk.Frame(frame, bg='#f0f0f0')
        grid_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        if name == "A":
            self.grid_frame_a = grid_frame
        else:
            self.grid_frame_b = grid_frame
    
    def update_matrix_display(self, name):
        """Actualiza la cuadrícula de la matriz según las dimensiones actuales"""
        if name == "A":
            rows = self.rows_a.get()
            cols = self.cols_a.get()
            frame = self.grid_frame_a
        else:
            rows = self.rows_b.get()
            cols = self.cols_b.get()
            frame = self.grid_frame_b
        
        # Limpiar frame
        for widget in frame.winfo_children():
            widget.destroy()
        
        # Crear nuevas entradas
        entries = []
        for i in range(rows):
            row_entries = []
            for j in range(cols):
                entry = tk.Entry(frame, width=6, font=('Arial', 12), justify='center', bg='white')
                entry.grid(row=i, column=j, padx=2, pady=2)
                entry.insert(0, "0")
                entry.bind('<Button-1>', lambda e, mat=name, r=i, c=j: self.select_cell(mat, r, c))
                entry.bind('<FocusIn>', lambda e, mat=name, r=i, c=j: self.select_cell(mat, r, c))
                entry.bind('<Up>', lambda e, mat=name, r=i, c=j: self.move_focus(mat, r-1, c))
                entry.bind('<Down>', lambda e, mat=name, r=i, c=j: self.move_focus(mat, r+1, c))
                entry.bind('<Left>', lambda e, mat=name, r=i, c=j: self.move_focus(mat, r, c-1))
                entry.bind('<Right>', lambda e, mat=name, r=i, c=j: self.move_focus(mat, r, c+1))
                row_entries.append(entry)
            entries.append(row_entries)
        
        if name == "A":
            self.entries_a = entries
        else:
            self.entries_b = entries
    
    def select_cell(self, mat, row, col):
        self.current_matrix = mat
        self.current_row = row
        self.current_col = col
        if mat == "A":
            entry = self.entries_a[row][col]
        else:
            entry = self.entries_b[row][col]
        entry.focus_set()
    
    def move_focus(self, mat, row, col):
        if mat == "A":
            rows = len(self.entries_a)
            cols = len(self.entries_a[0]) if rows > 0 else 0
        else:
            rows = len(self.entries_b)
            cols = len(self.entries_b[0]) if rows > 0 else 0
        if 0 <= row < rows and 0 <= col < cols:
            self.select_cell(mat, row, col)
    
    def create_numpad(self, parent):
        pad_frame = tk.LabelFrame(parent, text="Teclado Numérico", bg='#e0e0e0', font=('Arial', 10, 'bold'))
        pad_frame.pack(fill='x', pady=10)
        
        buttons = [
            '7', '8', '9', '/',
            '4', '5', '6', '*',
            '1', '2', '3', '-',
            '0', '.', 'C', '+'
        ]
        
        def on_click(val):
            if self.current_matrix is None:
                messagebox.showinfo("Info", "Primero haz clic en una celda de matriz")
                return
            if val == 'C':
                self.clear_current_cell()
            else:
                self.append_to_current_cell(val)
        
        row, col = 0, 0
        for btn_text in buttons:
            btn = tk.Button(pad_frame, text=btn_text, width=5, height=2,
                           command=lambda v=btn_text: on_click(v), bg='#dddddd')
            btn.grid(row=row, column=col, padx=2, pady=2)
            col += 1
            if col > 3:
                col = 0
                row += 1
        
        enter_btn = tk.Button(pad_frame, text="ENTER", width=10, height=2,
                              command=self.calculate_current, bg='#4CAF50', fg='white')
        enter_btn.grid(row=row, column=0, columnspan=2, padx=2, pady=2)
        
        switch_btn = tk.Button(pad_frame, text="← →", width=5, height=2,
                               command=self.switch_matrix, bg='#2196F3', fg='white')
        switch_btn.grid(row=row, column=2, padx=2, pady=2)
    
    def append_to_current_cell(self, value):
        if self.current_matrix == "A":
            entry = self.entries_a[self.current_row][self.current_col]
        else:
            entry = self.entries_b[self.current_row][self.current_col]
        current = entry.get()
        if value == '.' and '.' in current:
            return
        entry.delete(0, tk.END)
        entry.insert(0, current + value)
    
    def clear_current_cell(self):
        if self.current_matrix == "A":
            entry = self.entries_a[self.current_row][self.current_col]
        else:
            entry = self.entries_b[self.current_row][self.current_col]
        entry.delete(0, tk.END)
        entry.insert(0, "0")
    
    def switch_matrix(self):
        if self.current_matrix == "A":
            self.current_matrix = "B"
            messagebox.showinfo("Matriz activa", "Ahora escribiendo en Matriz B")
        else:
            self.current_matrix = "A"
            messagebox.showinfo("Matriz activa", "Ahora escribiendo en Matriz A")
    
    def reset_matrix(self, name):
        if name == "A":
            entries = self.entries_a
        else:
            entries = self.entries_b
        for i, row in enumerate(entries):
            for j, entry in enumerate(row):
                entry.delete(0, tk.END)
                entry.insert(0, "0")
    
    def get_matrix(self, name):
        if name == "A":
            entries = self.entries_a
            rows = self.rows_a.get()
            cols = self.cols_a.get()
        else:
            entries = self.entries_b
            rows = self.rows_b.get()
            cols = self.cols_b.get()
        try:
            mat = np.zeros((rows, cols))
            for i in range(rows):
                for j in range(cols):
                    val = entries[i][j].get().strip()
                    if val == "":
                        val = "0"
                    mat[i, j] = float(val)
            return mat
        except ValueError as e:
            messagebox.showerror("Error", f"Valor no numérico en matriz {name}: {e}")
            return None
    
    def show_result(self, text):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, text)
    
    def clear_result(self):
        self.result_text.delete(1.0, tk.END)
    
    def calculate_current(self):
        self.det_a()   # por defecto determinante
    
    # ------------------------------------------------------------
    # OPERACIONES CON EXPLICACIÓN PASO A PASO
    # ------------------------------------------------------------
    def det_a(self):
        A = self.get_matrix("A")
        if A is None: return
        if A.shape[0] != A.shape[1]:
            self.show_result("Error: El determinante solo se define para matrices cuadradas.")
            return
        explicacion = self.determinante_con_pasos(A)
        self.show_result(explicacion)
    
    def determinante_con_pasos(self, M, nombre="A"):
        """Devuelve un string con el cálculo paso a paso del determinante."""
        n = M.shape[0]
        texto = f"CÁLCULO DEL DETERMINANTE DE {nombre}\n"
        texto += f"Matriz:\n{self.matriz_a_str(M)}\n\n"
        
        if n == 1:
            texto += f"|{nombre}| = {M[0,0]}\n"
            return texto
        
        if n == 2:
            a, b = M[0,0], M[0,1]
            c, d = M[1,0], M[1,1]
            texto += f"Para matriz 2x2: det = a·d - b·c\n"
            texto += f"det = ({a})·({d}) - ({b})·({c})\n"
            texto += f"det = {a*d} - {b*c} = {a*d - b*c}\n"
            return texto
        
        # n >= 3: expansión por cofactores sobre primera fila
        texto += f"Expansión por cofactores sobre la primera fila:\n"
        texto += "det = Σ_{j=1}^{n} (-1)^(1+j) * a1j * det(M1j)\n\n"
        det = 0
        for j in range(n):
            signo = (-1)**j
            cofactor = M[0,j]
            menor = np.delete(np.delete(M, 0, 0), j, 1)
            texto += f"Para j={j+1}:  (-1)^(1+{j+1}) = {signo:+}, "
            texto += f"elemento a₁ⱼ = {cofactor}\n"
            texto += f"Menor M₁ⱼ (eliminar fila1, col{j+1}):\n{self.matriz_a_str(menor)}\n"
            det_menor = np.linalg.det(menor)  # usamos numpy para eficiencia, pero se podría mostrar recursivo
            texto += f"det(M₁ⱼ) = {det_menor}\n"
            termino = signo * cofactor * det_menor
            texto += f"Término = {signo} * {cofactor} * {det_menor} = {termino}\n\n"
            det += termino
        texto += f"Resultado final: det({nombre}) = {det}\n"
        return texto
    
    def inv_a(self):
        A = self.get_matrix("A")
        if A is None: return
        if A.shape[0] != A.shape[1]:
            self.show_result("Error: La inversa solo para matrices cuadradas.")
            return
        n = A.shape[0]
        explicacion = f"CÁLCULO DE LA INVERSA DE A (método de la adjunta)\n"
        explicacion += f"Matriz A:\n{self.matriz_a_str(A)}\n\n"
        
        # 1. Determinante
        detA = np.linalg.det(A)
        explicacion += f"1. Determinante de A:\n{self.determinante_con_pasos(A, 'A')}\n"
        explicacion += f"det(A) = {detA}\n"
        if abs(detA) < 1e-10:
            explicacion += "El determinante es cero → la matriz es singular, no tiene inversa.\n"
            self.show_result(explicacion)
            return
        explicacion += f"Como det(A) ≠ 0, la inversa existe.\n\n"
        
        # 2. Matriz de cofactores
        explicacion += "2. Matriz de cofactores C, donde Cij = (-1)^(i+j) * det(Menor_ij)\n"
        cof = np.zeros((n,n))
        for i in range(n):
            for j in range(n):
                menor = np.delete(np.delete(A, i, 0), j, 1)
                det_menor = np.linalg.det(menor)
                signo = (-1)**(i+j)
                cof[i,j] = signo * det_menor
                explicacion += f"C[{i+1},{j+1}] = (-1)^{i+j} * det(menor sin fila{i+1} col{j+1}) = {signo} * {det_menor} = {cof[i,j]}\n"
        explicacion += f"\nMatriz de cofactores C:\n{self.matriz_a_str(cof)}\n\n"
        
        # 3. Adjunta (transpuesta de C)
        adj = cof.T
        explicacion += f"3. Matriz adjunta = transpuesta de C:\n{self.matriz_a_str(adj)}\n\n"
        
        # 4. Inversa = (1/det) * adj
        invA = adj / detA
        explicacion += f"4. Inversa = (1/det(A)) * adj(A) = (1/{detA}) * adj(A)\n"
        explicacion += f"A⁻¹ =\n{self.matriz_a_str(invA)}\n"
        self.show_result(explicacion)
    
    def trans_a(self):
        A = self.get_matrix("A")
        if A is None: return
        AT = A.T
        explicacion = f"TRANSPUESTA DE A\n"
        explicacion += f"A original:\n{self.matriz_a_str(A)}\n"
        explicacion += f"La transpuesta se obtiene intercambiando filas por columnas:\n"
        explicacion += f"Aᵀ =\n{self.matriz_a_str(AT)}\n"
        self.show_result(explicacion)
    
    def add_mat(self):
        A = self.get_matrix("A")
        B = self.get_matrix("B")
        if A is None or B is None: return
        if A.shape != B.shape:
            self.show_result(f"Error: Dimensiones diferentes A{A.shape} vs B{B.shape}")
            return
        C = A + B
        explicacion = f"SUMA DE MATRICES A + B\n"
        explicacion += f"A =\n{self.matriz_a_str(A)}\n"
        explicacion += f"B =\n{self.matriz_a_str(B)}\n"
        explicacion += f"La suma se realiza elemento a elemento:\n"
        for i in range(A.shape[0]):
            for j in range(A.shape[1]):
                explicacion += f"C[{i+1},{j+1}] = {A[i,j]} + {B[i,j]} = {C[i,j]}\n"
        explicacion += f"\nResultado:\n{self.matriz_a_str(C)}\n"
        self.show_result(explicacion)
    
    def sub_mat(self):
        A = self.get_matrix("A")
        B = self.get_matrix("B")
        if A is None or B is None: return
        if A.shape != B.shape:
            self.show_result(f"Error: Dimensiones diferentes A{A.shape} vs B{B.shape}")
            return
        C = A - B
        explicacion = f"RESTA DE MATRICES A - B\n"
        explicacion += f"A =\n{self.matriz_a_str(A)}\n"
        explicacion += f"B =\n{self.matriz_a_str(B)}\n"
        explicacion += f"La resta se realiza elemento a elemento:\n"
        for i in range(A.shape[0]):
            for j in range(A.shape[1]):
                explicacion += f"C[{i+1},{j+1}] = {A[i,j]} - {B[i,j]} = {C[i,j]}\n"
        explicacion += f"\nResultado:\n{self.matriz_a_str(C)}\n"
        self.show_result(explicacion)
    
    def mul_mat(self):
        A = self.get_matrix("A")
        B = self.get_matrix("B")
        if A is None or B is None: return
        if A.shape[1] != B.shape[0]:
            self.show_result(f"Error: Columnas de A ({A.shape[1]}) ≠ Filas de B ({B.shape[0]})")
            return
        C = np.dot(A, B)
        explicacion = f"MULTIPLICACIÓN DE MATRICES A · B\n"
        explicacion += f"A (dim {A.shape[0]}x{A.shape[1]}):\n{self.matriz_a_str(A)}\n"
        explicacion += f"B (dim {B.shape[0]}x{B.shape[1]}):\n{self.matriz_a_str(B)}\n"
        explicacion += f"El elemento C[i,j] se obtiene como fila i de A por columna j de B.\n\n"
        for i in range(C.shape[0]):
            for j in range(C.shape[1]):
                productos = []
                suma = 0
                for k in range(A.shape[1]):
                    prod = A[i,k] * B[k,j]
                    productos.append(f"{A[i,k]}·{B[k,j]}={prod}")
                    suma += prod
                explicacion += f"C[{i+1},{j+1}] = " + " + ".join(productos) + f" = {suma}\n"
        explicacion += f"\nResultado:\n{self.matriz_a_str(C)}\n"
        self.show_result(explicacion)
    
    def solve_system(self):
        A = self.get_matrix("A")
        B = self.get_matrix("B")
        if A is None or B is None: return
        if A.shape[0] != A.shape[1]:
            self.show_result("Error: La matriz A debe ser cuadrada.")
            return
        if B.shape[1] != 1:
            self.show_result("Error: B debe ser una matriz columna (n×1).\nEn la pestaña B, define 1 columna.")
            return
        try:
            # Mostrar eliminación gaussiana paso a paso
            explicacion = self.gauss_con_pasos(A, B)
            self.show_result(explicacion)
        except np.linalg.LinAlgError:
            self.show_result("Error: El sistema no tiene solución única (matriz singular).")
    
    def gauss_con_pasos(self, A, b):
        """Resuelve A·X = b mostrando eliminación gaussiana paso a paso."""
        n = A.shape[0]
        # Matriz aumentada
        aug = np.hstack((A.astype(float), b.astype(float)))
        explicacion = f"RESOLUCIÓN DEL SISTEMA LINEAL A·X = B\n"
        explicacion += f"Matriz de coeficientes A:\n{self.matriz_a_str(A)}\n"
        explicacion += f"Vector columna B:\n{self.matriz_a_str(b)}\n"
        explicacion += f"Matriz aumentada (A|B):\n{self.matriz_a_str(aug)}\n\n"
        
        # Eliminación hacia adelante
        for i in range(n):
            # Pivoteo parcial
            max_row = np.argmax(np.abs(aug[i:, i])) + i
            if aug[max_row, i] == 0:
                raise np.linalg.LinAlgError("Matriz singular")
            if max_row != i:
                aug[[i, max_row]] = aug[[max_row, i]]
                explicacion += f"Intercambio fila {i+1} con fila {max_row+1}:\n{self.matriz_a_str(aug)}\n"
            
            # Normalizar fila pivote
            pivot = aug[i, i]
            if pivot != 1:
                aug[i] = aug[i] / pivot
                explicacion += f"Dividir fila {i+1} por {pivot} (pivote):\n{self.matriz_a_str(aug)}\n"
            
            # Eliminar columna i en filas inferiores
            for k in range(i+1, n):
                factor = aug[k, i]
                if factor != 0:
                    aug[k] = aug[k] - factor * aug[i]
                    explicacion += f"Fila {k+1} ← Fila {k+1} - ({factor})·Fila {i+1}:\n{self.matriz_a_str(aug)}\n"
        
        # Sustitución regresiva
        X = np.zeros((n,1))
        for i in range(n-1, -1, -1):
            X[i] = aug[i, n] - np.dot(aug[i, i+1:n], X[i+1:])
        
        explicacion += f"\nSustitución regresiva:\n"
        for i in range(n):
            explicacion += f"x{i+1} = {X[i,0]:.6f}\n"
        explicacion += f"\nSolución final:\n{self.matriz_a_str(X)}\n"
        return explicacion
    
    def matriz_a_str(self, M):
        """Convierte una matriz numpy a string con formato legible."""
        return np.array_str(M, precision=4, suppress_small=True)
    
if __name__ == "__main__":
    root = tk.Tk()
    app = MatrixCalculator(root)
    root.mainloop()