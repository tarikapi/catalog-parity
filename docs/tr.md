# Catalog Parity — Türkçe

JSON biçimindeki çeviri dosyalarının yapısal uyumunu kontrol eden, Python
standart kütüphanesiyle çalışan açık kaynak komut satırı aracı.

## Kullanım

[Tarayıcıda ücretsiz deneyin](https://tarikapi.github.io/catalog-parity/) veya PyPI üzerinden Python 3.10+ ile kurun:

```sh
pip install catalog-parity
catalog-parity locales/en.json locales/tr.json
```

Tarayıcı demosu tek dosya çiftini yerel olarak denetler; çoklu dosyalar ve otomasyon için Python CLI önerilir.

Python 3.10 veya üzeriyle, proje dizininde:

```sh
python -m catalog_parity examples/locales/en.json examples/locales
```

Hatalı örneği denemek için:

```sh
python -m catalog_parity examples/locales/en.json examples/broken.json
```

Eksik veya fazladan anahtarları, farklı JSON veri tiplerini, boş çevirileri,
dizi uzunluklarını ve basit `{name}`, `{{name}}`, `%s` yer tutucularındaki
farkları bildirir. Çevirinin dilsel kalitesini değerlendirmez; karmaşık ICU
MessageFormat yapıları henüz desteklenmez. Veriler bir sunucuya gönderilmez.

Varsayılan kip tüm anahtarları denetler. Eksik çeviriler için kaynak dildeki
metne dönüş yapan projelerde `--allow-missing` kullanılabilir. Var olan
anahtarlar, veri tipleri ve yer tutucular yine kontrol edilir.

`--format json` ile makine tarafından okunabilir rapor alınabilir. Çıktı
kodu 0 başarılı, 1 uyumsuzluk bulunmuş, 2 girdi hatası anlamına gelir.

Geliştirme ve katkı için [ana kılavuz](../README.md) ve
[katkı yönergeleri](../CONTRIBUTING.md).
