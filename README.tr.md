# css-state-prep (Türkçe özet)

> **Yapay zekâ kullanım beyanı.** Bu, insan yönlendirmeli bir yapay zekâ bilimi çalışmasıdır. Arama
> motoru, kod tanımları, devreler ve bu belgeler, Ata Önder'in yönlendirmesiyle Claude yapay zekâ
> ajanları (Anthropic; Claude Fable 5.2 ve Claude Sonnet 5.5, Claude Code içinde) tarafından
> üretildi. Problemi seçen, kapsamı ve durma kurallarını belirleyen, neyin yayımlanacağına karar
> veren kişi Ata Önder'dir. Çalışmanın hiçbir bölümü hakem değerlendirmesinden geçmedi. Her devre bu
> depodaki üç bağımsız programla sınanabilir; yani ajanlara ya da yazara güvenmeniz gerekmez.

Bu belge bir özettir. Ayrıntılar, kullanım ve kaynakların tamamı için İngilizce
[`README.md`](README.md) dosyasına bakın.

## Ne bu

**CSS kuantum hata düzeltme kodlarının mantıksal sıfır durumunu en az CNOT kapısıyla hazırlayan
devreleri arayan** bir araç ve bu araçla bulunmuş, 7 ile 144 kübit arasındaki 18 kod için 25
doğrulanmış devre.

## Ne bulundu

Yayımlanmış hiçbir CNOT sayısını geçmiyor.

- En iyi değeri kanıtlanmış on küçük kodun hepsinde tam olarak o değeri buluyor ve hiçbirinde daha
  az kapı vermiyor.
- Yedi büyük kodda, farklı bir yöntemle, yayımlanmış en iyi sayılarla aynı sayılara ulaşıyor.
- Bir kodda (108 kübitlik iki değişkenli bisiklet kodu) yayımlanmış en iyiden üç kapı geride.
- Yayımlanmış bir sayısını bulamadığımız üç kod için ilk üst sınırları veriyor.

## Problem

Bir CSS kodunun X denetim matrisi `H_X`, rütbesi `r`, kübit sayısı `n` olsun. Mantıksal `|0…0_L>`
durumu, `H_X`'in satır uzayı üzerindeki düzgün süperpozisyondur.

Devre modeli ("önce Hadamard, sonra CNOT"): `r` kübit `|+>` durumunda, kalan `n − r` kübit `|0>`
durumunda başlar; ardından herhangi iki kübit arasında CNOT kapıları uygulanır. Yardımcı kübit,
ölçüm ya da başka kapı yoktur. Amaç CNOT sayısını en aza indirmektir. Derinlik raporlanır ama
eniyilenmemiştir.

## Sonuçlar

Sayılar CNOT sayısıdır; "bizim" sütunu sayı/derinlik biçimindedir. `*`, bu modelde en iyi olduğu
Gülebay tarafından kanıtlanmış sayıları gösterir. Bizim sayılarımızın tümü sezgisel aramayla
bulunmuş üst sınırlardır. Arama süreleri ve taban değerlerle birlikte tam tablo
[`results/TABLE.md`](results/TABLE.md) dosyasındadır; köşeli parantezli kaynak numaraları
[`REFERENCES.md`](REFERENCES.md) dosyasına aittir.

| Kod | Yayımlanmış en iyi | Bizim | |
|---|---|---|---|
| Steane [[7,1,3]] | 8* | 8/3 | eşit |
| Shor [[9,1,3]] | 8* | 8/4 | eşit |
| Döndürülmüş yüzey [[9,1,3]] | 8* | 8/3 | eşit |
| Carbon [[12,2,4]] | 16* | 16/4 | eşit |
| Dörtyüzlü / Reed–Muller [[15,1,3]] | 22* (\|+_L> için 23*) | 22/5 (23/5) | eşit |
| Hamming [[15,7,3]] | 22* | 22/5 | eşit |
| Renk 4.8.8 [[17,1,5]] | 23* | 23/4 | eşit |
| Renk 6.6.6 [[19,1,5]] | 27* | 27/5 | eşit |
| Döndürülmüş yüzey [[25,1,5]] | 28* | 28/5 | eşit |
| Hamming [[31,21,3]] | 52* | 52/7 | eşit |
| Golay [[23,1,7]] | 43, derinlik 6 | 43/14 | sayı eşit, derinlik kötü |
| Renk 4.8.8 [[31,1,7]] | 45 | 45/6 | eşit |
| Renk 6.6.6 [[37,1,7]] | 57 | 57/8 | eşit |
| İki değişkenli bisiklet [[72,12,6]] | 150 | 150/17 | eşit |
| İki değişkenli bisiklet [[108,8,10]] | 252 | 255/35 | 3 fazla |
| İki değişkenli bisiklet [[144,12,12]] | 330 | 330/37 | eşit |
| Kuadratik kalan [[47,1,11]] | bulunamadı | 119/30 | ilk üst sınır |
| Döndürülmüş yüzey [[49,1,7]] | bulunamadı | 60/9 | ilk üst sınır |
| Renk 4.8.8 [[49,1,9]] | bulunamadı | 74/9 | ilk üst sınır |

## Sonuçlar nasıl okunmalı

- **Hiçbir sayı yayımlanmış bir sayıyı geçmiyor.** Tablonun değeri bağımsız teyittir: farklı bir
  yöntem, en iyi olduğu kanıtlanmamış kodlar dahil, Gülebay'ın sayılarıyla aynı sayılara ulaşıyor.
- **"Bulunamadı", yok demek değildir.** Aralık 2026'da yaptığımız kısa bir kaynak taramasında bu üç
  kod için karşılaştırılabilir bir sayı bulamadık. Bildiğimiz yayımlanmış sayılar, doğrulama
  kübitleri kullanan hata toleranslı şemalar içindir ve karşılaştırılamaz.
- **[[47,1,11]] büyük olasılıkla en iyi değil.** Motor bu kodda sıfırdan başlayınca 124–131 kapı
  veriyor; 119, en iyi devrenin son kısmını yeniden çözerek ve yerel iyileştirmeyle elde edildi.
  Anlamlı bir alt sınır yok.
- **Derinlikler rekabetçi değil.** Arama yalnızca kapı sayısını küçültüyor. Golay kodu için bilinen
  en iyi devreler 5 ya da 6 katmanlıdır.
- **Kod, dosyadaki matristir.** Renk ve bisiklet kodlarının matrisleri yayımlanmış tariflerden
  yeniden kuruldu; `codes/` altındaki her dosya kaynağını ve bir güven notunu belirtir. Sayılarımızın
  yayımlanmış sayılarla örtüşmesi bunların aynı kodlar olduğunu düşündürür ama kanıtlamaz.
- **Dahil edilmeyenler.** Doherty ve arkadaşlarının makalesindeki [[36,8,6]], [[42,12,5]],
  [[48,6,8]], [[64,12,8]] ve [[80,8,10]] kodları. Makale yalnızca parametreleri verdiği için kodlar
  belirlenemedi; aynı parametreli başka kodları onların yerine koymadık.

## Yöntem

Devre tersten aranır. Her kübit bir üreteç matrisinin bir sütununu taşır; ters yöndeki bir kapı bir
sütunu ötekine ekler; hedef `n − r` sütunu sıfırlamaktır. Kapı başına bir düzey ilerleyen bir ışın
araması, kodun bütün kod sözcükleri üzerinden hesaplanan `log Σ x^ağırlık` potansiyeliyle
yönlendirilir. Küçük kodlarda bu tam olarak, büyük kodlarda MacWilliams özdeşliği üzerinden dual
kodun hafif sözcükleriyle yaklaşık olarak hesaplanır.

Devre modeli, `|0_L>` ile `|+_L>` devreleri arasındaki ikilik ve ayar denetiminde kullanılan
kanıtlanmış en iyi değerler Tolga Mert Gülebay'ın çalışmasına aittir. O çalışmadan ya da atıf
yapılan başka bir çalışmadan kod alınmamıştır.

## Kullanım ve doğrulama

Gerekenler: OpenMP destekli bir C++ derleyicisi (g++ ile sınandı), Python 3, `numpy` ve `stim`.

    cd engine
    mkdir -p build
    g++ -O3 -march=native -fopenmp -o build/cssprep cssprep.cpp
    python -m pip install numpy stim
    python prep.py ../codes/n31_k1_d7_color488.json --W 2000 --x 0.6,0.7 --mode 1 --L 8 --budget 120

Bütün sonuçları bağımsız olarak yeniden sınamak için:

    python tools/recheck_independent.py

Üç denetleyici birbirinden ve arama kodundan bağımsızdır: ikisi X türü üreteçleri devreden
geçirip satır uzaylarını karşılaştırır, üçüncüsü devreyi Stim benzetimcisinde kurup hedef durumun
bütün dengeleyicilerinin beklenen değerinin +1 olduğunu sınar.

## Nasıl yapıldı

- **Yönlendirme (insan).** Ata Önder konuyu seçti, hesaplama sınırlarını ve durma kurallarını
  koydu, ayar denetimini ve bağımsız doğrulamayı şart koştu, neyin nasıl yayımlanacağına karar verdi.
- **Motor ve aramalar (yapay zekâ).** Claude Fable 5.2 ajanları motoru yazdı ve aramaları yürüttü
  (24 çekirdekli bir iş istasyonunda toplam yaklaşık iki saat).
- **Kod tanımları ve kaynakça (yapay zekâ).** Claude Sonnet 5.5 ajanları kod tanımlarını topladı ve
  doğruladı, kaynakçadaki her girdiyi asıl sayfasından denetledi.
- **Yapılmayanlar.** C++ kodunu satır satır okuyan bir insan olmadı. Alt sınır hesaplanmadı. Kaynak
  taraması kısaydı. Hiçbir şey hakem değerlendirmesinden geçmedi.

Bir hata bulursanız lütfen bir issue açın; bkz. [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Lisans

MIT; bkz. [`LICENSE`](LICENSE).
