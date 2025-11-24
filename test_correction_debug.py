import sys
import os
import traceback

# Add the project root to the path
sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')

# Create a debug log file
with open('debug_log.txt', 'w', encoding='utf-8') as log_file:
    log_file.write("Starting debug test...\n")
    
    try:
        log_file.write("Importing CorrectionModule...\n")
        from thulac.correction.correction import CorrectionModule
        log_file.write("Successfully imported CorrectionModule\n")
        
        log_file.write("Creating CorrectionModule instance...\n")
        correction_module = CorrectionModule(config_path=None)
        log_file.write("Successfully created CorrectionModule instance\n")
        
        log_file.write("Enabling correction...\n")
        correction_module.enable_correction()
        log_file.write("Successfully enabled correction\n")
        
        log_file.write("Testing with sample text...\n")
        test_tokens = ['我', '爱', '北京', '天', '安门']
        log_file.write(f"Test tokens: {test_tokens}\n")
        
        corrected_tokens, corrections = correction_module.correct_tokenized_text(test_tokens)
        log_file.write(f"Corrected tokens: {corrected_tokens}\n")
        log_file.write(f"Corrections: {corrections}\n")
        
        log_file.write("Test completed successfully!\n")
        
    except Exception as e:
        error_msg = f"Error: {type(e).__name__}: {e}\n"
        log_file.write(error_msg)
        traceback_msg = traceback.format_exc()
        log_file.write(f"Traceback:\n{traceback_msg}\n")
        
    finally:
        log_file.write("Debug test finished.\n")

print("Debug log written to debug_log.txt")
