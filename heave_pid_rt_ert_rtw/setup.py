from setuptools import setup, Extension
import os
import pybind11

# ===== MATLAB ROOT (Linux) =====
MATLAB_ROOT = "/usr/local/MATLAB/R2025b"

include_dirs = [
    pybind11.get_include(),
    ".",  # heave_pid_rt_ert_rtw root
    os.path.join(MATLAB_ROOT, "simulink", "include"),
    os.path.join(MATLAB_ROOT, "rtw", "c", "src"),
    os.path.join(MATLAB_ROOT, "rtw", "c", "src", "sim"),
]

# ===== GCC FLAGS (Linux) =====
extra_compile_args = [
    "-std=c++17",
    "-O2",
]

ext_modules = [
    Extension(
        name="heave_pid_rt_py",
        sources=[
            "wrapper.cpp",
            "heave_pid_rt.cpp",
        ],
        include_dirs=include_dirs,
        language="c++",
        extra_compile_args=extra_compile_args,
    )
]

setup(
    name="heave_pid_rt_py",
    version="1.0.0",
    ext_modules=ext_modules,
)

