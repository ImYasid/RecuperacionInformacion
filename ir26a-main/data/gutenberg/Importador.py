import os
import requests
import time
import random
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

def get_existing_books(folder_path):
    """Obtener lista de IDs de libros ya descargados"""
    existing_ids = set()
    if os.path.exists(folder_path):
        for file in os.listdir(folder_path):
            if file.startswith('pg') and file.endswith('.txt'):
                try:
                    book_id = int(file[2:-4])  # Extraer número de pgXXXX.txt
                    existing_ids.add(book_id)
                except:
                    pass
    return existing_ids

def create_session():
    """Crear sesión con retry strategy optimizado"""
    session = requests.Session()
    retry_strategy = Retry(
        total=2,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=10, pool_maxsize=10)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

def descargar_libros_por_rango():
    """Descargar libros usando rangos de IDs de Gutenberg, buscando en huecos"""
    base_url = "https://www.gutenberg.org/files"
    folder_path = r"C:\Users\User\Downloads\ir2026 (1)\ir2026\ir26a-main\data\gutenberg\data"
    
    # Crear carpeta si no existe
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"✓ Carpeta creada")

    existing_ids = get_existing_books(folder_path)
    print(f"✓ Libros existentes: {len(existing_ids)}")
    if existing_ids:
        print(f"  Rango de IDs: {min(existing_ids)} - {max(existing_ids)}")
    
    downloaded_count = 0
    target = 900
    total_attempts = 0
    max_attempts = 20000  # Intentos máximos totales
    
    # Generar lista de IDs candidatos
    max_id_to_search = 75000
    candidate_ids = [i for i in range(1, max_id_to_search + 1) if i not in existing_ids]
    
    # Mezclar para búsqueda distribuida
    random.shuffle(candidate_ids)
    
    print(f"\n📚 Iniciando descarga de {target} libros adicionales...")
    print(f"   Buscando entre {len(candidate_ids)} IDs candidatos\n")
    
    # Crear sesión con pooling de conexiones
    session = create_session()
    
    for candidate_id in candidate_ids:
        if downloaded_count >= target or total_attempts >= max_attempts:
            break
        
        total_attempts += 1
        
        try:
            # Probar descargar el libro
            txt_url = f"{base_url}/{candidate_id}/{candidate_id}-0.txt"
            
            response = session.get(txt_url, timeout=5)
            
            if response.status_code == 200:
                content = response.text
                
                # Validar contenido
                if len(content.strip()) > 500:
                    file_name = f"pg{candidate_id}.txt"
                    full_path = os.path.join(folder_path, file_name)
                    
                    with open(full_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    
                    downloaded_count += 1
                    existing_ids.add(candidate_id)
                    
                    if downloaded_count % 50 == 0:
                        print(f"✓ {downloaded_count}/{target} - ID {candidate_id}")
                    elif downloaded_count % 10 == 0:
                        print(f"  ✓ {downloaded_count}/900", end='\r')
                    
                    time.sleep(0.05)  # Pausa más corta
        
        except:
            pass
        
        # Mostrar progreso general
        if total_attempts % 300 == 0:
            print(f"  Progreso: {downloaded_count}/{target} | Intentos: {total_attempts}")
    
    session.close()
    
    total_final = len(existing_ids)
    print(f"\n{'='*60}")
    print(f"🎉 Descarga completada!")
    print(f"   Libros descargados esta sesión: {downloaded_count}")
    print(f"   Total en carpeta: {total_final}")
    print(f"   Intentos realizados: {total_attempts}")
    print(f"{'='*60}")

if __name__ == "__main__":
    descargar_libros_por_rango()
