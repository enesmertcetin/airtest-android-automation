<?php
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST');
header('Access-Control-Allow-Headers: Content-Type');

// Veritabanı bağlantı bilgileri
$servername = "localhost";
$username = "root";          // Veritabanı kullanıcı adınız
$password = "123456789";              // Veritabanı şifreniz
$dbname = "s20";              // Veritabanı adı

$response = array();

try {
    // POST verilerini kontrol et
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
        throw new Exception('Sadece POST metodu kabul edilir');
    }
    
    if (empty($_POST['mail']) || empty($_POST['parola']) || empty($_POST['kurtarma'])) {
        throw new Exception('Eksik veri gönderildi');
    }
    
    $mail = trim($_POST['mail']);
    $parola = trim($_POST['parola']);
    $kurtarma = trim($_POST['kurtarma']);
    
    // Email formatını kontrol et
    if (!filter_var($mail, FILTER_VALIDATE_EMAIL)) {
        throw new Exception('Geçersiz email formatı');
    }
    
    // Veritabanı bağlantısı
    $pdo = new PDO("mysql:host=$servername;dbname=$dbname;charset=utf8mb4", $username, $password);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    
    // Aynı email var mı kontrol et
    $checkStmt = $pdo->prepare("SELECT id FROM hesaplar WHERE mail = ?");
    $checkStmt->execute([$mail]);
    
    if ($checkStmt->rowCount() > 0) {
        throw new Exception('Bu email zaten kayıtlı');
    }
    
    // Insert işlemi
    $stmt = $pdo->prepare("INSERT INTO hesaplar (mail, kurtarma, parola, tarih) VALUES (?, ?, ?, NOW())");
    $result = $stmt->execute([$mail, $kurtarma, $parola]);
    
    if ($result) {
        $response['success'] = true;
        $response['message'] = 'Hesap başarıyla kaydedildi';
        $response['id'] = $pdo->lastInsertId();
        http_response_code(200);
    } else {
        throw new Exception('Veritabanına kayıt edilemedi');
    }
    
} catch (PDOException $e) {
    $response['success'] = false;
    $response['error'] = 'Veritabanı hatası: ' . $e->getMessage();
    http_response_code(500);
    
} catch (Exception $e) {
    $response['success'] = false;
    $response['error'] = $e->getMessage();
    http_response_code(400);
}

echo json_encode($response, JSON_UNESCAPED_UNICODE);
?>