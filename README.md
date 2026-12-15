<p align="center">
  <img src="web/static/logo.svg" width="96" alt="watchtower logo">
</p>

<h1 align="center">watchtower v2</h1>

<p align="center">
  <b>Wide recon &amp; attack-surface monitoring</b> — subdomain enumeration, full DNS records + AXFR,
  HTTP probing, port scanning (naabu) and nuclei, stored in MongoDB with a local web UI.<br>
  <sub>Subdomains · DNS · HTTP · Ports · Nuclei · FastAPI · MongoDB · Jinja2 + HTMX + Pico.css</sub>
</p>

<p align="center">
  <img alt="built by AM¡N" src="https://img.shields.io/badge/built%20by-AM%C2%A1N-ff453a?style=for-the-badge">
  <img alt="python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=flat-square">
  <img alt="MongoDB" src="https://img.shields.io/badge/MongoDB-47A248?style=flat-square">
</p>

سیستم **wide recon / مانیتورینگ سطح حمله** برای باگ‌بانتی و تست نفوذ؛ نسخه‌ی گسترش‌یافته‌ی `watch_narutow`
با اسکن پورت (`naabu`)، رکوردهای کامل DNS + AXFR و یک Web UI لوکال روی `http://localhost:5050`.

> ساخته‌شده توسط **AM¡N** — لوگوی برج توکیو (🗼 Tokyo Tower) در نوار بالا، favicon و فوتر UI دیده می‌شود؛ تم تیره‌ی مینیمال با رنگ ثانویه‌ی قرمز-نارنجی.
> برای تغییر نام/لینک کافی است `AUTHOR_NAME` و `AUTHOR_URL` را در `config/.env` عوض کنی.

---

## ۱) نصب و راه‌اندازی

### از گیت‌هاب (یک‌مرحله‌ای)

```bash
git clone https://github.com/YOUR_USERNAME/watchtower-v2.git
cd watchtower-v2
./install.sh          # همه‌چیز را خودش نصب می‌کند
./run.sh              # UI را روی http://localhost:5050 بالا می‌آورد
```

`install.sh` این کارها را انجام می‌دهد (قابل اجرای مجدد؛ هر بار ابزارها را هم آپدیت می‌کند):

1. Homebrew را (روی macOS، اگر نباشد) و پکیج‌های پایه را نصب می‌کند.
2. Python 3.10+ پیدا/نصب می‌کند، `.venv` می‌سازد و `requirements.txt` را نصب می‌کند.
3. `config/.env` را از `config/.env.example` می‌سازد و `WATCH_DIR` را به پوشه‌ی پروژه تنظیم می‌کند.
4. MongoDB را نصب/روشن می‌کند (Homebrew روی macOS، یا `docker compose` اگر داکر باشد).
5. ابزارهای Go را نصب/آپدیت می‌کند: `subfinder`, `dnsx`, `httpx`, `naabu`, `nuclei`, `gau`,
   `waybackurls`, `unfurl`, `cut-cdn` (نسخه‌ی پچ‌شده) و تمپلیت‌های nuclei.

گزینه‌ها: `./install.sh --skip-tools` (بدون آپدیت ابزارها)، `--skip-mongo`، `--help`.

### نصب دستی (بدون اسکریپت)

```bash
# ۱. پایتون ۳.۱۰+ و virtualenv
python3.10 -m venv .venv && .venv/bin/pip install -r requirements.txt

# ۲. کانفیگ
cp config/.env.example config/.env     # WATCH_DIR خالی = خود پوشه‌ی پروژه

# ۳. MongoDB (یکی از دو راه)
brew tap mongodb/brew && brew install mongodb-community && brew services start mongodb-community
#   یا: docker compose -f database/docker-compose.yml up -d

# ۴. ابزارهای Go
bash scripts/install_tools.sh

# ۵. UI
./run.sh
```

### ابزارها و نسخه‌ها

همه‌ی ابزارهای بیرونی با `scripts/install_tools.sh` از آخرین نسخه (`@latest`) نصب می‌شوند و
پروژه هنگام اجرا `~/go/bin` و `.venv/bin` را ابتدای `PATH` می‌گذارد (نیازی به دست‌کاری `PATH` نیست).

| ابزار | کار | نسخه‌ی تست‌شده |
|---|---|---|
| `subfinder` | کشف ساب‌دامین passive | v2.17.0 |
| `dnsx` | resolve + رکوردهای DNS | v1.3.1 |
| `httpx` | پروب HTTP (status/title/tech/favicon) | v1.13.1 |
| `naabu` | اسکن پورت | v2.8.0 |
| `nuclei` | اسکن آسیب‌پذیری | v3.11.1 |
| `gau` + `unfurl` | URLهای Wayback/urlscan (قابل تنظیم با `GAU_PROVIDERS`) → ساب‌دامین | v2.2.4 |
| `waybackurls` | Wayback Machine | latest |
| `cut-cdn` | تشخیص IP پشت CDN | v1.0.31 (patched) |
| `dig`, `curl`, `zsh` | ابزارهای سیستمی macOS | — |

> `crtsh` اول به PostgreSQL سرویس `crt.sh` وصل می‌شود و اگر شلوغ بود (`max_client_conn`) به‌صورت خودکار HTTP API را امتحان می‌کند.
> AbuseIPDB پشت Cloudflare است و به کوکی سشن مرورگر نیاز دارد؛ `ABUSEIPDB_SESSION` یا `ABUSEIPDB_COOKIE` (مثلاً همراه `cf_clearance`) را در `config/.env` بگذار. خالی بودن آن باعث می‌شود منبع با پیام واضح رد شود، نه اینکه بی‌صدا ۰ نتیجه بدهد.
> منابع `gau` با `GAU_PROVIDERS` (پیش‌فرض `wayback,urlscan`) و `GAU_TIMEOUT` (پیش‌فرض ۱۲ ثانیه) در `config/.env` قابل تنظیم‌اند. اگر Archive.org به IP فعلی 429 بدهد یا gau خطا بدهد، دلیل آن در لاگ Run چاپ می‌شود.

### aliasهای zsh (اختیاری)

```bash
export WATCH="/PATH/TO/watchtower-v2"
alias watch_ui="$WATCH/.venv/bin/python $WATCH/app.py"
alias watch_enum_all="$WATCH/.venv/bin/python $WATCH/enum/watch_enum_all.py"
alias watch_ns_all="$WATCH/.venv/bin/python $WATCH/ns/watch_ns_all.py"
alias watch_dns_full_all="$WATCH/.venv/bin/python $WATCH/dns/watch_dns_full_all.py"
alias watch_http_all="$WATCH/.venv/bin/python $WATCH/http/watch_http_all.py"
alias watch_ports_all="$WATCH/.venv/bin/python $WATCH/ports/watch_ports_all.py"
alias watch_nuclei_all="$WATCH/.venv/bin/python $WATCH/nuclei/watch_nuclei_all.py"
```

---

## ۲) نقشه‌ی پوشه‌ها (چی کجاست؟)

```
watchtower-v2/
├── app.py                  ورودی FastAPI: API + Web UI روی 127.0.0.1:5050
├── install.sh  🆕          نصب همه‌چیز از صفر (GitHub clone → آماده‌ی اجرا)
├── run.sh  🆕              اجرای UI (venv + PATH ابزارها + MongoDB)
├── watch.sh                اجرای کامل همه‌ی مرحله‌ها (برای cron)
├── requirements.txt        وابستگی‌های پایتون (پین‌شده، Python 3.10+)
├── scripts/  🆕
│   ├── install_tools.sh        نصب/آپدیت ابزارهای Go (آخرین نسخه)
│   └── install_cut_cdn.sh      نصب cut-cdn با پچ checkUpdate
│
├── programs/               تعریف برنامه‌ها (JSON): program_name, scopes, ooscopes
│   │                       (از UI هم قابل مدیریت است: /targets؛ JSONها در gitignore)
│   ├── watch_sync_programs.py   خواندن JSONها و ذخیره در DB
│   ├── toyota.json
│   └── icollab.json
│
├── enum/                   مرحله ۱ — کشف ساب‌دامین
│   ├── watch_crtsh.py          از دیتابیس گواهی crt.sh
│   ├── watch_subfinder.py      از منابع passive
│   ├── watch_abuseipdb.py      از abuseipdb (نیازمند کوکی سشن)
│   ├── watch_wayback.py        از Wayback Machine
│   ├── watch_gau.py            از GetAllUrls
│   ├── watch_chaos.py          از دیتاست لوکال chaos/
│   └── watch_enum_all.py       اجرای همه‌ی منابع برای همه‌ی برنامه‌ها
│
├── ns/                     مرحله ۲ — resolve و تگ‌گذاری IP
│   ├── watch_ns.py             dnsx → IP + tag (public/cdn/private)
│   ├── watch_ns_all.py
│   ├── watch_ns_static_brute.py    brute-force استاتیک (shuffledns + wordlist)
│   └── watch_ns_dynamic_brute.py   permutation با dnsgen
│
├── dns/  🆕                مرحله ۲ب — رکوردهای کامل DNS + AXFR
│   ├── watch_dns_full.py       A/AAAA/CNAME/MX/TXT/NS/SOA + zone transfer
│   └── watch_dns_full_all.py
│
├── http/                   مرحله ۳ — پروب HTTP
│   ├── watch_http.py           httpx: status, title, tech, headers, favicon
│   └── watch_http_all.py
│
├── ports/  🆕              مرحله ۳ب — اسکن پورت
│   ├── watch_ports.py          naabu روی IPهای liveهای public
│   └── watch_ports_all.py
│
├── nuclei/                 مرحله ۴ — اسکن آسیب‌پذیری
│   ├── watch_nuclei.py
│   ├── watch_nuclei_all.py
│   ├── public-config.yaml      کانفیگ/تمپلیت‌های اسکن
│   └── private_templates/      تمپلیت‌های اختصاصی (خالی)
│
├── tools/                  wrapper نازک ابزارهای بیرونی (هیچ منطق DB اینجا نیست)
│   ├── subfinder.py, crtsh.py, abuseipdb.py, wayback.py, gau.py
│   ├── dnsx.py, static_brute.py, dynamic_brute.py
│   ├── httpx.py, nuclei.py
│   ├── naabu.py  🆕
│   └── dns_records.py  🆕   dnsx چند-رکوردی + dig AXFR
│
├── utils/                  کمکی‌ها
│   ├── run_command_in_zsh.py   اجرای فرمان با zsh
│   ├── check_scope.py          چک scope (همیشه فعال)
│   ├── get_domain_name.py      روت دامنه با tldextract
│   ├── get_ip_tag.py           تشخیص CDN / private / public
│   ├── send_discord_message.py هشدار Discord
│   └── current_time.py
│
├── database/               لایه‌ی داده (MongoDB + mongoengine)
│   ├── db.py                   اتصال
│   ├── docker-compose.yml      مونگو با داکر
│   ├── models/                 Programs, Subdomains, LiveSubdomains, Http
│   │                           + Ports 🆕, DnsRecord 🆕, Runs 🆕
│   ├── services/               upsertها (+ هشدار Discord روی تغییر/جدید)
│   └── selectors/              کوئری‌های آماده (برای API و UI)
│
├── api/                    REST فقط-خواندنی (JSON یا PlainText)
│   ├── programs.py, subdomains.py, lives.py, http.py
│   ├── ports.py  🆕, dns.py  🆕, runs.py  🆕
│   └── serializers.py
│
├── web/  🆕                Web UI (Jinja2 + HTMX + Pico.css)
│   ├── routes.py               صفحات + اکشن‌های Run/Stop
│   ├── targets.py  🆕          افزودن/ویرایش/حذف برنامه از UI (+ نوشتن JSON)
│   ├── adhoc.py  🆕            ریکن تک‌دامنه‌ی موقت، جدا از تارگت‌ها
│   ├── detail.py               خواندن ردیف‌های تب‌ها (مشترک بین program و adhoc)
│   ├── runner.py               اجرای پس‌زمینه‌ی دستور + لاگ زنده + ثبت Runs
│   ├── commands.py             ساخت فرمان هر مرحله از روی اسکریپت‌های موجود
│   ├── templates/              base, index, targets, adhoc, program, runs, run_detail, changes, _log
│   └── static/                 style.css + logo.svg / favicon.svg (برند)
│
├── chaos/                  دیتاست آماده‌ی ساب‌دامین (چند هزار فایل txt — در gitignore، اختیاری)
├── config/                 config.py + .env (کلیدها/وب‌هوک/DB/نام سازنده) + .env.example
├── .venv/                  virtualenv ساخته‌شده توسط install.sh (در gitignore)
└── data/runs/              لاگ اجراهای UI (خودکار ساخته می‌شود، در gitignore)
```

---

## ۳) پایپ‌لاین (ترتیب اجرا)

```
programs  →  enum  →  ns  →  dns  →  http  →  ports  →  nuclei
   ↑          ↑       ↑      ↑        ↑        ↑         ↑
 JSONها    کشف ساب  resolve  رکورد   پروب     پورت     آسیب‌پذیری
```

- `ns` همیشه **خودِ دامنه (apex)** را هم resolve می‌کند، نه فقط ساب‌دامین‌ها؛ برای ریکن تک‌سایت و ad-hoc همین host اصلی مهم‌ترین است.
- `http` روی هر دو دسته‌ی `public` و `cdn` پروب می‌زند (سایت‌های پشت Cloudflare هم title/tech/status واقعی را برمی‌گردانند).
- `ports` فقط روی IPهای `public` اسکن می‌کند (IPهای CDN متعلق به پرووایدر هستند).
- تگ‌گذاری CDN با `cut-cdn` انجام می‌شود؛ اگر این باینری به هر دلیلی fail کند، `get_ip_tag` به‌جای کرش‌کردن کل مرحله، برمی‌گردد به تگ `public`/`private`.

> نکته: نسخه‌ی v1.0.31 از `cut-cdn` در چک آپدیت خودش panic می‌کند (وقتی صفحه‌ی GitHub در دسترس نیست). در این سیستم یک build پچ‌شده نصب شده است. اگر روزی `go install github.com/ImAyrix/cut-cdn@latest` را دوباره زدی و باینری خراب شد، مراحل بالا خودشان fallback می‌کنند و متوقف نمی‌شوند.

اجرای کامل از ترمینال (بدون وابستگی به aliasهای zsh):

```bash
./watch.sh
# یا مرحله‌به‌مرحله:
.venv/bin/python programs/watch_sync_programs.py
.venv/bin/python enum/watch_enum_all.py
.venv/bin/python ns/watch_ns_all.py
.venv/bin/python dns/watch_dns_full_all.py
.venv/bin/python http/watch_http_all.py
.venv/bin/python ports/watch_ports_all.py
.venv/bin/python nuclei/watch_nuclei_all.py
```

هر مرحله نسخه‌ی تک‌دامنه هم دارد:

```bash
.venv/bin/python enum/watch_crtsh.py example.com
.venv/bin/python ns/watch_ns.py example.com
.venv/bin/python dns/watch_dns_full.py example.com
.venv/bin/python http/watch_http.py example.com
.venv/bin/python ports/watch_ports.py example.com
.venv/bin/python nuclei/watch_nuclei.py example.com
```

اجرای دوره‌ای با cron:

```cron
0 3 * * * /PATH/TO/watchtower-v2/watch.sh >> /tmp/watchtower.log 2>&1
```

> `watch.sh` خودش `PATH` شامل `.venv/bin` و `~/go/bin` و `/opt/homebrew/bin` را تنظیم می‌کند.

---

## ۴) Web UI

`./run.sh` (یا `.venv/bin/python app.py`) → `http://localhost:5050`

| صفحه | کار |
|---|---|
| `/` | داشبورد برنامه‌ها + شمارنده‌ها + دکمه‌ی Run (مرحله یا کل پایپ‌لاین) + دکمه‌ی **↻ Update tools** |
| `/targets` 🆕 | افزودن / ویرایش / حذف برنامه‌ها از داخل UI (هم‌زمان در MongoDB و `programs/*.json`) |
| `/adhoc` 🆕 | ریکن تک‌دامنه‌ی موقت، جدا از تارگت‌ها؛ نتایج در `/adhoc/<domain>` و با یک کلیک پاک می‌شود |
| `/program/<name>` | تب‌های Subdomains / Lives / HTTP / Ports / DNS + جستجو |
| `/runs` | تاریخچه‌ی اجراها، وضعیت، exit code |
| `/runs/<id>` | لاگ زنده (هر ۲ ثانیه refresh با HTMX) + دکمه‌ی Stop |
| `/changes` | هر چیزی که در ۲۴ ساعت گذشته کشف شده (پورت/سرویس/هاست/ساب‌دامین) |
| `/docs` | مستندات تعاملی API |

نکته‌ها:

- **انتخاب مرحله‌ها با چک‌باکس**: قبل از Run، هر مرحله را جدا تیک بزن (یا Select all). مرحله‌ها همیشه به ترتیب پایپ‌لاین اجرا می‌شوند، نه ترتیب تیک زدن. اگر مرحله‌ای به داده‌ی مرحله‌ی قبل نیاز داشته باشد و آن داده موجود نباشد (و مرحله‌ی سازنده هم تیک نخورده باشد)، یک **هشدار وابستگی** زیر فرم نمایش داده می‌شود: `http` و `ports` به liveهای public نیاز دارند (خروجی `ns`) و `nuclei` به نتایج `http`.
- **انتخاب اسکوپ‌ها با چک‌باکس**: در صفحه‌ی هر برنامه، زیر مرحله‌ها لیست اسکوپ‌ها (دامنه‌های in-scope) با چک‌باکس و Select all می‌آید؛ می‌توانی فقط «این، این، این» را تیک بزنی. همان انتخاب برای دو دکمه‌ی **Run selected stages** و **Run full pipeline** اعمال می‌شود. روی داشبورد هم هر ردیف چیپ‌های اسکوپ (همیشه visible) دارد و دکمه‌ی **Run full** همان ردیف فقط اسکوپ‌های تیک‌خورده را اجرا می‌کند. اگر هیچ اسکوپی تیک نخورده باشد، دکمه‌ها غیرفعال می‌شوند و هشدار «Select at least one scope» نمایش داده می‌شود. اسکوپ‌ها هنگام ثبت Run اعتبارسنجی می‌شوند؛ اسکوپ ناشناخته `400` می‌گیرد. در لیست Runs، اسکوپ‌های انتخاب‌شده در ستون Scope ذخیره و نمایش داده می‌شوند (انتخاب همه = خالی/همه).
- **فیلترهای تب HTTP** (فقط روی نمایش، بدون اسکن مجدد): وضعیت (`200` / `2xx` / `3xx` / `4xx` / `5xx` / All)، Technology، Page title، فقط CDN، فقط نتایج ۲۴ ساعت اخیر، و جست‌وجوی دامنه/ساب‌دامین.
- **صفحه‌بندی**: ۵۰ / ۱۰۰ / ۲۰۰ / ۴۰۰ / All برای هر تب؛ فیلترها در لینک‌های صفحه‌ی بعد/قبل حفظ می‌شوند.
- **مدیریت تارگت‌ها از `/targets`**: برنامه را با نام + اسکوپ‌ها (هر خط یکی) اضافه/ویرایش/حذف کن. لازم نیست دستی JSON بسازی یا Sync بزنی — هر تغییر هم‌زمان در MongoDB و `programs/<name>.json` نوشته می‌شود (JSON برای CLI و پشتیبان می‌ماند). موقع حذف، با تیک «delete data» داده‌های جمع‌آوری‌شده هم پاک می‌شوند.
- **Ad-hoc**: در `/adhoc` یک دامنه‌ی تکی + مرحله بده؛ بدون این‌که در تارگت‌ها/داشبورد ثبت شود، همان پایپ‌لاین (enum کامل شامل crtsh/subfinder/abuseipdb/wayback/gau/chaos → ns → dns → http → ports → nuclei) روی آن اجرا می‌شود و نتایج فقط در `/adhoc/<domain>` دیده می‌شود. دامنه‌ای که اسکوپ یکی از تارگت‌هاست رد می‌شود (از صفحه‌ی خود تارگت اجرا کن). دکمه‌ی Delete همه‌ی داده‌های آن دامنه را پاک می‌کند.
- **دکمه‌ی `↻ Update tools`** بالای داشبورد: `scripts/install_tools.sh` را در پس‌زمینه اجرا می‌کند و همه‌ی ابزارهای Go (`subfinder`, `dnsx`, `httpx`, `naabu`, `nuclei`, `gau`, `waybackurls`, `unfurl`, `cut-cdn` پچ‌شده) را به آخرین نسخه آپدیت می‌کند؛ لاگ زنده در `/runs/<id>` با مرحله‌ی «Update recon tools» دیده می‌شود. هنگام اجرای یک run دیگر دکمه غیرفعال است.
- اجراها **پس‌زمینه** هستند؛ همان اسکریپت‌های CLI با پایتون پروژه (`.venv/bin/python`) صدا زده می‌شوند.
- همزمان فقط **یک run** اجرا می‌شود (جلوگیری از فشار روی منابع و rate-limit).
- لاگ هر اجرا در `data/runs/` ذخیره می‌شود.
- هر اجرا در کالکشن `Runs` ثبت می‌شود (stage، command، status، exit_code، زمان‌ها).
- اگر سرور وسط یک اجرا ری‌استارت شود، آن اجرا در استارت‌آپ `failed` علامت می‌خورد.

---

## ۵) API

همه‌ی روت‌ها فقط-خواندنی هستند. با `?json=true` خروجی JSON و در غیر این صورت PlainText
(خط‌به‌خط، مناسب pipe کردن به ابزارهای دیگر).

```
GET /api/programs/all
GET /api/subdomains/all | /domain/{d} | /program/{p}
GET /api/lives/all | /fresh | /good | /provider/{p}
GET /api/live/subdomain/{s}
GET /api/http/all | /fresh | /provider/{p}
GET /api/ports/all | /fresh | /domain/{d} | /program/{p}      🆕
GET /api/dns/all | /fresh | /domain/{d} | /program/{p} | /subdomain/{s}   🆕
GET /api/runs/all?limit=100 | /api/runs/{id}                  🆕
```

مثال:

```bash
curl -s 'http://127.0.0.1:5050/api/ports/program/toyota?json=true' | python3 -m json.tool
curl -s 'http://127.0.0.1:5050/api/subdomains/program/toyota' | httpx -silent
```

---

## ۶) داده‌ها (MongoDB)

| Collection | کلید یکتا | محتوا |
|---|---|---|
| `programs` | `program_name` | scopes / ooscopes / config (`config.adhoc=true` یعنی دامنه‌ی موقت ad-hoc، نه تارگت) |
| `subdomains` | program + subdomain | providers (منبع کشف) |
| `live_subdomains` | program + subdomain | IPها + tag (public/cdn/private) |
| `http` | program + subdomain | status, title, tech, headers, favicon, url |
| `ports` 🆕 | program + subdomain + ip + port + protocol | پورت باز |
| `dns_records` 🆕 | بدون unique (value ممکن است بزرگ باشد) | type, value, source (dnsx/axfr) |
| `runs` 🆕 | — | stage, command, status, exit_code, log_path |

هشدارهای Discord:

- ساب‌دامین جدید / live جدید / سرویس HTTP جدید
- تغییر title، status code یا favicon
- **پورت باز جدید** 🆕
- خروجی Nuclei

---

## ۷) Scope

- scope همیشه فعال است؛ فلگ خاموش‌کردن وجود ندارد.
- منطق در `utils/check_scope.py` است و در `upsert_subdomain` اعمال می‌شود.
- اسکن پورت فقط روی liveهای `public` اجرا می‌شود؛ IPهای CDN و private (که مال provider هستند)
  اسکن نمی‌شوند — هم برای کاهش نویز، هم برای رعایت محدوده‌ی برنامه.
- رکوردهای AXFR قبل از ذخیره با `is_in_scope` فیلتر می‌شوند.

---

## ۸) عیب‌یابی

| مشکل | راه‌حل |
|---|---|
| `Connection refused` در UI | MongoDB بالا نیست → `mongod --config /opt/homebrew/etc/mongod.conf --fork` |
| داکر مونگو بالا نمی‌آید | اگر `mongod` لوکال روی 27017 است، پورت اشغال است؛ یکی از این دو را انتخاب کن (لوکال یا `docker compose up -d`) |
| `naabu: command not found` | `bash scripts/install_tools.sh` (یا `./install.sh`) — پروژه خودش `~/go/bin` را به PATH اضافه می‌کند |
| `tldextract` / `requests` نبود | `.venv/bin/pip install -r requirements.txt` یا `./install.sh` |
| نصب از صفر خراب شد | `./install.sh` را دوباره اجرا کن؛ خروجی‌اش می‌گوید کدام مرحله گیر کرده |
| نسخه‌ی ابزارها قدیمی است | `./install.sh` (یا `bash scripts/install_tools.sh`) همه را به آخرین نسخه آپدیت می‌کند |
| پورت 5050 اشغال است | `lsof -i :5050` → پروسه‌ی قدیمی را ببند، یا پورت را در `app.py` عوض کن |
| AXFR همیشه refused | طبیعی است؛ اکثر سرورها zone transfer را می‌بندند. تستش هزینه‌ای ندارد |
| `crtsh` کند/خطا | اتصال مستقیم PostgreSQL به crt.sh است؛ ناپایدار بودن سرویس بیرونی است |
| هشدار Discord نمی‌آید | `WEBHOOK_URL` را در `config/.env` چک کن |

---

## ۹) حریم خصوصی

- `config/.env` شامل `WEBHOOK_URL` و اطلاعات DB است — کامیت/به‌اشتراک نگذار.
- نتایج اسکن داده‌ی حساس است؛ مخزن یا بکاپ را خصوصی نگه دار.
- `data/runs/` لاگ اجراها را نگه می‌دارد؛ در بکاپ‌ها لحاظ کن یا پاک کن.

---

## سازنده / Credit

- ساخته‌شده توسط **AM¡N**
- لوگوی ترکیبی «AM¡N × watch» و تگ «Built by AM¡N» در UI (نوار بالا، favicon، فوتر، مستندات API `/docs`).
  برای تغییر: `AUTHOR_NAME` و `AUTHOR_URL` را در `config/.env` ست کن.
- برای انتشار روی گیت‌هاب: `config/.env`، `data/`، `chaos/` و `programs/*.json` در `.gitignore` هستند
  تا کلیدها، لاگ‌ها و تارگت‌های شخصی کامیت نشوند.
