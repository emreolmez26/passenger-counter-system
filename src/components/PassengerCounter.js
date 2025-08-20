import React, { useState, useEffect } from "react";
import "../styles/PassengerCounter.css";

const PassengerCounter = () => {
  // State for storing passenger counts and videos
  const [boardingVideo, setBoardingVideo] = useState(null);
  const [exitingVideo1, setExitingVideo1] = useState(null);
  const [exitingVideo2, setExitingVideo2] = useState(null);

  const [boardingCount, setBoardingCount] = useState(0);
  const [exitingCount1, setExitingCount1] = useState(0);
  const [exitingCount2, setExitingCount2] = useState(0);
  const [stopResults, setStopResults] = useState([]); // Durak sonuçları için yeni state

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [backendStatus, setBackendStatus] = useState("checking");

  // Backend sağlık kontrolü
  useEffect(() => {
    const checkBackendHealth = async () => {
      try {
        // AbortController for timeout
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 5000);

        const response = await fetch("http://localhost:5000/health", {
          method: "GET",
          signal: controller.signal,
        });

        clearTimeout(timeoutId);

        if (response.ok) {
          setBackendStatus("online");
          setError("");
        } else {
          setBackendStatus("error");
          setError(
            "Backend sunucusu çalışıyor ancak sağlık kontrolü başarısız."
          );
        }
      } catch (err) {
        console.error("Backend sağlık kontrolü hatası:", err);
        setBackendStatus("offline");
        setError(
          "Backend sunucusuna bağlanılamadı. Lütfen backend sunucusunun çalıştığından emin olun."
        );
      }
    };

    checkBackendHealth();
  }, []);

  // Handle video uploads
  const handleVideoChange = (e, setVideo) => {
    const file = e.target.files[0];
    if (file) {
      setVideo(file);
    }
  };

  // Process video function
  const processVideo = async (video, setCount, videoType) => {
    if (!video) {
      setError(`Lütfen işlemek için ${videoType} videosu yükleyin.`);
      return;
    }

    // Dosya boyutu kontrolü - 100MB üzerindeki dosyalar için uyarı
    const maxSizeInBytes = 100 * 1024 * 1024; // 100MB
    if (video.size > maxSizeInBytes) {
      const continueProcess = window.confirm(
        `Video dosyası çok büyük (${Math.round(
          video.size / 1024 / 1024
        )}MB). ` +
          `100MB'dan küçük bir dosya kullanmanız önerilir. ` +
          `İşlem uzun sürebilir ve hatalara neden olabilir. Devam etmek istiyor musunuz?`
      );

      if (!continueProcess) {
        return;
      }

      setError(`Büyük video dosyası işleniyor. Bu işlem uzun sürebilir...`);
    }

    setLoading(true);

    const formData = new FormData();
    formData.append("video", video);
    formData.append("type", videoType);

    try {
      setError(
        `Video işleniyor (${videoType}), bu işlem birkaç dakika sürebilir...`
      );
      console.log(
        `Video gönderiliyor: ${videoType}, boyut: ${video.size} byte`
      );

      // Video işleme için daha uzun bir zaman aşımı (10 dakika)
      const timeoutDuration = 10 * 60 * 1000; // 10 dakika

      // AbortController oluştur
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), timeoutDuration);

      // İlerleme durumu için güncelleme
      const progressInterval = setInterval(() => {
        setError((prev) => {
          const dots = prev.endsWith("...")
            ? ""
            : prev.endsWith("..")
            ? "..."
            : prev.endsWith(".")
            ? ".."
            : ".";
          return `Video işleniyor (${videoType})${dots} Bu işlem birkaç dakika sürebilir`;
        });
      }, 1000);

      const response = await fetch("http://localhost:5000/process-single", {
        method: "POST",
        body: formData,
        signal: controller.signal,
      });

      // Zamanlayıcıları temizle
      clearTimeout(timeoutId);
      clearInterval(progressInterval);

      if (!response.ok) {
        const errorText = await response.text();
        console.error(
          `API hatası: ${response.status} ${response.statusText}`,
          errorText
        );
        throw new Error(
          `Video işleme hatası: ${response.status} ${response.statusText} - ${errorText}`
        );
      }

      console.log(`API yanıtı alındı: ${videoType}`);
      const data = await response.json();
      console.log(`API yanıt verisi:`, data);

      // Durak bazlı sonuçları kontrol et
      if (data.stops && videoType === "exiting1") {
        setStopResults(data.stops);
      }

      setCount(data.count);
    } catch (err) {
      console.error("Video işleme hatası:", err);

      // Daha detaylı hata mesajları
      if (err.name === "TypeError" && err.message.includes("Failed to fetch")) {
        setError(
          "Sunucuya bağlanılamadı. Backend sunucusunun çalıştığından emin olun (http://localhost:5000)."
        );
      } else if (err.name === "AbortError") {
        setError(
          "İstek zaman aşımına uğradı. Video dosyası çok büyük olabilir veya işlem çok uzun sürdü."
        );
      } else if (err.message.includes("NetworkError")) {
        setError("Ağ hatası oluştu. İnternet bağlantınızı kontrol edin.");
      } else if (err.message.includes("413")) {
        setError("Video dosyası çok büyük. Daha küçük bir dosya deneyin.");
      } else {
        setError(`Video işleme hatası: ${err.message}`);
      }
    } finally {
      setLoading(false);
    }
  };

  // Calculate total exiting passengers
  const totalExiting = exitingCount1 + exitingCount2;

  return (
    <div className="passenger-counter">
      <h1>Toplu Taşıma Yolcu Sayım Sistemi</h1>

      {/* Backend durum göstergesi */}
      <div className={`backend-status ${backendStatus}`}>
        Backend Durumu:{" "}
        {backendStatus === "online"
          ? "Çevrimiçi"
          : backendStatus === "offline"
          ? "Çevrimdışı"
          : backendStatus === "error"
          ? "Hata"
          : "Kontrol Ediliyor..."}
      </div>

      {error && <div className="error">{error}</div>}

      <div className="video-upload-container">
        <div className="video-section">
          <h2>Binen Yolcu Videosu (Ön Kapı)</h2>
          <input
            type="file"
            accept="video/*"
            onChange={(e) => handleVideoChange(e, setBoardingVideo)}
          />
          <p className="file-name">
            {boardingVideo ? boardingVideo.name : "Video seçilmedi"}
          </p>
          <button
            onClick={() =>
              processVideo(boardingVideo, setBoardingCount, "boarding")
            }
            disabled={loading || !boardingVideo}
          >
            {loading ? "İşleniyor..." : "Yükle & İşle"}
          </button>
        </div>

        <div className="video-section">
          <h2>İnen Yolcu Videosu 1 (Durak Bazlı Analiz)</h2>
          <input
            type="file"
            accept="video/*"
            onChange={(e) => handleVideoChange(e, setExitingVideo1)}
          />
          <p className="file-name">
            {exitingVideo1 ? exitingVideo1.name : "Video seçilmedi"}
          </p>
          <button
            onClick={() =>
              processVideo(exitingVideo1, setExitingCount1, "exiting1")
            }
            disabled={loading || !exitingVideo1}
          >
            {loading ? "İşleniyor..." : "Yükle & İşle (Durak Bazlı)"}
          </button>
        </div>

        <div className="video-section">
          <h2>İnen Yolcu Videosu 2 (Arka Kapı)</h2>
          <input
            type="file"
            accept="video/*"
            onChange={(e) => handleVideoChange(e, setExitingVideo2)}
          />
          <p className="file-name">
            {exitingVideo2 ? exitingVideo2.name : "Video seçilmedi"}
          </p>
          <button
            onClick={() =>
              processVideo(exitingVideo2, setExitingCount2, "exiting2")
            }
            disabled={loading || !exitingVideo2}
          >
            {loading ? "İşleniyor..." : "Yükle & İşle"}
          </button>
        </div>
      </div>

      <div className="results-container">
        <h2>Sayım Sonuçları</h2>
        <div className="results-grid">
          <div className="result-item">
            <h3>Binen Yolcu Sayısı</h3>
            <p className="count">{boardingCount}</p>
          </div>
          <div className="result-item">
            <h3>Durak Bazlı İnen Yolcu</h3>
            <p className="count">{exitingCount1}</p>
          </div>
          <div className="result-item">
            <h3>İnen Yolcu Sayısı 2</h3>
            <p className="count">{exitingCount2}</p>
          </div>
          <div className="result-item total">
            <h3>Toplam İnen Yolcu Sayısı</h3>
            <p className="count">{totalExiting}</p>
          </div>
        </div>
      </div>

      {/* Durak bazlı sonuçlar */}
      {stopResults.length > 0 && (
        <div className="stops-container">
          <h2>Durak Bazlı İniş Raporu</h2>
          <div className="stops-table">
            <div className="table-header">
              <div className="header-cell">Durak Adı</div>
              <div className="header-cell">Planlanan Saat</div>
              <div className="header-cell">Video Saati</div>
              <div className="header-cell">İnen Yolcu</div>
            </div>
            {stopResults.map((stop, index) => (
              <div key={index} className="table-row">
                <div className="table-cell">{stop.stop_name}</div>
                <div className="table-cell">{stop.scheduled_time}</div>
                <div className="table-cell">{stop.video_time}</div>
                <div className="table-cell">{stop.passengers_alighted}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default PassengerCounter;
