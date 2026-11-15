"""Make the bundled Qt DLL directory win over any DLLs on PATH."""
import os
import sys

if getattr(sys, 'frozen', False):
    bundle = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    dll_dirs = [bundle, os.path.join(bundle, 'PySide6'), os.path.join(bundle, 'shiboken6')]
    if hasattr(os, 'add_dll_directory'):
        for directory in dll_dirs:
            if os.path.isdir(directory):
                os.add_dll_directory(directory)
    os.environ['PATH'] = os.pathsep.join(dll_dirs) + os.pathsep + os.environ.get('PATH', '')
