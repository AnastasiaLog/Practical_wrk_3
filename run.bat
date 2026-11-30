@echo off
cd /d "%~dp0"

python src\assembler.py tests\copy_array.yaml copy.bin
python src\interpreter.py copy.bin dump.json 10 22

pause