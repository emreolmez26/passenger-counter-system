# Toplu Taşıma Yolcu Sayım Sistemi - Backend

Bu klasör, Toplu Taşıma Yolcu Sayım Sistemi'nin backend API'sini içermektedir. API, React frontend'den gelen video dosyalarını işleyerek yolcu sayımı yapar ve sonuçları frontend'e gönderir.

## Kurulum

1. Gereken Python paketlerini yüklemek için:

```bash
pip install -r requirements.txt
```

2. YOLOv8 modelini indirmek için:

```bash
pip install ultralytics
```

## API Nasıl Çalışır?

API, Flask framework'ü üzerine inşa edilmiştir ve aşağıdaki özelliklere sahiptir:

- **CORS Desteği**: React frontend ile sorunsuz iletişim için CORS aktif edilmiştir.
- **/process-single Endpoint**: Video dosyalarını alır ve işleyerek sayım sonuçlarını döndürür.
- **/health Endpoint**: API'nin durumunu kontrol etmek için kullanılır.

## Çalıştırma

```bash
python app.py
```

Bu komut, Flask uygulamasını 5000 portunda çalıştıracaktır (http://localhost:5000).

## Videoları İşleme

API, üç farklı tip video işleyebilir:

1. **Binen Yolcular (Ön Kapı)**: `boarding` tipi ile işlenir.
2. **İnen Yolcular 1 (Orta Kapı)**: `exiting1` tipi ile işlenir.
3. **İnen Yolcular 2 (Arka Kapı)**: `exiting2` tipi ile işlenir.

Her video tipi için ayrı bir Python modülü kullanılır. Bu modüller, YOLOv8 nesne tanıma modelini kullanarak yolcu sayımı yapar.

## Not

Bu API, GPU üzerinde çalışacak şekilde optimize edilmiştir. En iyi performans için CUDA destekli bir GPU kullanmanız önerilir. GPU yoksa, modellerin `model.to("cuda")` satırını kaldırın veya değiştirin.
