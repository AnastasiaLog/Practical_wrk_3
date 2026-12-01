@echo off
cd /d "%~dp0"

python src\assembler.py tests\vector1.yaml v1.bin 0
python src\interpreter.py v1.bin v1_dump.json 10 27

python src\assembler.py tests\vector2.yaml v2.bin 0
python src\interpreter.py v2.bin v2_dump.json 10 37

python src\assembler.py tests\vector3.yaml v3.bin 0
python src\interpreter.py v3.bin v3_dump.json 10 47

pause