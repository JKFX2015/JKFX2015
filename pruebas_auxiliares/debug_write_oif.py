#!/usr/bin/env python3
"""
Script para debuggear la función write_oif_file
"""

from NINJA_OIF_Enhanced import NinjaOIFEnhanced, set_polars_config
import os
import time

def main():
    # Configurar Polars
    set_polars_config()
    
    print("=== DEBUG WRITE OIF ===\n")
    
    # Crear instancia del operador OIF
    oif_operator = NinjaOIFEnhanced()
    
    # Verificar rutas
    print("1. VERIFICACIÓN DE RUTAS:")
    print(f"   - Incoming path: {oif_operator.incoming_path}")
    print(f"   - ¿Existe?: {os.path.exists(oif_operator.incoming_path)}")
    print(f"   - ¿Es directorio?: {os.path.isdir(oif_operator.incoming_path)}")
    print()
    
    # Verificar permisos
    print("2. VERIFICACIÓN DE PERMISOS:")
    try:
        test_file = os.path.join(oif_operator.incoming_path, "test_debug.txt")
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("test content")
        print(f"   - Archivo de prueba creado: {test_file}")
        
        if os.path.exists(test_file):
            print(f"   - Archivo existe después de crear")
            os.remove(test_file)
            print(f"   - Archivo eliminado correctamente")
        else:
            print(f"   - ERROR: Archivo no existe después de crear")
    except Exception as e:
        print(f"   - ERROR de permisos: {e}")
    print()
    
    # Probar write_oif_file directamente
    print("3. PRUEBA DIRECTA DE write_oif_file:")
    test_content = "PLACE;Sim101;MNQ SEP25;BUY;1;MARKET;;;GTC;;TEST_ORDER;;"
    
    try:
        result = oif_operator.write_oif_file(test_content, "test_oif.txt")
        print(f"   - Resultado: {result}")
        
        if result:
            print(f"   - Archivo creado en: {result}")
            if os.path.exists(result):
                print(f"   - Archivo existe en el sistema de archivos")
                with open(result, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"   - Contenido leído: {content}")
            else:
                print(f"   - ERROR: Archivo no existe en el sistema de archivos")
        else:
            print(f"   - ERROR: write_oif_file retornó None")
    except Exception as e:
        print(f"   - ERROR en write_oif_file: {e}")
    print()
    
    # Verificar archivos en el directorio
    print("4. ARCHIVOS EN EL DIRECTORIO:")
    if os.path.exists(oif_operator.incoming_path):
        files = os.listdir(oif_operator.incoming_path)
        txt_files = [f for f in files if f.endswith('.txt')]
        print(f"   - Total archivos: {len(files)}")
        print(f"   - Archivos .txt: {len(txt_files)}")
        
        if txt_files:
            for file in txt_files:
                file_path = os.path.join(oif_operator.incoming_path, file)
                file_size = os.path.getsize(file_path)
                file_time = time.ctime(os.path.getctime(file_path))
                print(f"   - {file} ({file_size} bytes, {file_time})")
        else:
            print("   - No hay archivos .txt")
    else:
        print("   - Directorio no existe")
    
    print("\n=== FIN DEBUG ===")

if __name__ == "__main__":
    main()
