import sys
import os
import io

# Set encoding to UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')

print("Starting test...")
try:
    print("Trying to import CorrectionModule...")
    from thulac.correction.correction import CorrectionModule
    print("Import successful!")
    
    print("Trying to create CorrectionModule instance...")
    cm = CorrectionModule(config_path=None)
    print("Instance created successfully!")
    
    print("Trying to enable correction...")
    cm.enable_correction()
    print("Correction enabled successfully!")
    
    print("Testing with tokens: ['我', '爱', '北京', '天', '安门']")
    corrected, _ = cm.correct_tokenized_text(['我', '爱', '北京', '天', '安门'])
    print(f"Result: {corrected}")
    
except Exception as e:
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {e}")
    import traceback
    print("Traceback:")
    traceback.print_exc()

print("Test completed.")
