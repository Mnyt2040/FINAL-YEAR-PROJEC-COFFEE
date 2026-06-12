 # 📱 Phone Email 2FA Setup Guide
# For Coffee Quality System

## 🎯 Goal: Receive 2FA codes on your phone via Gmail

## 📋 Step-by-Step Setup:

### Step 1: Enable Gmail App Password
1. **Open your phone's browser** or go to a computer
2. **Go to:** https://myaccount.google.com/apppasswords
3. **Sign in** with your Gmail: `ashrafmutebi891@gmail.com`
4. **Select App:** Mail
5. **Select Device:** Windows Computer
6. **Click Generate**
7. **Copy the 16-character password** (it looks like: `xxxx-xxxx-xxxx-xxxx`)

### Step 2: Configure the System
1. **Edit the batch file:** `setup_email_quick.bat`
2. **Find this line:**
   ```
   set YOUR_APP_PASSWORD=your-16-char-app-password
   ```
3. **Replace with your real app password:**
   ```
   set YOUR_APP_PASSWORD=abcd-efgh-ijkl-mnop
   ```

### Step 3: Run the Configuration
1. **Double-click:** `setup_email_quick.bat`
2. **Or run in terminal:**
   ```bash
   setup_email_quick.bat
   ```

### Step 4: Start the Application
```bash
streamlit run app.py
```

### Step 5: Test Login on Your Phone
1. **Open:** http://localhost:8501
2. **Login with:**
   - Email: `ashrafmutebi891@gmail.com`
   - Password: `Mnyt2040`
3. **Check your phone's Gmail app** for the 2FA code!
4. **Enter the 6-digit code** to complete login

## ✅ What You'll Get:
- 🔐 **Secure 2FA** with codes sent to your phone
- 📧 **Email notifications** for all login attempts
- ☕ **Full admin access** to the Coffee Quality System
- 📱 **Mobile-friendly** authentication

## 🚨 Important Notes:
- Keep your Gmail app password **secret**!
- The code **expires in 10 minutes**
- Make sure **Gmail app notifications** are enabled on your phone
- You can **reuse the app password** for future logins

## 🆘 Troubleshooting:
- **No email received?** Check spam folder
- **App password not working?** Generate a new one
- **Still seeing codes on screen?** Make sure you ran the batch file

---
**Ready to get codes on your phone? Follow the steps above! 📱**