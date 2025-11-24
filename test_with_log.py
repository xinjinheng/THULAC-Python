import sys
import os
import io
import logging

# Set up logging to file
logging.basicConfig(
    filename='test_log.txt',
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("Testing basic imports...")
try:
    sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')
    logging.info("Path added")
    
    from thulac.correction.correction import CorrectionModule
    logging.info("Successfully imported CorrectionModule")
    print("Successfully imported CorrectionModule")
    
    correction_module = CorrectionModule(config_path=None)
    logging.info("Successfully initialized CorrectionModule")
    print("Successfully initialized CorrectionModule")
    
    correction_module.enable_correction()
    logging.info("Successfully enabled correction")
    print("Successfully enabled correction")
    
    test_tokens = ['我', '爱', '北京', '天', '安门']
    logging.info(f"Testing with tokens: {test_tokens}")
    
    corrected_tokens, corrections = correction_module.correct_tokenized_text(test_tokens)
    logging.info(f"Corrected tokens: {corrected_tokens}")
    logging.info(f"Corrections: {corrections}")
    
    print(f"Corrected tokens: {corrected_tokens}")
    print(f"Corrections: {corrections}")
    
except Exception as e:
    error_msg = f"Error: {type(e).__name__}: {e}"
    print(error_msg)
    logging.error(error_msg)
    
    import traceback
    traceback_msg = traceback.format_exc()
    print(traceback_msg)
    logging.error(traceback_msg)
    
    # Also write to a separate error file
    with open('error.log', 'w', encoding='utf-8') as f:
        f.write(error_msg + '\n')
        f.write(traceback_msg + '\n')
