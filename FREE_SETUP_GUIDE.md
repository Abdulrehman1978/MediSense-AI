# 100% FREE Setup Guide - No API Keys Needed!

This guide shows you how to run the Disease Symptom Checker **completely free** using local LLM models.

## Why Use Free Models?

- **No API costs** - No credit card required
- **Privacy** - Data stays on your computer
- **Unlimited usage** - No rate limits or quotas
- **Offline capable** - Works without internet (after initial setup)

---

## Option 1: Ollama (Recommended - Easiest & Fastest)

**Ollama** runs optimized local models with a simple interface. This is the **best option** for most users.

### Step 1: Install Ollama

**Windows:**
1. Download from: https://ollama.ai/download/windows
2. Run the installer
3. Ollama will start automatically

**Mac:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Download a Model

Open a terminal/command prompt and run:

```bash
# Recommended: Llama 3.2 (small, fast, good quality)
ollama run llama3.2

# Or try these alternatives:
ollama run mistral        # Mistral 7B - good balance
ollama run phi            # Microsoft Phi - very fast
ollama run llama3.1       # Llama 3.1 - larger, better quality
```

The first time you run this, it will download the model (~2-4GB). This only happens once.

### Step 3: Keep Ollama Running

Ollama needs to be running in the background. It usually starts automatically, but if not:

**Windows:** Look for Ollama in your system tray

**Mac/Linux:**
```bash
ollama serve
```

### Step 4: Run the Disease Symptom Checker

```bash
# Make sure dependencies are installed
pip install -r requirements.txt

# Run in demo mode
python main.py --demo

# Or interactive mode
python main.py --interactive

# Or single query
python main.py --symptoms "fever,cough,headache"
```

The system will **automatically detect** that Ollama is running and use it!

### Troubleshooting Ollama

**"Cannot connect to Ollama"**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not, start it
ollama serve
```

**Model not found**
```bash
# List installed models
ollama list

# Pull a model if needed
ollama pull llama3.2
```

---

## Option 2: Hugging Face Models (No Installation)

If you can't install Ollama, you can use Hugging Face models directly. They run slower but require no additional software.

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This includes `transformers` and `torch` which are needed for Hugging Face models.

### Step 2: Run with Hugging Face

```bash
# Specify huggingface provider
python main.py --demo --provider huggingface
```

**First run:** The model will download (~1-3GB). This only happens once.

**Subsequent runs:** Model loads from cache (fast).

### Choosing a Model

By default, it uses `google/flan-t5-base` (250M params, fast).

To use a different model, edit `llm_interface.py` line 188:

```python
# Faster, smaller (250MB)
model = "google/flan-t5-base"

# Better quality (780MB)
model = "google/flan-t5-large"

# Even better (1.3GB)
model = "facebook/opt-1.3b"
```

### Troubleshooting Hugging Face

**"Out of memory" error:**
- Use a smaller model (`flan-t5-base`)
- Close other applications
- Restart Python

**Slow generation:**
- Hugging Face models are slower than Ollama
- First run is slowest (downloading)
- Consider using Ollama instead

---

## Performance Comparison

| Method | Speed | Quality | Setup Difficulty | Download Size |
|--------|-------|---------|-----------------|---------------|
| **Ollama (llama3.2)** | ⚡⚡⚡ Fast | ⭐⭐⭐⭐ Excellent | 😊 Easy | ~2GB |
| **Ollama (mistral)** | ⚡⚡⚡ Fast | ⭐⭐⭐⭐ Excellent | 😊 Easy | ~4GB |
| **HF (flan-t5-base)** | ⚡⚡ Medium | ⭐⭐⭐ Good | 😊 Easy | ~1GB |
| **HF (flan-t5-large)** | ⚡ Slower | ⭐⭐⭐⭐ Excellent | 😊 Easy | ~3GB |

**Recommendation:** Use Ollama with llama3.2 for best experience!

---

## System Requirements

### Minimum:
- **RAM:** 8GB
- **Disk:** 5GB free space
- **CPU:** Modern processor (Intel i5/Ryzen 5 or better)
- **Internet:** For initial model download only

### Recommended:
- **RAM:** 16GB
- **GPU:** NVIDIA GPU with CUDA (optional, speeds up Hugging Face models)
- **Disk:** 10GB free space (for multiple models)

---

## Complete Setup Example (Windows)

```powershell
# 1. Install Ollama
# Download and install from https://ollama.ai/download/windows

# 2. Download a model
ollama run llama3.2

# 3. Clone/download the project
cd Gen-AI_project

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Run the system
python main.py --demo

# That's it! No API keys needed!
```

---

## Complete Setup Example (Mac/Linux)

```bash
# 1. Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 2. Download a model
ollama run llama3.2

# 3. Navigate to project
cd Gen-AI_project

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Run the system
python main.py --demo

# Done! Completely free!
```

---

## Switching Between Models

You can switch providers anytime:

```bash
# Use Ollama (if running)
python main.py --symptoms "fever,cough" --provider ollama

# Use Hugging Face
python main.py --symptoms "fever,cough" --provider huggingface

# Auto-detect (tries Ollama first, then Hugging Face)
python main.py --symptoms "fever,cough"
```

---

## FAQ

**Q: Do I need internet after initial setup?**
A: No! Once models are downloaded, everything runs offline.

**Q: Is this really 100% free?**
A: Yes! No API keys, no subscriptions, no hidden costs.

**Q: Which is better, Ollama or Hugging Face?**
A: Ollama is faster and easier. Use it if you can install it.

**Q: Can I use my GPU?**
A: Yes! Ollama uses GPU automatically. Hugging Face needs PyTorch with CUDA support.

**Q: How much does this cost?**
A: $0.00. Completely free!

**Q: Is the quality as good as ChatGPT?**
A: Local models like Llama 3.2 are very good, though not quite ChatGPT-4 level. But they're free and private!

**Q: Can I use both Ollama and Hugging Face?**
A: Yes! Install both and switch between them with the `--provider` flag.

---

## Need Help?

1. Check the main [README.md](README.md) for general documentation
2. Make sure dependencies are installed: `pip install -r requirements.txt`
3. Verify Ollama is running: `curl http://localhost:11434/api/tags`
4. Try Hugging Face as fallback: `python main.py --provider huggingface`

---

**Enjoy your free, private, unlimited Disease Symptom Checker!** 🎉
