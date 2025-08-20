import os
import importlib.util
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
# CORS'u tüm kaynaklara izin verecek şekilde yapılandır
CORS(app, resources={r"/*": {"origins": "*"}})

# Geçici klasörü oluştur - mutlak yol kullan
TEMP_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'temp')
if not os.path.exists(TEMP_FOLDER):
    os.makedirs(TEMP_FOLDER)

# Hataları konsola yazdırmak için
import logging
logging.basicConfig(level=logging.DEBUG)

# Video tipine göre modül adlarını eşleştir
MODULE_MAP = {
    'boarding': 'binen_yolcu_say',
    'exiting1': 'durak_video_saat',  # Değiştirildi: inen1_yolcu_say yerine durak_video_saat
    'exiting2': 'inen2_yolcu_say'
}

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})

@app.route('/process-single', methods=['POST'])
def process_video():
    try:
        app.logger.info("İstek alındı: /process-single")
        
        # İstek bilgilerini yazdır
        app.logger.debug(f"Form verileri: {request.form}")
        app.logger.debug(f"Dosya anahtarları: {request.files.keys()}")
        
        # Video dosyası kontrolü
        if 'video' not in request.files:
            app.logger.error("Hata: Video dosyası bulunamadı")
            return jsonify({"error": "Video dosyası bulunamadı"}), 400
        
        # Video tipi kontrolü
        video_type = request.form.get('type')
        if not video_type or video_type not in MODULE_MAP:
            return jsonify({"error": "Geçersiz video tipi"}), 400
        
        video_file = request.files['video']
        if video_file.filename == '':
            return jsonify({"error": "Video dosyası seçilmedi"}), 400
        
        # Güvenli dosya adı oluştur
        filename = secure_filename(video_file.filename)
        # Benzersiz dosya adı için uuid ekle
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(TEMP_FOLDER, unique_filename)
        
        # Dosyayı kaydet
        video_file.save(file_path)
        
        # İlgili modülü dinamik olarak yükle
        module_name = MODULE_MAP[video_type]
        module_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"{module_name}.py")
        
        app.logger.info(f"Modül yükleniyor: {module_path}")
        
        try:
            spec = importlib.util.spec_from_file_location(module_name, module_path)
            if spec is None:
                os.remove(file_path)  # Dosyayı temizle
                return jsonify({"error": f"Modül bulunamadı: {module_name}.py"}), 500
                
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception as e:
            os.remove(file_path)  # Dosyayı temizle
            app.logger.error(f"Modül yükleme hatası: {str(e)}")
            return jsonify({"error": f"Modül yüklenirken hata oluştu: {str(e)}"}), 500
        
        # Sayım fonksiyonunu çağır
        if hasattr(module, 'count_passengers'):
            count = module.count_passengers(file_path)
        elif hasattr(module, 'count_passengers_by_stops'):
            # Durak bazlı sayım için özel işlem
            start_time = request.form.get('start_time', '09:28:20')
            result = module.count_passengers_by_stops(file_path, start_time)
            
            # Dosyayı sil
            os.remove(file_path)
            
            if result['error']:
                return jsonify({"error": result['error']}), 500
            
            return jsonify({
                "count": result['total_passengers'],
                "stops": result['stops']
            })
        else:
            # Eğer count_passengers fonksiyonu yoksa, mevcut kodu çalıştır ve sayıyı al
            # Bu durumda sayı değerini almak için bir çözüm gerekiyor
            # Örnek olarak videoyu işleyip sayım sonucunu döndüren bir fonksiyon yazalım
            
            # Mevcut Python dosyalarınıza göre uyarlama
            # Burada asıl işi yapan dosyaların kodunu çalıştırıp sonucu alıyoruz
            # Orijinal kodda count değişkeni tutuluyordu, bunu kullanacağız
            original_module_globals = module.__dict__.copy()
            exec(open(module_path).read(), module.__dict__)
            
            # Python dosyasında tuttuğunuz count değişkenini alıyoruz
            count = module.__dict__.get('count', 0)
        
        # Dosyayı sil
        os.remove(file_path)
        
        return jsonify({"count": count})
    
    except Exception as e:
        # Hata durumunda dosyayı silmeyi dene
        try:
            if 'file_path' in locals():
                if os.path.exists(file_path):
                    os.remove(file_path)
        except:
            pass
        
        return jsonify({"error": f"İşlem sırasında hata oluştu: {str(e)}"}), 500

if __name__ == '__main__':
    import sys
    
    # Komut satırı parametresi ile debug modunu kontrol et
    # python app.py --production parametresi ile debug modu kapatılabilir
    if "--production" in sys.argv:
        app.logger.info("Production modunda başlatılıyor (debug kapalı)")
        app.run(debug=False, host='0.0.0.0')
    else:
        app.logger.info("Development modunda başlatılıyor (debug açık)")
        app.run(debug=True, use_reloader=True)
