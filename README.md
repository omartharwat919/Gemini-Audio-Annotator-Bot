# 🤖 Gemini-Playwright Audio Annotator Bot

An advanced automation tool designed to streamline speech annotation tasks. This bot combines the power of **Google Gemini Flash AI** for deep audio analysis and **Playwright** for robust browser automation, even within complex Shadow DOM structures.

##  Key Features

* **Real-time Audio Interception**: Automatically detects and captures `.wav` or `.mp3` media streams from the browser.
* **AI-Powered Analysis**: Leverages the `gemini-flash-latest` model to analyze audio characteristics (Gender, Age, Accent, Tone, Emotion) in Egyptian Arabic.
* **Shadow DOM Support**: Custom JavaScript injection to interact with complex web elements that standard automation tools can't reach.
* **Intelligent Form Filling**: Maps AI-extracted JSON data to web forms and textareas automatically.
* **Auto-Task Lifecycle**: Handles the entire loop from audio playback to submission and page refresh for continuous operation.

##  Tech Stack

* **Language**: Python 3.x
* **Automation**: Playwright (Chromium)
* **Intelligence**: Google Generative AI (Gemini API)
* **Environment**: Dotenv for secure API management




