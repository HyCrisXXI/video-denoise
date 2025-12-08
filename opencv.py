import cv2
import numpy as np
import os


def process_images(folder_path, output_path, zoom_in=True, log_callback=print):
    """
    Procesa las imágenes en la carpeta para eliminar ruido/partículas.
    
    Args:
        folder_path (str): Ruta a la carpeta con frames.
        output_path (str): Ruta donde guardar la imagen final.
        zoom_in (bool): True si el video se acerca, False si se aleja.
        log_callback (func): Función para enviar mensajes de log (por defecto print).
    """
    
    files = sorted([f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.png', '.jpeg'))])
    if not files:
        log_callback(f"Error: No se encontraron imágenes en {folder_path}")
        return

    if zoom_in:
        log_callback("Modo ZOOM IN: Usando la ÚLTIMA imagen como referencia.")
        base_file = files[-1]
    else:
        log_callback("Modo ZOOM OUT: Usando la PRIMERA imagen como referencia.")
        base_file = files[0]

    base_img = cv2.imread(os.path.join(folder_path, base_file))
    if base_img is None:
        log_callback(f"Error: No se pudo leer la imagen base: {base_file}")
        return

    h, w = base_img.shape[:2]
    aligned_images = []
    
    sift = cv2.SIFT_create()
    kp1, des1 = sift.detectAndCompute(base_img, None)

    total_files = len(files)
    for i, file_name in enumerate(files):
        if file_name == os.path.basename(output_path):
            continue
        
        img_path = os.path.join(folder_path, file_name)
        img = cv2.imread(img_path)
        if img is None:
            continue

        log_callback(f"[{i+1}/{total_files}] Alineando: {file_name}")
        kp2, des2 = sift.detectAndCompute(img, None)
        
        if des1 is None or des2 is None or len(kp2) < 2:
            continue

        # FLANN parameters for SIFT
        FLANN_INDEX_KDTREE = 1
        index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
        search_params = dict(checks=50)
        
        flann = cv2.FlannBasedMatcher(index_params, search_params)
        matches = flann.knnMatch(des1, des2, k=2)

        # Lowe's Ratio Test
        good_matches = []
        for m, n in matches:
            if m.distance < 0.7 * n.distance:
                good_matches.append(m)

        if len(good_matches) < 4:
            log_callback(f"  -> Saltado: Pocas coincidencias buenas en {file_name}")
            continue

        src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
        dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

        M, mask = cv2.findHomography(dst_pts, src_pts, cv2.RANSAC, 5.0)
        
        if M is None:
            log_callback(f"  -> Error: Homografía fallida para {file_name}")
            continue

        warped_img = cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LANCZOS4)
        aligned_images.append(warped_img)

    if not aligned_images:
        log_callback("Error Crítico: No se pudo alinear ninguna imagen.")
        return

    log_callback("Calculando Mediana Temporal...")
    stack = np.array(aligned_images, dtype=np.float32)
    median_frame = np.median(stack, axis=0).astype(np.uint8)
    
    cv2.imwrite(output_path, median_frame)
    log_callback(f"¡Éxito! Imagen guardada en:\n{output_path}")
