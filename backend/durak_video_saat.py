from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict
import torch
from datetime import datetime, timedelta
import os

# CUDA kontrolü
if torch.cuda.is_available():
    print("CUDA mevcut:", torch.cuda.get_device_name(0))
else:
    print("CUDA mevcut değil, CPU kullanılacak")

class DurakBazliYolcuSayimi:
    def __init__(self, video_path, model_path="yolov8m.pt"):
        self.model = YOLO(model_path)
        self.video_path = video_path
        
        # Video tabanlı saat sistemi
        self.video_start_time = "09:28:20"  # Videonun başlangıç saati (ayarlanabilir)
        self.fps = 30  # Video FPS
        
        # Çizgi koordinatları (iniş çizgisi)
        self.line_start = (445, 278)
        self.line_end = (954, 268)
        
        # Sayım değişkenleri
        self.track_history = defaultdict(list)
        self.counted_ids = set()
        self.current_stop_passengers = 0
        self.total_passengers = 0
        
        # Gerçek durak bilgileri - Giriş saatleri
        self.stops_schedule = [
            {"name": "ODUNPAZARI-2", "time": "09:20:00"},
            {"name": "45", "time": "09:23:00"},
            {"name": "46", "time": "09:24:00"},
            {"name": "47", "time": "09:26:00"},
            {"name": "48", "time": "09:27:00"},
            {"name": "49", "time": "09:28:00"},
            {"name": "50", "time": "09:30:28"},  # Bu video bu durağa giriş anını gösteriyor
            {"name": "51", "time": "09:32:07"},
            {"name": "52", "time": "09:33:05"},
            {"name": "53", "time": "09:33:33"},
            {"name": "54", "time": "09:34:51"},
            {"name": "55", "time": "09:35:13"},
            {"name": "56", "time": "09:35:24"},
            {"name": "58", "time": "09:36:52"},
            {"name": "ÇANKAYA", "time": "09:37:45"},
        ]
        
        # Sonuçlar
        self.stop_results = []
        self.current_stop_index = 0
        self.current_video_time = None
        
    def get_video_info(self):
        """Video bilgilerini al"""
        cap = cv2.VideoCapture(self.video_path)
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 30
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        print(f"Video FPS: {self.fps}, Toplam Frame: {total_frames}")
        return self.fps, total_frames
        
    def calculate_current_time(self, frame_number):
        """Frame numarasına göre mevcut saati hesapla"""
        try:
            # Video başlangıç saatini datetime'a çevir
            start_hour, start_min, start_sec = map(int, self.video_start_time.split(':'))
            start_time = datetime(2025, 1, 1, start_hour, start_min, start_sec)
            
            # Frame numarasından geçen süreyi hesapla
            elapsed_seconds = frame_number / self.fps
            
            # Mevcut zamanı hesapla
            current_time = start_time + timedelta(seconds=elapsed_seconds)
            
            return current_time.strftime("%H:%M:%S")
            
        except Exception as e:
            return None
    
    def time_to_seconds(self, time_str):
        """Saat string'ini saniyeye çevir"""
        try:
            if ':' not in time_str:
                return None
            
            parts = time_str.split(':')
            if len(parts) == 2:  # HH:MM
                hour, minute = map(int, parts)
                return hour * 3600 + minute * 60
            elif len(parts) == 3:  # HH:MM:SS
                hour, minute, second = map(int, parts)
                return hour * 3600 + minute * 60 + second
            
            return None
        except:
            return None
    
    def find_current_stop(self, current_time):
        """Mevcut saate göre hangi durakta olduğumuzu bul"""
        if not current_time:
            return None
            
        current_seconds = self.time_to_seconds(current_time)
        if current_seconds is None:
            return None
        
        # En yakın durağı bul (2 dakika tolerans)
        closest_stop = None
        min_distance = float('inf')
        
        for i, stop in enumerate(self.stops_schedule):
            stop_seconds = self.time_to_seconds(stop["time"])
            if stop_seconds is None:
                continue
                
            distance = abs(current_seconds - stop_seconds)
            
            # 2 dakika (120 saniye) tolerans
            if distance <= 120 and distance < min_distance:
                min_distance = distance
                closest_stop = i
        
        return closest_stop
    
    def intersect(self, p1, p2, q1, q2):
        """İki çizginin kesişip kesişmediğini kontrol et"""
        def ccw(a, b, c):
            return (c[1]-a[1])*(b[0]-a[0]) > (b[1]-a[1])*(c[0]-a[0])
        return ccw(p1, q1, q2) != ccw(p2, q1, q2) and ccw(p1, p2, q1) != ccw(p1, p2, q2)
    
    def get_side(self, point, line_start, line_end):
        """Noktanın çizginin hangi tarafında olduğunu bul"""
        x, y = point
        x1, y1 = line_start
        x2, y2 = line_end
        return np.sign((x - x1)*(y2 - y1) - (y - y1)*(x2 - x1))
    
    def process_video(self, show_video=False):
        """Ana video işleme fonksiyonu"""
        # Video dosyasının varlığını kontrol et
        if not os.path.exists(self.video_path):
            print(f"HATA: Video dosyası bulunamadı: {self.video_path}")
            return []
            
        # Video bilgilerini al
        self.get_video_info()
        
        cap = cv2.VideoCapture(self.video_path)
        frame_count = 0
        
        print(f"Video başlangıç saati: {self.video_start_time}")
        print("Video işleme başladı...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Her frame için video saatini hesapla
            self.current_video_time = self.calculate_current_time(frame_count)
            
            # Mevcut durağı bul
            current_stop_idx = None
            if self.current_video_time:
                current_stop_idx = self.find_current_stop(self.current_video_time)
            
            # YOLO ile kişi tespiti
            results = self.model.track(frame, persist=True, classes=[0], conf=0.25, iou=0.7)
            
            if results[0].boxes.id is not None:
                ids = results[0].boxes.id.cpu().numpy()
                boxes = results[0].boxes.xyxy.cpu().numpy()
                
                for i, box in enumerate(boxes):
                    person_id = int(ids[i])
                    x1, y1, x2, y2 = map(int, box)
                    cx = (x1 + x2) // 2
                    cy = (y1 + y2) // 2
                    
                    self.track_history[person_id].append((cx, cy))
                    
                    # Çizgiyi geçme kontrolü
                    if len(self.track_history[person_id]) > 2:
                        p1 = self.track_history[person_id][-2]
                        p2 = self.track_history[person_id][-1]
                        
                        if self.intersect(p1, p2, self.line_start, self.line_end):
                            if self.get_side(p1, self.line_start, self.line_end) == -1 and \
                               self.get_side(p2, self.line_start, self.line_end) == 1:
                                if person_id not in self.counted_ids:
                                    self.current_stop_passengers += 1
                                    self.total_passengers += 1
                                    self.counted_ids.add(person_id)
                                    
                                    print(f"Yeni yolcu indi! Total: {self.total_passengers}")
                                    
                                    # Durak değişimi kontrolü
                                    if current_stop_idx is not None and current_stop_idx != self.current_stop_index:
                                        # Önceki durağın sonuçlarını kaydet
                                        if self.current_stop_index < len(self.stops_schedule):
                                            stop_name = self.stops_schedule[self.current_stop_index]["name"]
                                            self.stop_results.append({
                                                "stop_name": stop_name,
                                                "scheduled_time": self.stops_schedule[self.current_stop_index]["time"],
                                                "video_time": self.current_video_time,
                                                "passengers_alighted": self.current_stop_passengers
                                            })
                                            print(f"Durak tamamlandı: {stop_name} - {self.current_stop_passengers} kişi indi")
                                        
                                        # Yeni durağa geç
                                        self.current_stop_index = current_stop_idx
                                        self.current_stop_passengers = 1
                    
                    # Görselleştirme (sadece show_video True ise)
                    if show_video:
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
                        cv2.circle(frame, (cx, cy), 4, (0,0,255), -1)
                        cv2.putText(frame, f"ID: {person_id}", (x1, y1 - 10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
            
            # Görselleştirme (sadece show_video True ise)
            if show_video:
                cv2.line(frame, self.line_start, self.line_end, (255,0,0), 3)
                
                # Bilgileri göster
                info_y = 50
                cv2.putText(frame, f"Toplam Inen: {self.total_passengers}", (50, info_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
                
                if self.current_video_time:
                    cv2.putText(frame, f"Video Saati: {self.current_video_time}", (50, info_y + 40), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,0), 2)
                
                if current_stop_idx is not None and current_stop_idx < len(self.stops_schedule):
                    current_stop_name = self.stops_schedule[current_stop_idx]["name"]
                    cv2.putText(frame, f"Durak: {current_stop_name}", (50, info_y + 80), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)
                    cv2.putText(frame, f"Bu Durakta Inen: {self.current_stop_passengers}", (50, info_y + 120), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
                
                cv2.putText(frame, f"Frame: {frame_count}", (50, info_y + 160), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                
                # Frame'i göster
                display_frame = cv2.resize(frame, None, fx=0.7, fy=0.7)
                cv2.imshow("Durak Bazli Yolcu Sayimi (Video Saati)", display_frame)
                
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        
        # Son durağın sonuçlarını kaydet
        if self.current_stop_index < len(self.stops_schedule):
            stop_name = self.stops_schedule[self.current_stop_index]["name"]
            self.stop_results.append({
                "stop_name": stop_name,
                "scheduled_time": self.stops_schedule[self.current_stop_index]["time"],
                "video_time": self.current_video_time,
                "passengers_alighted": self.current_stop_passengers
            })
        
        cap.release()
        if show_video:
            cv2.destroyAllWindows()
        
        return self.stop_results
    
    def print_results(self):
        """Sonuçları yazdır"""
        print("\n" + "="*60)
        print("DURAK BAZLI YOLCİ İNİŞ RAPORU (VİDEO SAATİ)")
        print("="*60)
        
        for result in self.stop_results:
            print(f"\nDurak: {result['stop_name']}")
            print(f"Planlanan Saat: {result['scheduled_time']}")
            print(f"Video Saati: {result['video_time']}")
            print(f"İnen Yolcu: {result['passengers_alighted']}")
            print("-" * 40)
        
        print(f"\nTOPLAM İNEN YOLCU: {self.total_passengers}")
        print("="*60)

def count_passengers_by_stops(video_path, start_time="09:28:20"):
    """
    Durak bazlı yolcu sayımı yapan ana fonksiyon - API için
    """
    try:
        print(f"Durak bazlı yolcu sayımı başlıyor: {video_path}")
        
        # Video dosyasının varlığını kontrol et
        if not os.path.exists(video_path):
            print(f"HATA: Video dosyası bulunamadı: {video_path}")
            return {
                "total_passengers": 0,
                "stops": [],
                "error": "Video dosyası bulunamadı"
            }
        
        counter = DurakBazliYolcuSayimi(video_path)
        counter.video_start_time = start_time
        
        # Videoyu işle (görselleştirme olmadan)
        results = counter.process_video(show_video=False)
        
        # Sonuçları formatla
        response_data = {
            "total_passengers": counter.total_passengers,
            "stops": results,
            "error": None
        }
        
        print(f"Durak bazlı yolcu sayımı tamamlandı. Toplam: {counter.total_passengers}")
        return response_data
        
    except Exception as e:
        print(f"HATA: Durak bazlı yolcu sayımı sırasında bir hata oluştu: {str(e)}")
        return {
            "total_passengers": 0,
            "stops": [],
            "error": str(e)
        }

if __name__ == "__main__":
    video_path = "26 EBB 150000000-250724-092823-101523-01p016000000.mp4"
    
    print("=" * 60)
    print("DURAK BAZLI YOLCU SAYIM SİSTEMİ")
    print("Video Tabanlı Saat Sistemi")
    print("=" * 60)
    
    # Videonun başlangıç saatini ayarlayın
    start_time = input("Video başlangıç saatini girin (HH:MM:SS) [09:28:20]: ").strip()
    if not start_time:
        start_time = "09:28:20"
    
    counter = DurakBazliYolcuSayimi(video_path)
    counter.video_start_time = start_time
    
    results = counter.process_video(show_video=True)
    counter.print_results()
