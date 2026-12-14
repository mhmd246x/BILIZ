# BİLİZ — Digital Intelligence Platform

**Slogan:** Her bilginin bir izi var.  
**Project Owner & Lead Developer:** Muhammed Koç  
**Contributor:** Berke İspir  
**License:** MIT

BİLİZ is a local-first research workspace for organizing sources, recording claims,
linking evidence, reviewing textual similarities, and producing traceable reports.

## Features

- Source register with publisher, date, URL, type, and text/notes
- Claim and research-question workspace
- Explicit claim-to-source relationships
- Transparent metadata indicators (not truth or credibility verdicts)
- Basic text similarity and possible-tension review
- Opt-in public web search and import of selected public HTTPS pages
- Optional advanced AI analysis through a locally running Ollama model (no cloud API key)
- Downloadable Markdown intelligence reports
- SQLite local database
- Turkish/English-friendly content and bilingual project documentation
- Automated tests and GitHub Actions workflow

## Quick start

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Optional advanced AI

Install [Ollama](https://ollama.com/) separately, start its local service, and pull a model:

```bash
ollama pull qwen2.5:3b
```

In BİLİZ, open Claims & Analysis and choose Run AI analysis. The model runs through
the local Ollama service; source text is not sent to a cloud AI provider by BİLİZ.
Model download and inference require device storage, memory, and processing power.
If Ollama is not installed, core BİLİZ features still work.

## Public web research

Open **Web Research**, enter a query, review the public search results, then explicitly
choose which HTTPS page to fetch and save. Search results depend on the upstream search
provider and may change. Respect website terms, copyright, robots policies, and applicable
law. BİLİZ does not bypass logins or access controls.

## Run tests

```bash
pip install pytest
pytest
```

## Data and privacy

Records are stored locally in `data/biliz.db`. The application does not scrape the
web or send research content to a remote service. Back up the database yourself.
Do not enter passwords, access tokens, confidential records, or sensitive personal data.

## Important limitations

BİLİZ does **not** determine whether a claim is true. Metadata indicators only show
whether certain descriptive fields are present. Similarity and negation checks are
simple heuristics and can produce false positives or miss important contradictions.
Human review, original-source verification, dates, context, and independent corroboration
are essential. Do not use outputs as the sole basis for decisions about people.

## Project structure

```text
BILIZ/
├── app.py
├── biliz/
│   ├── analysis.py
│   ├── db.py
│   └── report.py
├── data/
│   └── samples/
├── tests/
├── .github/workflows/tests.yml
├── AUTHORS.md
├── LICENSE
├── NOTICE
├── CONTRIBUTING.md
├── SECURITY.md
└── CODE_OF_CONDUCT.md
```

## Credits

- Muhammed Koç — Project Owner & Lead Developer
- Berke İspir — Contributor

## License

MIT. See [LICENSE](LICENSE).

---

# Türkçe

## BİLİZ nedir?

BİLİZ; kaynakları kaydetmek, araştırma iddialarını düzenlemek, iddia-kaynak ilişkileri
kurmak, metinsel benzerlikleri incelemek ve kaynak izli raporlar üretmek için geliştirilmiş
yerel öncelikli bir araştırma çalışma alanıdır.

### Kurulum

Python 3.10 veya üzeri gerekir.

```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

Terminalde gösterilen yerel bağlantıyı aç (genellikle http://localhost:8501).

### Otomatik internet araştırması

**Web Research** bölümünden arama yap. Sonuçları incele ve yalnızca seçtiğin herkese açık
HTTPS sayfasını kaynak listene ekle. Arama sağlayıcısının sonuçları değişebilir; web
sitelerinin kullanım koşullarına ve telif haklarına uy.

### Gelişmiş yapay zekâ analizi

İsteğe bağlı olarak Ollama'yı kurup `ollama pull qwen2.5:3b` komutuyla yerel bir model indir.
Uygulamadaki Claims & Analysis bölümünde AI analizini başlat. Model yerel cihazda çalışır;
performans cihazın donanımına bağlıdır.

### Temel kullanım

1. **Sources** bölümünden kaynak başlığı, yayıncı, tarih, URL ve metin/not ekle.
2. **Claims & Analysis** bölümünde araştırma iddiası veya sorusu oluştur.
3. Kaynakları ilgili iddiaya bağla ve ilişki notu ekle.
4. Metadata göstergelerini ve olası metinsel gerilimleri insan değerlendirmesiyle incele.
5. Markdown raporunu indir.

### Sorumlu kullanım ve sınırlar

BİLİZ bir doğruluk motoru değildir. Kaynak metadata puanı kaynağın güvenilirliğini veya
iddianın doğruluğunu kanıtlamaz. Metin eşleştirme ve olumsuz ifade kontrolleri basit
sezgisel yöntemlerdir; hatalı eşleşmeler yapabilir veya önemli çelişkileri kaçırabilir.
Özgün kaynağı, tarihi, bağlamı ve bağımsız doğrulamayı mutlaka kontrol et. İnsanlar
hakkında profil çıkarma, hedefleme veya önemli kararlar verme amacıyla kullanma.

Veriler varsayılan olarak `data/biliz.db` dosyasında yerel tutulur. Parola, erişim anahtarı
veya gizli/özel kayıtları uygulamaya ekleme.

### Katkı ve lisans

Proje sahibi ve ana geliştirici: **Muhammed Koç**  
Katkıda bulunan: **Berke İspir**  
Lisans: **MIT License** — ayrıntılar için LICENSE dosyasına bak.
