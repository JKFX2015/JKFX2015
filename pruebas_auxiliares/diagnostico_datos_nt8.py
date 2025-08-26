#!/usr/bin/env python3
"""
Script para diagnosticar los datos de NT8 y ver el formato JSON
"""

import os
import json

def diagnosticar_datos_nt8():
    """Diagnostica los datos de NT8"""
    file_path = "C:\\temp\\nt8_data.txt"
    
    if not os.path.exists(file_path):
        print(f"❌ Archivo no encontrado: {file_path}")
        return
    
    print(f"✅ Archivo encontrado: {file_path}")
    
    # Obtener tamaño del archivo
    file_size = os.path.getsize(file_path)
    print(f"📊 Tamaño del archivo: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")
    
    # Leer las últimas 10 líneas
    print("\n🔍 Últimas 10 líneas del archivo:")
    print("=" * 50)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
        # Mostrar las últimas 10 líneas
        last_lines = lines[-10:] if len(lines) >= 10 else lines
        
        for i, line in enumerate(last_lines, 1):
            line = line.strip()
            if line:
                print(f"Línea {len(lines) - 10 + i}: {line[:100]}...")
                
                # Intentar parsear JSON
                try:
                    # Corregir formato JSON (cambiar comas por puntos en decimales)
                    import re
                    pattern = r'(\d+),(\d+)'
                    fixed_line = re.sub(pattern, r'\1.\2', line)
                    
                    data = json.loads(fixed_line)
                    print(f"   ✅ JSON válido - Símbolo: {data.get('symbol', 'N/A')}, Close: {data.get('close', 'N/A')}")
                except json.JSONDecodeError as e:
                    print(f"   ❌ Error JSON: {e}")
                    print(f"   🔧 Línea problemática: {line[:50]}...")
                    
    except Exception as e:
        print(f"❌ Error leyendo archivo: {e}")
    
    # Verificar si hay datos recientes
    print("\n📈 Verificando datos recientes...")
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            # Ir al final del archivo
            file.seek(0, 2)
            file_size = file.tell()
            
            # Leer los últimos 1000 bytes
            if file_size > 1000:
                file.seek(-1000, 2)
                last_data = file.read()
                
                # Buscar la última línea completa
                lines = last_data.split('\n')
                if lines:
                    last_line = lines[-1].strip()
                    if last_line:
                        print(f"✅ Última línea encontrada: {last_line[:100]}...")
                        
                        # Intentar parsear
                        try:
                            import re
                            pattern = r'(\d+),(\d+)'
                            fixed_line = re.sub(pattern, r'\1.\2', last_line)
                            data = json.loads(fixed_line)
                            
                            print(f"✅ Datos válidos:")
                            print(f"   Símbolo: {data.get('symbol', 'N/A')}")
                            print(f"   Fecha/Hora: {data.get('datetime', 'N/A')}")
                            print(f"   Open: {data.get('open', 'N/A')}")
                            print(f"   High: {data.get('high', 'N/A')}")
                            print(f"   Low: {data.get('low', 'N/A')}")
                            print(f"   Close: {data.get('close', 'N/A')}")
                            print(f"   Volume: {data.get('volume', 'N/A')}")
                            
                        except json.JSONDecodeError as e:
                            print(f"❌ Error parseando última línea: {e}")
                    else:
                        print("⚠️ Última línea está vacía")
                else:
                    print("⚠️ No se encontraron líneas en los últimos 1000 bytes")
            else:
                print("⚠️ Archivo muy pequeño")
                
    except Exception as e:
        print(f"❌ Error verificando datos recientes: {e}")

if __name__ == "__main__":
    diagnosticar_datos_nt8()
