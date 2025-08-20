from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict
import torch
import os

def count_passengers(video_path):
    """
    Binen yolcu sayımını yapan fonksiyon
    """
    try:
        print(f"Binen yolcu sayımı başlıyor: {video_path}")
        
        # Video dosyasının varlığını kontrol et
        if not os.path.exists(video_path):
            print(f"HATA: Video dosyası bulunamadı: {video_path}")
            return 0
            
        # Modeli fonksiyon içinde yükle
        model = YOLO("yolov8m.pt")
        
        # GPU Kontrolü
        use_cuda = torch.cuda.is_available()
        print(f"CUDA Kullanılabilir: {use_cuda}")
        
        if use_cuda:
            model.to("cuda")
            print(f"GPU: {torch.cuda.get_device_name(0)}")
        else:
            print("GPU kullanılamıyor, CPU kullanılacak")
        
        # Şoför mask koordinatları (güncel)
        mask_top_left = (252, 419)
        mask_bottom_right = (574, 709)

        # Çizgi koordinatları
        line_start = (1022, 272)
        line_end = (1099, 718)

        cap = cv2.VideoCapture(video_path)

        count = 0
        track_history = defaultdict(list)
        counted_ids = set()

        def intersect(p1, p2, q1, q2):
            def ccw(a, b, c):
                return (c[1]-a[1])*(b[0]-a[0]) > (b[1]-a[1])*(c[0]-a[0])
            return ccw(p1, q1, q2) != ccw(p2, q1, q2) and ccw(p1, p2, q1) != ccw(p1, p2, q2)

        def is_in_mask_area(point):
            x, y = point
            return (mask_top_left[0] <= x <= mask_bottom_right[0]) and (mask_top_left[1] <= y <= mask_bottom_right[1])

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            results = model.track(frame, persist=True, classes=[0], conf=0.3)

            if results[0].boxes.id is not None:
                ids = results[0].boxes.id.cpu().numpy()
                boxes = results[0].boxes.xyxy.cpu().numpy()

                for i, box in enumerate(boxes):
                    person_id = int(ids[i])
                    x1, y1, x2, y2 = map(int, box)
                    cx = (x1 + x2) // 2
                    cy = (y1 + y2) // 2

                    # Şoför bölgesi içindeyse bu kişiyi atla (sayma ve çizim yok)
                    if is_in_mask_area((cx, cy)):
                        continue

                    track_history[person_id].append((cx, cy))
                    if len(track_history[person_id]) > 2:
                        p1 = track_history[person_id][-2]
                        p2 = track_history[person_id][-1]

                        if intersect(p1, p2, line_start, line_end) and person_id not in counted_ids:
                            count += 1
                            counted_ids.add(person_id)

        cap.release()
        print(f"Binen yolcu sayımı tamamlandı. Sonuç: {count}")
        return count
        
    except Exception as e:
        print(f"HATA: Binen yolcu sayımı sırasında bir hata oluştu: {str(e)}")
        # Hata durumunda 0 döndür veya hata mesajıyla birlikte -1 döndür
        return 0

if __name__ == "__main__":
    video_path = "26 EBB 150000000-250613-102355-110055-01p014000000.mp4"
    count = count_passengers(video_path)
    print(f"Toplam Gecen: {count}")
