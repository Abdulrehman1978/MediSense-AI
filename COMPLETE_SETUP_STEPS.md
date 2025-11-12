# 🎯 Complete Setup Steps - Start to Finish

Follow these exact steps to run the Disease Symptom Checker!

---

## ✅ Prerequisites (Check First!)

Before starting, verify you have:

1. **Python 3.8 or higher installed**

   Open PowerShell and type:
   ```powershell
   python --version
   ```

   Should show: `Python 3.10.x` or similar

   ❌ If not installed: Download from https://www.python.org/downloads/

2. **Internet connection** (for initial setup only)

3. **At least 3GB free disk space**

---

## 📥 STEP 1: Download the Project

You should already have the project in:
```
C:\Gen-AI_project
```

Open PowerShell and navigate there:
```powershell
cd C:\Gen-AI_project
```

Verify you're in the right place:
```powershell
dir
```

You should see files like: `app.py`, `requirements.txt`, `start_web_app.bat`, etc.

---

## 📦 STEP 2: Install Python Dependencies

In PowerShell (in the `C:\Gen-AI_project` folder), run:

```powershell
pip install -r requirements.txt
```

⏱️ **Wait 5-10 minutes** for installation to complete.

You'll see lots of text like:
```
Collecting pandas>=2.0.0
Downloading pandas-2.x.x...
Installing collected packages...
Successfully installed pandas-2.x.x ...
```

✅ **When finished**, you'll see:
```
Successfully installed [list of packages]
```

---

## 🚀 STEP 3: Run the Web App

Now simply run:

```powershell
.\start_web_app.bat
```

Or double-click the `start_web_app.bat` file in File Explorer!

---

## 🌐 STEP 4: Use the App in Your Browser

After running the script:

1. **Wait 10-30 seconds** for models to download (first time only)

2. **Browser opens automatically** at: http://localhost:8501

3. **If browser doesn't open**, manually go to: http://localhost:8501

---

## 🎮 STEP 5: Check Symptoms!

Once the app loads:

### Option A: Select Symptoms from List

1. Go to **"🔍 Symptom Checker"** tab (should be open by default)

2. Under "How would you like to enter symptoms?", select **"Select from list"**

3. Click the **dropdown** that says "Select symptoms"

4. Start typing to search (e.g., "fever")

5. Select multiple symptoms:
   - fever
   - cough
   - headache
   - fatigue

6. Click **"🔬 Analyze Symptoms"** button

7. Wait 5-15 seconds for analysis

8. **See results!**

### Option B: Try Demo Cases

1. Click the **"📊 Demo Cases"** tab

2. Click **"Analyze"** under any demo case:
   - 🦠 Fungal Infection
   - 🤧 Common Cold
   - 🍬 Diabetes Indicators

3. **See instant results!**

---

## 📊 What You'll See

After analyzing:

1. **Your Symptoms** - Listed at the top

2. **Top Matching Diseases** - Shows:
   - Disease name
   - Confidence percentage (e.g., 85%)
   - How many symptoms match
   - Urgency level (🔴 Urgent, 🟡 Moderate, 🟢 Mild)

3. **AI Medical Analysis** - Detailed explanation from the AI

4. **Precautions** - Recommended actions to take

5. **Medical References** - Sources and descriptions

---

## ⚠️ First Run Notes

### First Time Running:

When you first run the app, it will:

1. **Download lightweight models** (~360MB total)
   - Embedding model: 60MB
   - LLM model: 300MB

   Progress shows in the PowerShell window:
   ```
   Downloading model...
   Loading Hugging Face model: google/flan-t5-small
   ```

2. **Create knowledge base** from datasets
   ```
   Creating knowledge base...
   Saved to data/disease_knowledge_base.json
   ```

3. **Build FAISS index** for fast search
   ```
   Building FAISS index...
   Index built with 41 vectors
   ```

⏱️ **Total first-time setup: 5-10 minutes**

### Every Other Run:

- Loads instantly from cache (no downloads)
- Opens browser immediately
- Ready to use in 5-10 seconds!

---

## 🎯 Complete Example Workflow

Here's a full example from start to finish:

### 1. Open PowerShell
```powershell
cd C:\Gen-AI_project
```

### 2. Install dependencies (one time)
```powershell
pip install -r requirements.txt
```
Wait for completion (~5 minutes)

### 3. Run the app
```powershell
.\start_web_app.bat
```

### 4. Browser opens automatically

### 5. Wait for first-time setup (if needed)
- Models download (~5 minutes)
- Knowledge base created
- System ready!

### 6. Use the app
- Select "🔍 Symptom Checker" tab
- Choose symptoms: `fever`, `cough`, `headache`
- Click "🔬 Analyze Symptoms"
- Wait 5-10 seconds
- **See results!**

---

## 🛑 Stopping the App

To stop the server:

1. Go to the PowerShell window where the app is running

2. Press **Ctrl + C**

3. Type **Y** and press Enter if asked

4. The server stops

---

## 🔄 Running Again

After the first run, it's much simpler:

```powershell
.\start_web_app.bat
```

That's it! Browser opens in 5-10 seconds.

---

## 🆘 Troubleshooting

### Problem: "pip is not recognized"

**Solution:**
```powershell
python -m pip install -r requirements.txt
```

---

### Problem: "ModuleNotFoundError: No module named 'sentence_transformers'"

**Solution:**
```powershell
pip install -r requirements.txt
```

---

### Problem: TensorFlow/Keras errors

**Solution:** Run this before starting the app:
```powershell
$env:TRANSFORMERS_NO_TF="1"
.\start_web_app.bat
```

Or just use `.\start_web_app.bat` - it now sets this automatically!

---

### Problem: "Port already in use"

**Solution:** Something else is using port 8501. Use a different port:
```powershell
streamlit run app.py --server.port 8502
```

Then open: http://localhost:8502

---

### Problem: Browser doesn't open automatically

**Solution:** Manually open browser and go to:
```
http://localhost:8501
```

---

### Problem: "Out of memory" error

**Solutions:**
1. Close other applications
2. Restart computer
3. You're already using the lightest models!

---

### Problem: Download is slow

**This is normal!** Models are ~360MB. On slower internet:
- 10 Mbps = ~5 minutes
- 5 Mbps = ~10 minutes
- 1 Mbps = ~48 minutes

Be patient on first run!

---

## 📱 Bonus: Access from Phone/Tablet

Once the app is running on your computer:

1. Find your computer's IP address:
   ```powershell
   ipconfig
   ```
   Look for "IPv4 Address" (e.g., 192.168.1.100)

2. On your phone/tablet (connected to **same WiFi**), open browser:
   ```
   http://YOUR_IP:8501
   ```
   Example: `http://192.168.1.100:8501`

3. Use the app on your mobile device!

---

## 🎓 Quick Reference

### Commands to Remember:

```powershell
# Navigate to project
cd C:\Gen-AI_project

# Install dependencies (once)
pip install -r requirements.txt

# Run web interface
.\start_web_app.bat

# Stop the app
Ctrl + C
```

### Files to Know:

- `start_web_app.bat` - Launch web interface
- `app.py` - Web application
- `requirements.txt` - Dependencies list
- `QUICKSTART.md` - Quick start guide
- `LIGHTWEIGHT_SETUP.md` - Model info

---

## ✅ Final Checklist

Before you start:
- [ ] Python 3.8+ installed
- [ ] In correct folder (`C:\Gen-AI_project`)
- [ ] Internet connected
- [ ] 3GB free disk space

To run:
- [ ] Run: `pip install -r requirements.txt` (once)
- [ ] Run: `.\start_web_app.bat`
- [ ] Wait for browser to open
- [ ] Select symptoms
- [ ] Click "Analyze"
- [ ] See results!

---

## 🎉 Success!

You should now have:
- ✅ Web app running in browser
- ✅ Beautiful UI with tabs
- ✅ Symptom selector working
- ✅ AI analysis generating results
- ✅ 100% FREE, private, unlimited!

---

## 📞 Need More Help?

Check these files:
- **QUICKSTART.md** - Quick setup guide
- **LIGHTWEIGHT_SETUP.md** - Model details
- **STREAMLIT_GUIDE.md** - Web interface guide
- **FREE_SETUP_GUIDE.md** - Free LLM setup
- **README.md** - Full documentation

---

## 🌟 Tips for Best Experience

1. **Keep PowerShell window open** while using the app
2. **Bookmark** http://localhost:8501 for quick access
3. **Try demo cases first** to see how it works
4. **Use "Select from list"** for easiest symptom entry
5. **Read AI analysis carefully** - it's very detailed!

---

## 💡 Remember

- **First run**: ~10 minutes (downloads models)
- **Every other run**: ~10 seconds (instant!)
- **100% FREE**: No API keys, no payment
- **100% PRIVATE**: Data stays on your computer
- **100% UNLIMITED**: Use as much as you want!

---

**Enjoy your FREE AI medical diagnosis system!** 🏥✨

**Having issues?** Read the troubleshooting section above or check other guide files!
