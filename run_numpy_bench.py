# run_numpy_bench.py
import os
import time
import csv
import numpy as np
from joblib import Parallel, delayed

# --- Evitar paralelismo anidado de BLAS (muy importante) ---
# (Si usas MKL/OpenBLAS, fuerzan monohilo. Haz esto ANTES de importar numpy/scipy que usen BLAS.)
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

# Si tienes threadpoolctl instalado, esto asegura aún más el monohilo de BLAS:
try:
    from threadpoolctl import threadpool_limits
    THREADPOOLCTL_OK = True
except Exception:
    THREADPOOLCTL_OK = False

# ------------------ Parámetros del benchmark ------------------
N = 4096                     # tamaño de matriz
THREADS_TO_TEST = list(range(1, 9))  # 1..8
CSV_OUT = "results_numpy.csv"

# ------------------ Datos de entrada ------------------
A = np.ones((N, N), dtype=np.float64)
B = np.ones((N, N), dtype=np.float64)

def compute_row(i):
    # calcula la fila i-ésima de C: A[i,:] @ B
    return np.dot(A[i, :], B)

def run_once(n_jobs: int):
    """
    Ejecuta el kernel con n_jobs y devuelve (time_seconds, gflops, c00)
    """
    # Fuerza BLAS monohilo dentro del bloque de cómputo (si está disponible)
    ctx = threadpool_limits(limits=1) if THREADPOOLCTL_OK else None
    try:
        start = time.perf_counter()
        # Ejecuta por filas. Usamos prefer="threads" para evitar coste de procesos.
        C_rows = Parallel(n_jobs=n_jobs, prefer="threads")(
            delayed(compute_row)(i) for i in range(N)
        )
        C = np.vstack(C_rows)
        end = time.perf_counter()
    finally:
        if ctx is not None:
            ctx.unregister()

    elapsed = end - start
    gflops = (2 * (N ** 3)) / 1e9 / elapsed
    c00 = float(C[0, 0])
    return elapsed, gflops, c00

def main():
    print(f"Benchmark NumPy+joblib | N={N} | pruebas p={THREADS_TO_TEST}")
    # CSV header
    with open(CSV_OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["p", "time_s", "gflops", "c00"])

        for p in THREADS_TO_TEST:
            print(f"\n=== n_jobs={p} ===")
            t, g, c00 = run_once(p)
            print(f"Tiempo: {t:.4f} segundos")
            print(f"Rendimiento: {g:.4f} GFLOPs")
            print(f"C[0,0] = {c00}")
            w.writerow([p, f"{t:.6f}", f"{g:.6f}", f"{c00:.0f}"])

    print(f"\nResultados guardados en: {CSV_OUT}")
    print("Columnas: p,time_s,gflops,c00")

if __name__ == "__main__":
    main()
