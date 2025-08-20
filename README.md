# Toplu Taşıma Yolcu Sayım Sistemi

Modern bilgisayarlı görü teknolojileri ve GPS tracking sistemleri kullanarak geliştirilmiş toplu taşıma yolcu sayım ve analiz sistemi.

## 🚌 Proje Özeti

Bu sistem, otobüs videolarını analiz ederek yolcu sayımı yapar ve gerçek zamanlı GPS verilerini kullanarak durak bazlı detaylı raporlama sunar.

## ✨ Özellikler

- 🎯 **AI Destekli Yolcu Tespiti**: YOLOv8 ile gerçek zamanlı kişi tespiti
- 📊 **Durak Bazlı Analiz**: Her durakta inen/binen yolcu sayısı
- 🕒 **Video-GPS Senkronizasyonu**: Video verileri ile GPS tracking entegrasyonu
- 🌐 **Web Arayüzü**: Modern React.js frontend
- 📱 **Responsive Tasarım**: Mobil ve masaüstü uyumlu
- 🔄 **Real-time Processing**: Canlı video işleme
- 📈 **Detaylı Raporlama**: Tablo ve grafik görselleştirme

## 🛠️ Teknoloji Stack

### Backend
- **Python 3.12+**
- **Flask** - Web framework
- **YOLOv8** - Nesne tespiti
- **OpenCV** - Video işleme
- **Ultralytics** - AI model library

### Frontend
- **React.js** - Frontend framework
- **CSS3** - Styling
- **Fetch API** - Backend iletişimi

### External APIs
- **Wialon GPS Tracking API** - GPS veri kaynağı
- **Nimbus Fleet Management API** - Durak ve rota bilgileri

## 📋 Gereksinimler

### Python Bağımlılıkları
```
ultralytics==8.0.0
opencv-python==4.8.1.78
flask==2.3.3
flask-cors==4.0.0
torch>=2.0.0
numpy>=1.24.0
```

### Node.js Bağımlılıkları
```
react>=18.0.0
react-dom>=18.0.0
react-scripts>=5.0.1
```

## 🚀 Kurulum

### 1. Projeyi Klonlayın
```bash
git clone https://github.com/yourusername/passenger-counter-system.git
cd passenger-counter-system
```

### 2. Backend Kurulumu
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### 3. Frontend Kurulumu
```bash
cd ..
npm install
```

### 4. YOLO Model İndirme
Model otomatik olarak ilk çalıştırmada indirilecektir.

## 🎮 Kullanım

### Backend Başlatma
```bash
cd backend
python app.py
```
Backend http://localhost:5000 adresinde çalışacaktır.

### Frontend Başlatma
```bash
npm start
```
Frontend http://localhost:3000 adresinde çalışacaktır.

## 📁 Proje Yapısı

```
passenger-counter/
├── backend/
│   ├── app.py                    # Ana Flask uygulaması
│   ├── binen_yolcu_say.py       # Binen yolcu sayım modülü
│   ├── inen2_yolcu_say.py       # İnen yolcu sayım modülü (arka kapı)
│   ├── durak_video_saat.py      # Durak bazlı analiz modülü
│   ├── requirements.txt         # Python bağımlılıkları
│   └── temp/                    # Geçici video dosyaları
├── src/
│   ├── components/
│   │   └── PassengerCounter.js  # Ana React komponenti
│   └── styles/
│       └── PassengerCounter.css # Stil dosyası
├── public/
│   └── index.html              # HTML template
├── package.json                # Node.js bağımlılıkları
└── README.md                   # Bu dosya
```

## 🔧 API Endpoints

### POST /process-single
Video dosyası yükleyip işleme endpointi.

**Parameters:**
- `video`: Video dosyası (multipart/form-data)
- `type`: Video tipi (`boarding`, `exiting1`, `exiting2`)
- `start_time`: Video başlangıç saati (opsiyonel, format: HH:MM:SS)

**Response:**
```json
{
  "count": 15,
  "stops": [
    {
      "stop_name": "ODUNPAZARI-2",
      "scheduled_time": "09:20:00",
      "video_time": "09:20:15",
      "passengers_alighted": 3
    }
  ]
}
```

### GET /health
Sistem sağlık kontrolü.

## 📊 Video İşleme Türleri

1. **Binen Yolcu (boarding)**: Ön kapıdan binen yolcular
2. **Durak Bazlı Analiz (exiting1)**: GPS verisi ile senkronize durak analizi
3. **İnen Yolcu 2 (exiting2)**: Arka kapıdan inen yolcular

## 🎯 Durak Sistemi

Sistem, önceden tanımlanmış durak programını kullanarak:
- Video zamanını gerçek saatle senkronize eder
- Her durağa giriş/çıkış zamanlarını hesaplar
- Durak bazlı yolcu sayımı yapar
- Detaylı raporlama sunar

## 🔒 Güvenlik

- Dosya upload güvenlik kontrolları
- CORS yapılandırması
- Geçici dosya temizleme
- Input validation

## 📈 Performans

- GPU desteği (CUDA uyumlu)
- Video boyutu optimizasyonu
- Memory management
- Batch processing

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Commit yapın (`git commit -m 'Add some AmazingFeature'`)
4. Branch'i push edin (`git push origin feature/AmazingFeature`)
5. Pull Request açın

## 📝 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## 🔄 Güncellemeler

### v1.0.0 (2025-08-20)
- ✅ İlk sürüm yayınlandı
- ✅ YOLOv8 entegrasyonu
- ✅ React frontend
- ✅ Durak bazlı analiz
- ✅ GPS tracking entegrasyonu

### Analyzing the Bundle Size

This section has moved here: [https://facebook.github.io/create-react-app/docs/analyzing-the-bundle-size](https://facebook.github.io/create-react-app/docs/analyzing-the-bundle-size)

### Making a Progressive Web App

This section has moved here: [https://facebook.github.io/create-react-app/docs/making-a-progressive-web-app](https://facebook.github.io/create-react-app/docs/making-a-progressive-web-app)

### Advanced Configuration

This section has moved here: [https://facebook.github.io/create-react-app/docs/advanced-configuration](https://facebook.github.io/create-react-app/docs/advanced-configuration)

### Deployment

This section has moved here: [https://facebook.github.io/create-react-app/docs/deployment](https://facebook.github.io/create-react-app/docs/deployment)

### `npm run build` fails to minify

This section has moved here: [https://facebook.github.io/create-react-app/docs/troubleshooting#npm-run-build-fails-to-minify](https://facebook.github.io/create-react-app/docs/troubleshooting#npm-run-build-fails-to-minify)
