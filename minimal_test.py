import sys
import os
import io
# Set default encoding to UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')

print("Testing basic imports...")
try:
    from thulac.correction.correction import CorrectionModule
    print("Successfully imported CorrectionModule")
    
    correction_module = CorrectionModule(config_path=None)
    print("Successfully initialized CorrectionModule")
    
    correction_module.enable_correction()
    print("Successfully enabled correction")
    
    test_tokens = ['我', '爱', '北京', '天', '安门']
    corrected_tokens, corrections = correction_module.correct_tokenized_text(test_tokens)
    print(f"Corrected tokens: {corrected_tokens}")
    print(f"Corrections: {corrections}")
    
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
