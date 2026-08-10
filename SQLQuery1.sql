CREATE DATABASE BugWiseDB;
GO

USE BugWiseDB;
GO

CREATE TABLE AnalizGecmisi (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    DosyaAdi NVARCHAR(255) NOT NULL,
    Dil NVARCHAR(50) NOT NULL,
    Skor NVARCHAR(100) NULL,
    AnalizTarihi DATETIME DEFAULT GETDATE()
);
GO
SELECT * FROM AnalizGecmisi;

USE BugWiseDB;
GO

CREATE TABLE Kullanicilar (
    KullaniciID INT IDENTITY(1,1) PRIMARY KEY,
    KullaniciAdi NVARCHAR(50) NOT NULL UNIQUE,
    Sifre NVARCHAR(50) NOT NULL,
    KayitTarihi DATETIME DEFAULT GETDATE()
);
GO

ALTER TABLE AnalizGecmisi
ADD KullaniciID INT NULL;
GO

ALTER TABLE AnalizGecmisi
ADD CONSTRAINT FK_KullaniciAnaliz FOREIGN KEY (KullaniciID)
REFERENCES Kullanicilar(KullaniciID);
GO

USE BugWiseDB;
GO

ALTER TABLE Kullanicilar 
ALTER COLUMN Sifre NVARCHAR(255) NOT NULL;
GO


CREATE TABLE HataKategorileri (
    KategoriID INT IDENTITY(1,1) PRIMARY KEY,
    KategoriAdi NVARCHAR(100) NOT NULL
);
GO


INSERT INTO HataKategorileri (KategoriAdi) VALUES ('Sözdizimi (Syntax) Hatası');
INSERT INTO HataKategorileri (KategoriAdi) VALUES ('Mantık (Logic) Hatası');
INSERT INTO HataKategorileri (KategoriAdi) VALUES ('Performans ve Optimizasyon');
INSERT INTO HataKategorileri (KategoriAdi) VALUES ('Güvenlik Açığı');
INSERT INTO HataKategorileri (KategoriAdi) VALUES ('Tanımsız / Diğer');
GO

-- 4. Analiz Geçmişi Tablosunu Kategorilerle Bağlama (Foreign Key)
ALTER TABLE AnalizGecmisi
ADD KategoriID INT NULL;
GO

ALTER TABLE AnalizGecmisi
ADD CONSTRAINT FK_KategoriAnaliz FOREIGN KEY (KategoriID)
REFERENCES HataKategorileri(KategoriID);
GO


CREATE TABLE Projeler (
    ProjeID INT IDENTITY(1,1) PRIMARY KEY,
    KullaniciID INT NOT NULL,
    ProjeAdi NVARCHAR(100) NOT NULL,
    OlusturulmaTarihi DATETIME DEFAULT GETDATE(),
    -- Kullanıcı silinirse projeleri de silinsin diye kaskad (CASCADE) ekliyoruz
    CONSTRAINT FK_KullaniciProje FOREIGN KEY (KullaniciID) 
    REFERENCES Kullanicilar(KullaniciID) ON DELETE CASCADE
);
GO

-- 2. Analiz Geçmişi Tablosunu Projelere Bağlama
ALTER TABLE AnalizGecmisi
ADD ProjeID INT NULL;
GO

ALTER TABLE AnalizGecmisi
ADD CONSTRAINT FK_ProjeAnaliz FOREIGN KEY (ProjeID)
REFERENCES Projeler(ProjeID);
GO

SELECT * FROM Kullanicilar;
SELECT * FROM AnalizGecmisi;