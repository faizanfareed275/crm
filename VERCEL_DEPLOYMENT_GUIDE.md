# Vercel پر CRM App کو Deploy کرنے کی مکمل ہدایت

## Step 1: GitHub پر Repository Push کریں

اگر ابھی GitHub میں نہیں ہے:

```powershell
git init
git add .
git commit -m "Initial commit - CRM app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/crm.git
git push -u origin main
```

اگر پہلے سے ہے تو:
```powershell
git add .
git commit -m "Ready for Vercel deployment"
git push -u origin main
```

--- 

## Step 2: PostgreSQL Database Setup کریں

آپ کو ایک production-ready database کی ضرورت ہے۔ تین آپشن ہیں:

### آپشن A: Neon (Recommended - بہترین اور Free)
1. https://console.neon.tech پر جائیں
2. GitHub سے Sign up کریں
3. نیا Project بنائیں
4. Database نام دیں
5. Connection string کاپی کریں (اس طرح نظر آئے گا):
   ```
   postgresql://user:password@host/dbname
   ```
6. یہ string محفوظ رکھیں - Step 4 میں چاہیے گا

### آپشن B: Railway.app
1. https://railway.app پر جائیں
2. GitHub سے Sign up کریں
3. نیا Project بنائیں
4. PostgreSQL plugin add کریں
5. Connection URL کاپی کریں

### آپشن C: ElephantSQL
1. https://www.elephantsql.com پر جائیں
2. Sign up کریں
3. Free tier میں database بنائیں
4. URL کاپی کریں

---

## Step 3: Vercel پر Project بنائیں

1. https://vercel.com پر جائیں
2. GitHub سے Sign up یا Login کریں
3. اگر پہلے سے account ہے تو dashboard میں جائیں
4. **"Add New"** → **"Project"** پر کلک کریں
5. اپنا CRM GitHub repository select کریں
6. **"Import"** پر کلک کریں
7. Framework: Auto-detected ہونا چاہیے
8. **"Deploy"** پر کلک کریں

(یہ deployment فیل ہو سکتی ہے اگلے steps میں ٹھیک کریں گے)

---

## Step 4: Environment Variables Vercel میں سیٹ کریں

1. Vercel dashboard میں اپنا project کھولیں
2. **"Settings"** tab میں جائیں
3. **"Environment Variables"** سیکشن میں جائیں
4. یہ variables add کریں:

```
DATABASE_URL = postgresql://user:password@host/dbname
SESSION_SECRET = any_random_32_character_string_here
FLASK_ENV = production
MAIL_SERVER = smtp.gmail.com
MAIL_PORT = 587
MAIL_USE_TLS = true
MAIL_USERNAME = your_email@gmail.com
MAIL_PASSWORD = your_app_password_from_gmail
MAIL_DEFAULT_SENDER = noreply@yourcrm.com
```

### Gmail App Password حاصل کرنے کا طریقہ:
1. Gmail account میں جائیں: https://myaccount.google.com
2. **"Security"** میں جائیں
3. **2-Step Verification** enable کریں (اگر نہیں ہے)
4. دوبارہ Security میں جائیں
5. **"App passwords"** ڈھونڈیں
6. Select app: Mail
7. Select device: Windows Computer
8. 16 character password ملے گا
9. وہ copy کر کے MAIL_PASSWORD میں paste کریں

---

## Step 5: Vercel Configuration فائل ٹھیک کریں

آپ کا `vercel.json` یہ ہونا چاہیے:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/static/(.*)",
      "dest": "/app/static/$1"
    },
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ],
  "env": {
    "FLASK_ENV": "production"
  }
}
```

---

## Step 6: requirements.txt میں Gunicorn شامل ہے؟

`requirements.txt` میں یہ ہونا ضروری ہے:

```
gunicorn==23.0.0
```

اگر نہیں ہے تو اسے شامل کریں۔

---

## Step 7: Deploy کریں دوبارہ

1. Vercel dashboard میں **"Deployments"** tab میں جائیں
2. **"Redeploy"** پر کلک کریں (یا git میں کوئی بھی change push کریں)
3. Deployment شروع ہوگی
4. Build لاگز دیکھیں - کوئی error ہو تو نظر آئے گی

اگر deployment successful ہے تو اگلے steps میں جائیں۔

---

## Step 8: Database کو Initialize کریں

### طریقہ 1: Local سے (اگر DATABASE_URL access ہو)

```powershell
# Environment variable set کریں
$env:DATABASE_URL = "postgresql://user:password@host/dbname"
$env:FLASK_ENV = "production"

# Database initialize کریں
python -c "
from app import create_app
from app.extensions import db
from app.models import *

app = create_app('production')
with app.app_context():
    db.create_all()
    print('Database tables created successfully!')
"
```

### طریقہ 2: Vercel سے (API endpoint کے ذریعے)

اگر database initialization API endpoint چاہیے تو [api/index.py](api/index.py) میں یہ route add کریں:

```python
@app.route("/api/init-db", methods=["POST"])
def init_db():
    from flask import request
    
    # Security check
    if request.headers.get('Authorization') != 'Bearer YOUR_SECRET_TOKEN':
        return {"error": "Unauthorized"}, 401
    
    if os.environ.get("FLASK_ENV") != "production":
        return {"error": "Not allowed in non-production"}, 403
    
    try:
        db.create_all()
        return {"message": "Database initialized successfully!"}, 200
    except Exception as e:
        return {"error": str(e)}, 500
```

پھر Postman یا curl سے یہ command چلائیں:

```powershell
$headers = @{
    "Authorization" = "Bearer YOUR_SECRET_TOKEN"
}
Invoke-WebRequest -Uri "https://your-app.vercel.app/api/init-db" -Method POST -Headers $headers
```

---

## Step 9: Testing کریں

1. Vercel deployment URL کھولیں:
   ```
   https://your-app.vercel.app
   ```

2. یہ چیزیں ٹیسٹ کریں:
   - [ ] Login page لوڈ ہو رہا ہے
   - [ ] CSS اور JS لوڈ ہو رہی ہے
   - [ ] Database سے data fetch ہو رہا ہے
   - [ ] Login کریں (اگر demo user ہو)

---

## Step 10: Custom Domain سیٹ کریں (Optional)

1. Vercel dashboard میں **"Settings"** → **"Domains"** میں جائیں
2. اپنا domain add کریں
3. DNS settings اپڈیٹ کریں (Vercel بتائے گا کیسے)

---

## اہم نکات اور Troubleshooting

### 1. DATABASE_URL میں `postgres://` کو `postgresql://` سے replace کریں
```
# غلط
DATABASE_URL = postgres://user:password@host/dbname

# صحیح
DATABASE_URL = postgresql://user:password@host/dbname
```

### 2. اگر Static files (CSS/JS) load نہیں ہو رہی:
- Vercel deployment logs میں دیکھیں
- `vercel.json` میں `/static/` route اضافی ہے

### 3. اگر Database tables نہیں بن رہے:
```powershell
# Local سے database initialize کریں:
$env:DATABASE_URL = "your_production_url"
python run.py
python -c "from app import create_app; from app.extensions import db; app = create_app(); app.app_context().push(); db.create_all()"
```

### 4. اگر Email نہیں بھیجی جا رہی:
- MAIL_USERNAME اور MAIL_PASSWORD دوبارہ check کریں
- Gmail App Password استعمال کر رہے ہیں (regular password نہیں)
- MAIL_PORT = 587 ہونی چاہیے

### 5. Vercel Logs دیکھنے کے لیے:
```powershell
# Vercel CLI install کریں
npm install -g vercel

# Login کریں
vercel login

# Logs دیکھیں
vercel logs
```

---

## Final Checklist قبل Production

- [ ] GitHub پر تمام code committed ہے
- [ ] Environment variables Vercel میں سیٹ ہیں
- [ ] Database URL صحیح ہے (postgresql:// سے شروع)
- [ ] requirements.txt میں gunicorn ہے
- [ ] vercel.json صحیح configured ہے
- [ ] Database tables initialize ہو گئی ہیں
- [ ] Login page کام کر رہا ہے
- [ ] Static files لوڈ ہو رہی ہیں

---

## مسائل کے لیے Support

اگر کوئی مسئلہ ہو تو یہ logs دیکھیں:

1. **Vercel Dashboard** → اپنا project → **Deployments** tab
2. اپنی latest deployment کلک کریں
3. **Build Logs** دیکھیں
4. اگر ابھی build ہو رہی ہے تو **Function Logs** میں production errors دیکھیں

---

## Database Backup لینا (اہم!)

اپنے database کو regular backup لیں:

```powershell
# Neon سے backup download کریں یا
# ElephantSQL panel سے backup restore option استعمال کریں
```

---

**یہ تمام steps complete کرنے میں 15-20 منٹ لگیں گے۔**
**اگر کہیں اٹکیں تو error message share کریں۔**
