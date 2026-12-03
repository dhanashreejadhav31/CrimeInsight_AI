# CrimeInsight AI

**AI-Assisted Police Complaint Audio Analytics**

CrimeInsight AI is a local-first audio analytics prototype designed to help analysts review police complaint recordings more efficiently. It converts audio complaints into text, translates non-English speech into English, identifies possible complaint categories, and extracts structured investigation clues for human review.

## 1. Problem Statement

Police complaint recordings may contain important information about incidents, suspects, locations, contact details, financial losses, and immediate threats. Manually listening to lengthy recordings and identifying these details can be time-consuming.

CrimeInsight AI addresses this challenge by providing an automated audio-processing workflow that converts complaint recordings into readable transcripts and structured insights.

## 2. Project Objectives

- Transcribe complaint recordings into text.
- Detect the language spoken in the recording.
- Translate non-English speech into English.
- Identify a possible complaint category.
- Extract relevant investigation clues.
- Present detected information with supporting transcript evidence.
- Generate downloadable reports for further review.

## 3. Key Features

- **Audio Upload:** Supports WAV and MP3 recordings.
- **Multilingual Transcription:** Converts speech into text using Faster-Whisper.
- **Language Detection:** Identifies the language of the recording.
- **English Translation:** Translates non-English speech into English.
- **Complaint Classification:** Uses explainable keyword-based rules.
- **Information Extraction:** Identifies potential dates, times, contact numbers, financial losses, locations, weapon indicators, and immediate-danger indicators.
- **Evidence-Linked Results:** Displays relevant transcript excerpts with timestamps.
- **Interactive Dashboard:** Includes Overview, Intelligence, Transcript, Analytics, and Export sections.
- **Report Generation:** Supports JSON and plain-text report downloads.
- **Local Processing:** Runs inference locally after the required Whisper model has been downloaded. No external API key is required.

## 4. System Architecture and Processing Flow

**Audio Input → Speech Recognition → Language Detection → Translation → Complaint Classification → Insight Extraction → Report Generation**

### Processing Steps

1. **Audio Input:** The user uploads a WAV or MP3 complaint recording.
2. **Speech Recognition:** Faster-Whisper processes the audio and generates timestamped transcript segments while identifying the spoken language.
3. **Language Translation:** If the detected language is not English, Whisper's translation task generates an English version.
4. **Complaint Classification:** The English transcript is analyzed using predefined keywords and phrase-matching rules to determine a possible complaint category.
5. **Insight Extraction:** Text-processing techniques and regular expressions identify candidate investigation clues, including dates, times, contact numbers, financial loss amounts, possible locations, weapon indicators, and immediate-danger indicators.
6. **Evidence Association:** Detected clues are presented with relevant transcript excerpts and timestamps where available.
7. **Report Generation:** Results are displayed in the dashboard and can be downloaded as JSON or plain-text reports.

## 5. Main Logic and Implementation

| Component | Implementation |
|---|---|
| Frontend | Streamlit |
| Programming language | Python |
| Speech recognition | Faster-Whisper |
| Language detection | Whisper |
| Translation | Whisper translation task |
| Complaint classification | Keyword and rule-based matching |
| Information extraction | Regular expressions and phrase matching |
| Evidence presentation | Timestamp-linked transcript excerpts |
| Report generation | JSON and plain text |

### Complaint Classification

The prototype uses predefined crime-related keywords and phrase-matching rules to identify a possible complaint category.

This approach is transparent and easy to inspect, but it is not a separately trained machine-learning classification model. Its results depend on the predefined rules and the quality of the transcript.

### Information Extraction

The application processes the generated transcript to identify patterns associated with relevant investigation clues. Regular expressions and phrase matching are used to locate candidate values and indicators.

Extracted information is presented as potential leads rather than verified facts.

## 6. Technologies Used

- Python
- Streamlit
- Faster-Whisper
- Whisper
- Regular Expressions (Regex)
- JSON

## 7. Installation and Setup

Follow these steps to run CrimeInsight AI on your local computer.

### Prerequisites

Before starting, install:

- **Python 3.10 or 3.11**
- **Visual Studio Code**
- **Git** (if cloning the repository)
- **FFmpeg**, if required by your local audio-decoding environment
- An internet connection for the initial Whisper model download

### Step 1: Clone the Repository

Open PowerShell or the VS Code terminal and run:

```powershell
git clone https://github.com/dhanashreejadhav31/CrimeInsight_AI.git
```


### Step 2: Open the Project Folder

```powershell
cd CrimeInsight-AI
```

Open the folder in VS Code:

```powershell
code .
```

Alternatively, open VS Code and select **File → Open Folder**.

### Step 3: Create a Virtual Environment

In the VS Code terminal, execute:

```powershell
python -m venv .venv
```

This creates an isolated Python environment for the project dependencies.

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install Required Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

Wait until the installation finishes successfully.

### Step 6: Run the Streamlit Application

Execute:

```powershell
streamlit run app.py
```

### Step 7: Open the Application

Streamlit will display a local URL in the terminal, usually:

```text
http://localhost:8501
```

Open this URL in your web browser.

### Step 8: Analyse an Audio Recording

1. Open the Audio Analysis section of the application.
2. Upload a WAV or MP3 complaint recording.
3. Select the available Whisper model.
4. Start the analysis.
5. Review the detected language, transcript, and English translation where applicable.
6. Explore the predicted complaint category and extracted investigation clues.
7. Review the transcript excerpts and timestamps.
8. Download the generated JSON or plain-text report.

### Whisper Model Selection

The application uses the selected Whisper model for audio processing.

- `base`: Default model and a reasonable starting point for testing.
- `small`: Requires more resources and may provide improved transcription in some cases.
- `medium`: Requires more memory and processing time.

The selected model is downloaded when required on the first run. An internet connection is needed for this initial download. Subsequent runs can use the downloaded model locally.

Processing time depends on audio duration, model selection, and available hardware.

### Running the Project Again

After the initial setup, you do not need to reinstall dependencies every time.

Open the project folder in VS Code, activate the virtual environment, and start Streamlit:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

To stop the application, press `Ctrl + C` in the terminal.

## 8. Design Choices

- **Local-first processing:** Audio inference runs locally after model download, avoiding the need for an external transcription API.
- **Explainable classification:** Rule-based matching makes category-detection logic easier to understand and inspect.
- **Structured outputs:** Extracted clues are organized into reports rather than requiring analysts to review only raw transcripts.
- **Evidence-based review:** Transcript excerpts and timestamps help users inspect the context behind detected clues.
- **Human verification:** Extracted information and predicted categories are treated as candidates requiring analyst review.

## 9. Limitations and Future Improvements

### Current Limitations

- Keyword-based classification may miss context, slang, negation, or categories not covered by predefined rules.
- Regex-based extraction may produce false positives or miss information expressed in unexpected formats.
- Transcription quality depends on audio clarity, accents, background noise, and overlapping speakers.
- The prototype does not establish the factual accuracy of extracted information.
- Classification accuracy has not been established through evaluation against a labeled dataset.

### Future Improvements

- Develop and evaluate a more context-aware complaint classification model.
- Improve entity extraction for locations, people, dates, and other incident details.
- Build a labeled dataset to measure classification precision, recall, and overall performance.
- Add secure storage, authentication, access control, and audit logging.
- Improve scalability and processing performance for longer recordings.

## 10. Important Disclaimer

CrimeInsight AI is an experimental decision-support prototype. It is not an emergency response system, an official police record system, or a replacement for professional investigation.

All extracted information and classification results must be reviewed and verified by a human analyst. Use only sample or authorized recordings, and do not upload sensitive complaint audio to unapproved services.

