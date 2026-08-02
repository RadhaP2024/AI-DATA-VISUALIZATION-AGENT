<div align="center">
📊 AI Data Visualization Agent
  
🤖 Ask questions. 📈 Generate insights. ⚡ Visualize data with AI.

<img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Google%20Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white">
<img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white">
<img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white">
<img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?style=for-the-badge&logo=plotly&logoColor=white">
<img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge">

<br><br>

Natural Language → AI Analysis → Python Code → Visualization

</div>

🌟 Overview

AI Data Visualization Agent is a Generative AI-powered data analysis application that allows users to upload CSV datasets and analyze them using natural language.

Users can ask questions such as:

Show customer churn distribution

Compare average revenue by region

Create a correlation heatmap

Google Gemini understands the request, generates Python analysis code, executes it on the uploaded dataset, and displays the results using an interactive Streamlit interface.

🪄 DEPLOYED APP 

https://ai-data-visualization-agent-master.streamlit.app/

✨ Features

Feature

Description

🤖 AI Analysis

Natural-language data analysis using Google Gemini

📁 CSV Upload

Upload datasets directly through the interface

💻 Code Generation

Automatically generates Python analysis code

🐼 Pandas

Data processing and statistical analysis

📈 Matplotlib

Static data visualizations

📊 Plotly

Interactive charts

🔎 Dataset Overview

Rows, columns, missing values and duplicates

⚡ Streamlit UI

Simple and interactive web interface

🛡️ Error Handling

Handles API and code-execution errors

🔄 How It Works
| Step  | Component                 | Description                                                                 |
| ----- | ------------------------- | --------------------------------------------------------------------------- |
| **1** | 📁 CSV Dataset            | User uploads a CSV dataset                                                  |
| **2** | 🐼 Dataset Loading        | CSV file is loaded into a Pandas DataFrame                                  |
| **3** | 🔎 Dataset Inspection     | Application examines rows, columns, data types, missing values, and preview |
| **4** | 💬 Natural Language Query | User asks a question about the dataset                                      |
| **5** | 🤖 Gemini AI              | Gemini understands the question using the dataset structure and sample data |
| **6** | 💻 Code Generation        | Gemini generates Python code for the requested analysis                     |
| **7** | ⚙️ Code Execution         | Generated code is executed using Pandas, Matplotlib, or Plotly              |
| **8** | 📊 Result Processing      | DataFrames, Series, analysis results, and charts are collected              |
| **9** | 🎈 Streamlit Output       | Results, visualizations, generated code, and AI explanation are displayed   |


🧰 Tech Stack

🐍 Python

🤖 Google Gemini / Google GenAI SDK

🎈 Streamlit

🐼 Pandas

📈 Matplotlib

📊 Plotly

⚙️ Installation

1. Clone the repository

git clone https://github.com/RadhaP2024/AI-DATA-VISUALIZATION-AGENT.git
cd AI-DATA-VISUALIZATION-AGENT

2. Install dependencies

pip install -r requirements.txt

Or:

pip install -U google-genai pandas matplotlib plotly streamlit

3. Run the application

streamlit run ai_data_visualisation_agent.py

Open:

http://localhost:8501

🔑 Gemini API Key

Enter your Gemini API key through the Streamlit sidebar.

Never hard-code your API key:

API_KEY = "your-real-api-key"

Do not commit API keys or sensitive files to GitHub.

💬 Example Queries

Show customer churn distribution

Find missing values

Plot sales by category

Compare average revenue by region

Show the top 10 products by sales

Create a correlation heatmap

🚀 Future Enhancements

Excel file support

SQL database integration

Automatic dashboard generation

AI-powered data cleaning

Anomaly detection

Predictive analytics

Automated report generation

Cloud deployment

Sandboxed code execution

🎓 Project Relevance

This project demonstrates practical applications of:

Generative AI • Large Language Models • Prompt Engineering • Data Science • Python • Exploratory Data Analysis • Data Visualization • Human-AI Interaction

The project aims to reduce the programming barrier in exploratory data analysis by allowing users to interact with datasets using natural language.
