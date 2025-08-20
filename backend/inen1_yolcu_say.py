from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict
import torch
import os

def count_passengers(video_path):
    """
    İnen yolcu 1 (orta kapı) sayımını yapan fonksiyon
    """
    try:
        print(f"İnen yolcu 1 sayımı başlıyor: {video_path}")
        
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
    
        # Orta kapı - Yolcu iniş bölgesi için koordinatlar
        # İnen yolcu tespiti için çizgi koordinatları
        line_start = (790, 340)
        line_end = (370, 560)

        # Video okuma
        cap = cv2.VideoCapture(video_path)

        # Sayaç ve izleme için yapılar
        count = 0
        track_history = defaultdict(list)
        counted_ids = set()

        def intersect(p1, p2, q1, q2):
            def ccw(a, b, c):
                return (c[1]-a[1])*(b[0]-a[0]) > (b[1]-a[1])*(c[0]-a[0])
            return ccw(p1, q1, q2) != ccw(p2, q1, q2) and ccw(p1, p2, q1) != ccw(p1, p2, q2)

        # Video akışını işle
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

                    track_history[person_id].append((cx, cy))
                    if len(track_history[person_id]) > 2:
                        p1 = track_history[person_id][-2]
                        p2 = track_history[person_id][-1]

                        if intersect(p1, p2, line_start, line_end) and person_id not in counted_ids:
                            count += 1
                            counted_ids.add(person_id)

        cap.release()
        print(f"İnen yolcu 1 sayımı tamamlandı. Sonuç: {count}")
        return count
        
    except Exception as e:
        print(f"HATA: İnen yolcu 1 sayımı sırasında bir hata oluştu: {str(e)}")
        return 0

if __name__ == "__main__":
    video_path = "orta_kapi_video.mp4" # Örnek video dosya adı
    count = count_passengers(video_path)
    print(f"Toplam İnen Yolcu (Orta Kapı): {count}")
