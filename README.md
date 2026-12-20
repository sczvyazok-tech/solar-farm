# Сонячна майнінг-ферма на 16 сотках — сайт

Окремий сайт для GitHub Pages. Курси BTC/ZEC, складність мережі Bitcoin, хешрейт Zcash і курс НБУ оновлюються щогодини через GitHub Actions (джерела: mempool.space, CoinGecko, Blockchair, НБУ).

## Що в цій папці

| Файл | Призначення |
|---|---|
| `index.html` | Сам сайт |
| `update_live.py` | Бере свіжі курси й записує їх у `index.html` |
| `.github/workflows/update-live.yml` | Запускає `update_live.py` щогодини на серверах GitHub |
| `.nojekyll` | Каже GitHub Pages віддавати файли як є |

## Як розмістити (≈10 хвилин)

1. Увійдіть на github.com і створіть новий **публічний** репозиторій, наприклад `solar-farm` (кнопка **New** → Repository name → Public → **Create repository**).
2. На сторінці репозиторію натисніть **uploading an existing file**. Перетягніть у вікно файли `index.html`, `update_live.py`, `README.md` і `.nojekyll`, потім **Commit changes**.
3. Додайте файл оновлення: **Add file → Create new file**. У поле імені вставте
   `.github/workflows/update-live.yml`
   і скопіюйте вміст однойменного файлу з цієї папки. **Commit changes**.
4. **Settings → Actions → General → Workflow permissions** → оберіть **Read and write permissions** → **Save**.
5. **Settings → Pages** → Source: **Deploy from a branch**, Branch: **main**, папка **/ (root)** → **Save**.
6. Через 1–2 хвилини сайт відкриється за адресою `https://ВАШ-НІК.github.io/solar-farm/` (адресу видно там само, у Settings → Pages).
7. Перевірте оновлення: вкладка **Actions** → «Оновлення ринкових даних» → **Run workflow**. Після зеленої галочки сайт за хвилину покаже нові курси.

## Як оновлювати сайт після змін

Основна версія сторінки — `index.html` у батьківській папці (вона ж — артефакт на claude.ai). Після змін виконайте `python make_site.py` у батьківській папці: він збере свіжий `site/index.html`. Завантажте його в репозиторій замість старого (**Add file → Upload files**).

## Власний домен

Settings → Pages → **Custom domain**: впишіть домен і додайте в DNS реєстратора запис CNAME на `ВАШ-НІК.github.io`.

## Примітки

- GitHub може запускати щогодинне оновлення з затримкою 5–30 хвилин у години пікового навантаження.
- Кнопка з курсами у верхньому правому куті сайту оновлює цифри одразу, прямо з тих самих джерел.
- AI-асистента на цьому сайті немає: він працює лише у версії на claude.ai.
