import sys
import os
import io

# Set encoding to UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')

print("Starting import test...")
try:
    print("Trying to import CorrectionModule...")
    from thulac.correction.correction import CorrectionModule
    print("Import successful!")
    print("CorrectionModule found in:", os.path.abspath(thulac.correction.correction.__file__))
    
except ImportError as e:
    print(f"ImportError: {e}")
    import traceback
    traceback.print_exc()

print("Test completed.")
