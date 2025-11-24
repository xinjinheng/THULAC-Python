# Write directly to a file to avoid stdout encoding issues
with open('hello_output.txt', 'w', encoding='utf-8') as f:
    f.write("Hello World!\n")
    f.write("This is a test.\n")
print("File written successfully.")
