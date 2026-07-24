# 🩸 Blood Work Analyzer

A production-ready, AI-powered blood work analysis tool built with **Gemini** and **LangChain**. It uses a two-stage LLM pipeline to extract and classify biomarkers from a medical blood report, then generates a personalized health summary and nutritional guidance.

Available as both a **CLI script** and an interactive **Streamlit web dashboard**.

---

## ✨ Features

- **Two-Stage LLM Pipeline**
  - **Stage 1:** Extract all biomarkers and classify each as `HIGH`, `LOW`, or `NORMAL` against reference ranges
  - **Stage 2:** Generate a clear health summary + actionable diet/lifestyle recommendations

- **Streamlit Web Dashboard**
  - 3-tab layout: Report Input → Biomarker Dashboard → Health Recommendations
  - Color-coded metric cards (🔴 High / 🔵 Low / 🟢 Normal)
  - File upload & sample report preload
  - Downloadable Markdown report
  - Configurable model and temperature via sidebar

- **CLI Script** — run offline from the terminal with full argparse support

---

## 📁 Project Structure

```
HealthAnalysis/
├── blood_work.txt            # Sample blood work report (generalized)
├── blood_work_analysis.py    # Two-stage LLM pipeline (CLI entrypoint)
├── streamlit_app/
│   └── app.py                # Streamlit web dashboard
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore patterns
└── README.md                 # You are here
```

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/HealthAnalysis.git
cd HealthAnalysis
```

### 2. Create & Activate a Virtual Environment

**Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

**macOS / Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Your API Key

Copy the example environment file and add your Gemini API key:

```bash
cp .env.example .env
```

Then open `.env` and replace the placeholder:
```
GOOGLE_API_KEY=your_gemini_api_key_here
```

> 🔑 Get your free API key at [Google AI Studio](https://aistudio.google.com/)

---

## 🖥️ Usage

### Option A: CLI Script

Run the two-stage analysis pipeline directly from the terminal:

```bash
python blood_work_analysis.py
```

**With options:**

```bash
# Specify a custom input file and output report path
python blood_work_analysis.py --file blood_work.txt --output report.md

# Choose a different Gemini model
python blood_work_analysis.py --model gemini-2.5-pro
```

**CLI Arguments:**

| Argument   | Default              | Description                          |
|------------|----------------------|--------------------------------------|
| `--file`   | `blood_work.txt`     | Path to the blood work text file     |
| `--output` | `report.md`          | Path to the output Markdown report   |
| `--model`  | `gemini-2.5-flash`   | Gemini model name                    |

---

### Option B: Streamlit Web Dashboard

Launch the interactive web UI:

```bash
streamlit run streamlit_app/app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

1. **Sidebar:** Configure your API key and Gemini model
2. **Tab 1 (📋 Blood Report Input):** Paste, upload, or load a sample report, then click "Start AI Analysis Pipeline"
3. **Tab 2 (📊 Extracted Biomarkers):** View color-coded cards for each biomarker
4. **Tab 3 (🥗 Recommendations):** Read the health summary and download the full Markdown report

---

## 🧪 Sample Blood Report

The repository includes `blood_work.txt` — a general sample report for a 48-year-old male patient with elevated lipid panel values. This is designed as a useful test case that triggers the pipeline to flag abnormal values.

---

## 🧰 Tech Stack

| Tool                   | Purpose                         |
|------------------------|---------------------------------|
| `gemini-2.5-flash`     | LLM for analysis (via Gemini)   |
| `langchain-google-genai` | LangChain Gemini integration  |
| `streamlit`            | Web dashboard UI                |
| `python-dotenv`        | Environment variable management |

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

> ⚠️ **Disclaimer:** This tool is for educational and demonstrational purposes only. It is **not** a substitute for professional medical advice. Always consult a qualified healthcare provider for interpretation of your blood work results.
