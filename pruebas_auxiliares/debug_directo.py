#!/usr/bin/env python3
"""
Debug directo de escritura de archivos
"""

import os
import time
from datetime import datetime

def main():
    print("=== DEBUG DIRECTO DE ESCRITURA ===\n")
    
    # Ruta de NinjaTrader
    incoming_path = "C:/Users/flako/OneDrive/Documentos/NinjaTrader 8/incoming"
    
    print(f"1. RUTA DE NINJATRADER:")
    print(f"   - Path: {incoming_path}")
    print(f"   - ¿Existe?: {os.path.exists(incoming_path)}")
    print(f"   - ¿Es directorio?: {os.path.isdir(incoming_path)}")
    print()
    
    # Probar escritura directa
    print("2. PRUEBA DE ESCRITURA DIRECTA:")
    filename = f"test_directo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    file_path = os.path.join(incoming_path, filename)
    
    print(f"   - Archivo a crear: {filename}")
    print(f"   - Ruta completa: {file_path}")
    
    try:
        # Intentar escribir directamente
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("PLACE;Sim101;MNQ SEP25;BUY;1;MARKET;;;GTC;;TEST_DIRECTO;;")
        
        print(f"   - ✅ Archivo escrito correctamente")
        
        # Verificar que existe
        if os.path.exists(file_path):
            print(f"   - ✅ Archivo existe en el sistema")
            file_size = os.path.getsize(file_path)
            print(f"   - Tamaño: {file_size} bytes")
            
            # Leer contenido
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"   - Contenido: {content}")
            
            # Eliminar archivo de prueba
            os.remove(file_path)
            print(f"   - ✅ Archivo de prueba eliminado")
        else:
            print(f"   - ❌ ERROR: Archivo no existe después de escribir")
            
    except Exception as e:
        print(f"   - ❌ ERROR al escribir: {e}")
    
    print()
    
    # Verificar archivos existentes
    print("3. ARCHIVOS EXISTENTES:")
    if os.path.exists(incoming_path):
        files = os.listdir(incoming_path)
        txt_files = [f for f in files if f.endswith('.txt')]
        print(f"   - Total archivos: {len(files)}")
        print(f"   - Archivos .txt: {len(txt_files)}")
        
        if txt_files:
            for file in txt_files:
                file_path = os.path.join(incoming_path, file)
                file_size = os.path.getsize(file_path)
                file_time = time.ctime(os.path.getctime(file_path))
                print(f"   - {file} ({file_size} bytes, {file_time})")
        else:
            print("   - No hay archivos .txt")
    else:
        print("   - Directorio no existe")
    
    print("\n=== FIN DEBUG DIRECTO ===")

if __name__ == "__main__":
    main()
