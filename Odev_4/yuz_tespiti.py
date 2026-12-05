import cv2
import time

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
cap = cv2.VideoCapture(0) # 0: Bilgisayar kamerası

merkez_noktalar = []      # Son 60 merkez noktasını tutan liste
baslangic_zamani = None   # Yüzün ilk tespit edildiği an
gecen_sure = 0.0          # Yüzün ekranda kalma süresi 
devam = True

while devam:
    success, img = cap.read()   # success: Okuma başarılıysa True kamera bağlantısı kesildiyse veya video bittiyse False döner
    if not success:     # kare okunamazsa (success == False) boş görüntüyü işlememek için döngüyü sonlandırır
        devam = False
    else:
        genislik = img.shape[1]
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) #goruntuyu gri tona çevirir. Haar Cascade parlaklik farklarıyla çalıştığı ve işlem yükü 3 kat azaldigi için gereklidir
        faces = face_cascade.detectMultiScale(img_gray, 1.1, 5) # gri görüntüde yüz taraması yapar. her yüz için [x, y, w, h] (sol üst köşe, genişlik, yükseklik), yüz yoksa () döndürür
                                                                # 1.1 (scaleFactor) farklı mesafelerdeki yüzleri yakalamak için görüntüyü her adımda %10 küçültür
                                                                # 5 (minNeighbors) yanlış tespitleri azaltmak için bir bölgede en az 5 çakışan dikdörtgen bulunmasını şart koşar
        if len(faces) > 0:
           
            x, y, w, h = faces[0]
            en_buyuk_alan = w * h
            for (fx, fy, fw, fh) in faces: #birden fazla tespit olursa en büyük yüzü seçme
                if fw * fh > en_buyuk_alan:
                    x, y, w, h = fx, fy, fw, fh
                    en_buyuk_alan = fw * fh
            
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)  #yüz etrafına bounding box çizme

            #bounding box merkez koordinatlarını hesaplama
            merkez_x = x + (w // 2)
            merkez_y = y + (h // 2)
            
            cv2.circle(img, (merkez_x, merkez_y), 4, (0, 0, 255), cv2.FILLED)   #merkez noktayı işaretleme

            #sol üst köşeye merkez koordinatlarını yazdırma
            koordinat_metni = f"Merkez: ({merkez_x}, {merkez_y})"
            cv2.putText(img, koordinat_metni, (10, 30), cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 255), 2)

            # merkez noktayı listeye ekleme ve sadece son 60 noktayı saklama
            merkez_noktalar.append((merkez_x, merkez_y))
            if len(merkez_noktalar) > 60:
                merkez_noktalar.pop(0)
            #sayaç mekanizması ilk tespitte başla yüz kaldıkça süreyi güncelle
            if baslangic_zamani is None:
                baslangic_zamani = time.time()
            gecen_sure = time.time() - baslangic_zamani

        else:
            #yüz kamera açısından kaybolduğunda sayacı sıfırlama
            baslangic_zamani = None
            gecen_sure = 0.0
            merkez_noktalar.clear() #yüz kaybolduğunda hareket izinin silinmesi
            cv2.putText(img, "Merkez: Tespit Yok", (10, 30), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 2)
        #merkez noktaları birleştirme
        for i in range(1, len(merkez_noktalar)):
            cv2.line(img, merkez_noktalar[i - 1], merkez_noktalar[i], (255, 0, 0), 2)
       #sağ üst köşeye tespit süresini yazdırma
        sure_metni = f"Sure: {gecen_sure:.2f} sn"
        cv2.putText(img, sure_metni, (genislik - 150, 30), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 255), 2)

        # Çerçeveyi ekranda gösterme
        cv2.imshow("Yuz Takip Uygulamasi", img)

        #q tuşuna basıldığında döngüyü sonlandırma
        if cv2.waitKey(1) & 0xFF == ord('q'):
            devam = False

#kamerayı serbest bırakma ve pencereleri kapatma
cap.release()
cv2.destroyAllWindows()