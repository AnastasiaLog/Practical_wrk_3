@echo off
cd /d "%~dp0"

python src\assembler.py tests\alu_test.yaml alu.bin 0
python src\interpreter.py alu.bin alu_dump.json 10 31

pause