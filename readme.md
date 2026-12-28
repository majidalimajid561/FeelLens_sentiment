# 🎭 Emotion Detection using Deep Learning

> A deep learning model that classifies text into human emotions using Keras and TensorFlow, trained on the `dair-ai/emotion` dataset.

**Tech Stack:** Python · TensorFlow · Keras · Hugging Face Datasets · NumPy · Pandas · Matplotlib

---

## 📌 Problem Statement

Understanding the **emotion behind text** is a core NLP task with real-world uses — customer feedback analysis, mental health monitoring, and social media moderation.

Traditional rule-based and lexicon-based systems struggle with:

- Sarcasm and context-dependent meaning
- Slang, emojis, and informal language
- Short or ambiguous sentences
- Multi-class emotional overlaps (e.g., *sad* vs *lonely*)

This project builds a **deep learning model** that learns emotional patterns directly from labeled data — removing hand-crafted rules and generalizing better across varied inputs.

---

## 💡 Project Idea

Given a piece of text (a sentence, tweet, or message), predict which **emotion** it expresses: *sadness, joy, love, anger, fear,* or *surprise*.

**Pipeline:**

1. Load the labeled emotion dataset from Hugging Face
2. Clean and tokenize the text
3. Convert tokens into padded sequences / embeddings
4. Train an emotion classification model in Keras
5. Evaluate on the held-out test set
6. Predict in real time via a simple interface

---

## 📊 Dataset

- **Source:** [Hugging Face Datasets](https://huggingface.co/datasets)
- **Dataset:** [`dair-ai/emotion`](https://huggingface.co/datasets/dair-ai/emotion)
- **Size:** ~16,000 labeled text samples
- **Classes (6):** sadness · joy · love · anger · fear · surprise
- **Splits:** train / validation / test
- **Fields:** `text` (input), `label` (integer-encoded emotion)

```python
from datasets import load_dataset

dataset = load_dataset("dair-ai/emotion")


🔍 EDA Highlights

Class imbalance: joy and sadness dominate the dataset, while love, surprise, and fear are significantly rarer → accuracy alone is misleading, so F1-score is the primary metric.

Text length: Most samples are short ([median ~__ tokens]), with a long tail of longer messages → sequences padded/truncated to [max_len] tokens.

No missing values in the text column; labels are clean and range from 0 to 5.

Label mapping: 0=sadness, 1=joy, 2=love, 3=anger, 4=fear, 5=surprise

⚙️ Modeling Approach
Preprocessing: Lowercasing, basic text cleaning, tokenization with Keras Tokenizer

Vectorization: Embedding layer ([embedding_dim] = __) + padding to [max_len] = __

Architecture: [e.g., Embedding → BiLSTM(64) → Dropout(0.3) → Dense(6, softmax)]

Training: Adam optimizer, sparse categorical cross-entropy, batch size __, __ epochs with EarlyStopping
```
## 🚀 How to Run

``` bash 
# 1. Clone the repo
git clone https://github.com/[your-username]/Emotion-Detection.git
cd Emotion-Detection

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the notebook / script
jupyter notebook notebooks/emotion_detection.ipynb

```
## 📄 License
This project is open source and available under the MIT License.

##  👤 Author
-  Majid Mehmood

- GitHub: @majidalimajid561

## ⭐ Show Your Support
If you found this project helpful, please give it a ⭐ on GitHub — it helps others discover the project!