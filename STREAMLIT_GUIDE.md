# Web Interface Guide

This guide shows you how to use the **beautiful web interface** instead of the command line!

## Quick Start (3 Simple Steps)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Choose Your FREE LLM

**Option A: Ollama (Recommended)**
```bash
# Install from https://ollama.ai
ollama run llama3.2
```

**Option B: Hugging Face (Alternative)**
- No installation needed, just run the app!
- Model downloads automatically on first use

### Step 3: Launch the Web App

**Windows:**
```bash
start_web_app.bat
```

**Mac/Linux:**
```bash
bash start_web_app.sh
```

**Or manually:**
```bash
streamlit run app.py
```

The app will open in your browser at: **http://localhost:8501**

---

## Features

### 1. **Symptom Checker Tab**
- Select symptoms from dropdown (133 symptoms available)
- Or type them manually
- Get instant AI analysis
- See top matching diseases with confidence scores
- Emergency symptom detection
- Detailed AI medical analysis

### 2. **Demo Cases Tab**
- Pre-configured test cases
- One-click analysis
- See how the system works
- Try: Fungal Infection, Common Cold, Diabetes

### 3. **Browse Diseases Tab**
- Explore all 41 diseases in knowledge base
- Search and filter
- View descriptions, symptoms, and precautions
- Learn about severity levels

### 4. **Smart Provider Detection**
- Automatically detects available LLM providers
- Shows status (running/not running)
- Switch between providers easily
- Prioritizes FREE local models

---

## Screenshots

### Main Interface
- Clean, medical-themed design
- Intuitive symptom selection
- Real-time provider status
- Progress indicators

### Analysis Results
- Confidence scores with percentages
- Color-coded urgency levels
- Matching symptoms highlighted
- Precautionary measures
- AI-generated medical analysis
- Referenced medical information

### Sidebar
- Provider selection
- LLM status indicators
- Settings and options
- About information
- Disclaimers

---

## How to Use

### Entering Symptoms

**Method 1: Select from List**
1. Click "Select from list"
2. Start typing to filter symptoms
3. Select multiple symptoms
4. Click "Analyze Symptoms"

**Method 2: Type Manually**
1. Click "Type manually"
2. Enter symptoms separated by commas
3. Example: `fever, cough, headache, fatigue`
4. Click "Analyze Symptoms"

### Understanding Results

**Confidence Scores:**
- 80-100%: Very high match
- 60-79%: Good match
- 40-59%: Moderate match
- <40%: Low match

**Urgency Levels:**
- URGENT: Seek immediate medical attention
- MODERATE: Consult doctor soon
- MILD: Monitor and consult if persists

**Symptom Match:**
- Shows how many of your symptoms match each disease
- Green checkmarks indicate matching symptoms

---

## FREE Model Setup

### Ollama (Best Experience)

1. **Install Ollama**
   - Download: https://ollama.ai
   - Install and run

2. **Download Model**
   ```bash
   ollama run llama3.2
   ```

3. **Launch App**
   - Model status shows as "Ollama (FREE - Local)"
   - Ready to use!

### Hugging Face (Backup)

1. **Just Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch App**
   - Model status shows as "Hugging Face (FREE - Local)"
   - First analysis downloads model (~1GB)
   - Subsequent uses are fast

---

## Tips & Tricks

### For Best Results:
1. **Be Specific**: Select all relevant symptoms
2. **Check Emergency**: Red alerts require immediate attention
3. **Read AI Analysis**: Detailed reasoning provided
4. **Review References**: Medical sources cited
5. **Consult Doctor**: This is informational only

### Performance:
- **First Run**: Slower (loading models)
- **Subsequent Runs**: Fast (cached)
- **Ollama**: Fastest response times
- **Hugging Face**: Slower but still free

### Troubleshooting:
- **Blank Screen**: Wait for initialization
- **Error Loading**: Check provider status
- **Slow Response**: Normal for first run
- **Provider Unavailable**: Install Ollama or HF

---

## Using the Interface

### Sidebar Features:

**Provider Status:**
- Ready to use
- Not running (Ollama)
- Not installed
- Missing API key

**Settings:**
- Select active provider
- View system information
- Read disclaimers

### Main Tabs:

**Symptom Checker:**
- Primary diagnosis tool
- Full featured analysis
- AI-powered insights

**Demo Cases:**
- Quick examples
- One-click testing
- Learn how it works

**Browse Diseases:**
- Educational resource
- Search functionality
- Detailed information

---

## Customization

### Change Default Port

```bash
streamlit run app.py --server.port 8080
```

### Run on Network

```bash
streamlit run app.py --server.address 0.0.0.0
```

Then access from other devices: `http://YOUR_IP:8501`

### Dark Mode

Click on menu → Settings → Theme → Dark

---

## Mobile Friendly

The interface is responsive and works on:
- Desktop browsers
- Tablets
- Mobile phones

Access from any device on your network!

---

## Keyboard Shortcuts

- **Ctrl + K**: Clear cache and rerun
- **R**: Rerun the app
- **C**: Clear cache
- **S**: Settings menu

---

## Privacy & Security

**Your Data Stays Private:**
- All processing happens locally
- No data sent to external servers (with Ollama/HF)
- No tracking or analytics
- Completely offline capable

**With API Providers:**
- OpenAI/Anthropic send data to their servers
- Use local models for complete privacy

---

## Updates & Maintenance

### Clear Cache
```bash
streamlit cache clear
```

### Update Dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Restart App
- Press Ctrl+C in terminal
- Run start script again

---

## System Requirements

**Minimum:**
- Browser: Chrome, Firefox, Safari, Edge
- RAM: 4GB (8GB for Hugging Face)
- Internet: First-time model download only

**Recommended:**
- Modern browser (latest version)
- 8GB+ RAM
- Ollama installed
- Fast CPU/GPU

---

## Common Issues

### "Provider not available"
- **Ollama**: Make sure it's running (`ollama serve`)
- **Hugging Face**: Install transformers & torch

### "Port already in use"
- Change port: `streamlit run app.py --server.port 8502`

### "Model loading slow"
- **First run**: Normal, downloading model
- **Always slow**: Use Ollama instead

### "Analysis error"
- Check provider is running
- Restart the app
- Try different provider

---

## Learning Resources

- **Medical Disclaimer**: Always in view
- **Disease Descriptions**: Browse Diseases tab
- **Symptom Details**: Hover for tooltips
- **References**: Expand for sources

---

## Pro Tips

1. **Bookmark the URL**: http://localhost:8501
2. **Keep Ollama Running**: Background process
3. **Try Demo Cases First**: Learn the interface
4. **Read AI Analysis Carefully**: Detailed insights
5. **Use Search in Browse Tab**: Find specific diseases

---

## Need Help?

1. Check this guide
2. Review [FREE_SETUP_GUIDE.md](FREE_SETUP_GUIDE.md)
3. See [README.md](README.md)
4. Restart the app
5. Try different provider

---

**Enjoy your user-friendly, FREE MediSense AI!**

No terminal commands needed - just click and diagnose!
