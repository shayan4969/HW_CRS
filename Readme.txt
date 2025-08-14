# 📝 HW CRS Evaluator

A **requirement matching tool** that compares **Customer Binding Documents** with **Hardware CRS Documents** using **semantic similarity** (AI-powered).  
This tool helps hardware teams **quickly verify** whether all customer requirements are covered in the internal Hardware CRS, without manual line-by-line checking.

---

## 📌 Features
- 📂 Upload **Customer Binding Document** (`.txt`)
- 📂 Upload **Hardware CRS Document** (`.txt`)
- 🤖 Uses **Sentence-BERT** (`all-MiniLM-L6-v2`) for semantic similarity matching
- 🔍 Finds **best-matching** internal CRS requirement for each customer requirement
- 📊 Displays **similarity score** (0.00 – 1.00)
- ⚡ Runs locally using **Streamlit** UI

---

## 🛠 Installation

### 1️⃣ Clone the repository
```bash
git clone https://github.com/<your-username>/hw-crs-evaluator.git
cd hw-crs-evaluator


2️⃣ Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # On Linux/Mac
venv\Scripts\activate         # On Windows

3️⃣ Install dependencies
pip install -r requirements.txt


requirements.txt contains:

streamlit
sentence-transformers


🚀 Usage
1️⃣ Run the application
streamlit run app.py

2️⃣ Open in your browser

After running the command, Streamlit will provide a local URL (e.g. http://localhost:8501). Open it in your browser.

3️⃣ Upload files

Customer Binding Document: customer_requirements.txt
Example:

The system shall support PCIe Gen4 x8 interface.
The device shall operate in temperatures from -40°C to +85°C.


Hardware CRS Document: hw_crs.txt
Example:

Hardware must support PCIe Gen4 with up to 8 lanes.
Operating temperature range must be industrial grade (-40°C to 85°C).

4️⃣ View results

The tool will:

Match each customer requirement to the most relevant CRS requirement

Display a similarity score

Separate each result for clarity


⚙️ How It Works (Algorithm)

Load Model: Loads all-MiniLM-L6-v2 from Sentence-BERT.

File Upload: User uploads two .txt files.

Preprocessing: Each line is treated as a separate requirement.

Vector Encoding: Text is converted into embeddings (768-dimensional vectors).

Similarity Matching: Cosine similarity is computed between each customer requirement and all CRS requirements.

Result Selection: For each customer requirement, the CRS requirement with the highest similarity score is selected.

Display: Results are displayed in the Streamlit UI.

📊 Example Output

Customer Requirement:

The system shall support PCIe Gen4 x8 interface.

Best Match in HW CRS:

Hardware must support PCIe Gen4 with up to 8 lanes.

Similarity Score:

0.96

🧠 Technology Stack

Language: Python

UI Framework: Streamlit

NLP Model: Sentence-BERT (all-MiniLM-L6-v2)

Similarity Metric: Cosine Similarity

🔮 Future Improvements

📑 Export results as Excel/CSV

🎨 Color-code similarity scores (green = high, red = low)

📈 Show percentage coverage of customer requirements

🔍 Add "no match" alert if similarity score < threshold

🖇 Support PDF and DOCX input


