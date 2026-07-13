class Yigin:
    def __init__(self):
        self.veriler = []

    def ekle(self, veri):
        self.veriler.append(veri)

    def cikar(self):
        # Yığın boş mu diye kontrol etmeden doğrudan silmeye çalışıyor
        silinen = self.veriler.pop()
        return silinen

    def bos_mu(self):
        # Burada ölümcül bir mantık hatası var!
        # Liste doluysa True, boşsa False dönüyor. Tam tersi olmalıydı.
        if len(self.veriler) > 0:
            return True
        else:
            return False

# Test Senaryosu
y = Yigin()
y.ekle("A")
y.cikar()

# Zaten boş olan yığından bir şey çıkarmaya çalışıyoruz (Sistemi çökertecek)
y.cikar()