# ⚡ Quick Start Guide - Step by Step

Follow these simple steps to run the Disease Symptom Checker!

---

## 📋 Prerequisites

Before you start, make sure you have:
- ✅ Python 3.8 or higher installed ([Download here](https://www.python.org/downloads/))
- ✅ Internet connection (for initial setup only)
- ✅ Windows, Mac, or Linux computer

**Check Python version:**
```bash
python --version
# Should show Python 3.8 or higher
```

---

## 🎯 Choose Your Path

### Path A: Web Interface (EASIEST - Recommended!) 🌐
Beautiful browser UI, no terminal commands needed.

### Path B: Command Line (Advanced) ⌨️
Terminal-based interface for power users.

---

# Path A: Web Interface (Recommended)

## Step 1: Install Python Dependencies

Open a terminal/command prompt in the `Gen-AI_project` folder and run:

**Windows (Command Prompt or PowerShell):**
```cmd
pip install -r requirements.txt
```

**Mac/Linux:**
```bash
pip install -r requirements.txt
```

⏱️ This takes 3-5 minutes. Wait for it to complete!

---

## Step 2: Choose FREE LLM (Pick ONE)

### Option A: Ollama (Fastest & Easiest) ⚡

**Windows:**
1. Go to: https://ollama.ai/download/windows
2. Download and install Ollama
3. Ollama starts automatically
4. Open Command Prompt and run:
   ```cmd
   ollama run llama3.2
   ```
5. Wait for download to complete (first time only, ~2GB)
6. You'll see "success" - keep this window open!

**Mac:**
1. Go to: https://ollama.ai/download/mac
2. Download and install Ollama
3. Open Terminal and run:
   ```bash
   ollama run llama3.2
   ```
4. Wait for download to complete (first time only, ~2GB)
5. Keep Terminal open!

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama run llama3.2
```

### Option B: Hugging Face (No Installation) 🤗

Nothing to install! The model downloads automatically when you first run the app (~1GB).

Skip to Step 3!

---

## Step 3: Launch the Web Interface 🚀

**Windows:**
```cmd
start_web_app.bat
```
Or double-click `start_web_app.bat` file!

**Mac/Linux:**
```bash
bash start_web_app.sh
```

Or manually:
```bash
streamlit run app.py
```

---

## Step 4: Use the App! 🎉

1. **Browser opens automatically** at http://localhost:8501
   - If not, manually open: http://localhost:8501

2. **Check Provider Status** (Sidebar)
   - 🚀 Ollama (FREE - Local) = Ready!
   - 🤗 Hugging Face (FREE - Local) = Ready!

3. **Select Symptoms:**
   - Go to "🔍 Symptom Checker" tab
   - Click "Select from list"
   - Choose symptoms (e.g., fever, cough, headache)
   - Click "🔬 Analyze Symptoms"

4. **View Results:**
   - See top matching diseases
   - Read AI analysis
   - Check precautions

5. **Try Demo Cases:**
   - Go to "📊 Demo Cases" tab
   - Click any demo button
   - See instant results!

---

## ⚠️ If Something Goes Wrong

**"Provider not available":**
```bash
# Make sure Ollama is running:
ollama run llama3.2
# Keep this window open!
```

**"Port already in use":**
```bash
# Use different port:
streamlit run app.py --server.port 8502
# Then open: http://localhost:8502
```

**"Package not found":**
```bash
# Reinstall dependencies:
pip install -r requirements.txt
```

---

# Path B: Command Line Interface

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 2: Setup FREE LLM

Same as Path A, Step 2 above (choose Ollama or Hugging Face)

---

## Step 3: Run the Application

### Demo Mode (Recommended First Time):
```bash
python main.py --demo
```

This runs 3 pre-configured test cases.

### Interactive Mode:
```bash
python main.py --interactive
```

Follow the prompts to enter symptoms.

### Single Query:
```bash
python main.py --symptoms "fever,cough,headache"
```

### With Specific Provider:
```bash
# Use Ollama
python main.py --demo --provider ollama

# Use Hugging Face
python main.py --demo --provider huggingface
```

---

# 📸 Visual Guide

## What You'll See:

### Step 1 - Installing Dependencies
```
Installing dependencies...
Collecting pandas>=2.0.0
Collecting transformers>=4.30.0
...
Successfully installed!
```

### Step 2 - Starting Ollama
```
$ ollama run llama3.2
pulling manifest...
downloading...
success
```

### Step 3 - Web Interface Launch
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.1.100:8501
```

### Step 4 - Browser Opens
Beautiful web interface with:
- Clean medical-themed design
- Symptom dropdown selector
- Provider status in sidebar
- Easy-to-use tabs

---

# ✅ Quick Checklist

Before running:
- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Ollama running (`ollama run llama3.2`) OR Hugging Face installed
- [ ] In the correct folder (`Gen-AI_project`)

To run web interface:
- [ ] Run: `streamlit run app.py` or `start_web_app.bat`
- [ ] Browser opens automatically
- [ ] Select symptoms
- [ ] Click "Analyze Symptoms"
- [ ] View results!

---

# 🎯 Complete Example (Start to Finish)

## Windows - Web Interface

```cmd
# 1. Open Command Prompt in Gen-AI_project folder
cd C:\Gen-AI_project

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install and start Ollama (one time)
# Download from https://ollama.ai/download/windows
# Then run:
ollama run llama3.2

# 4. Start web app (in NEW Command Prompt window)
start_web_app.bat

# 5. Browser opens automatically!
# Select symptoms and click "Analyze"
```

## Mac/Linux - Web Interface

```bash
# 1. Open Terminal in Gen-AI_project folder
cd ~/Gen-AI_project

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install and start Ollama (one time)
curl -fsSL https://ollama.ai/install.sh | sh
ollama run llama3.2

# 4. Start web app (in NEW Terminal window)
bash start_web_app.sh

# 5. Browser opens automatically!
# Select symptoms and click "Analyze"
```

---

# 🆘 Common Questions

**Q: Do I need to pay anything?**
A: No! 100% free with Ollama or Hugging Face.

**Q: Does it work offline?**
A: Yes! After initial model download, works completely offline.

**Q: Which is better, Ollama or Hugging Face?**
A: Ollama is faster and easier. Use it if you can install software.

**Q: How much disk space needed?**
A: About 5GB (2GB for Ollama model, 2GB for Python packages, 1GB for data)

**Q: Can I use it on my phone?**
A: Yes! Open http://YOUR_COMPUTER_IP:8501 on your phone browser (same WiFi network)

**Q: Is my data private?**
A: Yes! Everything runs on your computer. No data sent anywhere (with free models).

**Q: What if I get errors?**
A: See troubleshooting section above or check [FREE_SETUP_GUIDE.md](FREE_SETUP_GUIDE.md)

---

# 🎉 That's It!

You now have a FREE, private, unlimited AI medical diagnosis system running on your computer!

**Quick commands to remember:**
- Web Interface: `streamlit run app.py`
- Command Line: `python main.py --demo`
- Keep Ollama running: `ollama run llama3.2`

**Need more help?**
- 🌐 Web Interface Guide: [STREAMLIT_GUIDE.md](STREAMLIT_GUIDE.md)
- 🆓 Free Setup Details: [FREE_SETUP_GUIDE.md](FREE_SETUP_GUIDE.md)
- 📖 Full Documentation: [README.md](README.md)

---

**Enjoy diagnosing symptoms with AI!** 🏥✨
