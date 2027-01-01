"""The matrices are small. One thread is faster than many, above all on a busy computer."""
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
