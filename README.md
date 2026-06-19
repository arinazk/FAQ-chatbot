# FAQ Chatbot – Hybrid FAQ Retrieval System (E-Commerce)

## Project Overview

FAQ Chatbot is a hybrid FAQ retrieval-based chatbot system designed for answering e-commerce related questions using a combination of classical and modern natural language processing techniques.

The system integrates multiple methods, including Aho-Corasick multi-pattern matching, BM25 ranking, Levenshtein distance-based fuzzy matching, synonym expansion, and sentence transformer embeddings for semantic reranking. The chatbot is implemented using Python Flask and integrated with the LINE Messaging API through a webhook.

## Key Features

- Fast FAQ retrieval with low response latency
- Multi-keyword matching using Aho-Corasick algorithm
- BM25-based relevance ranking
- Typo correction using Levenshtein distance
- Synonym-based query expansion
- Semantic reranking using Sentence-BERT embeddings
- Context-aware query handling
- LINE Messaging API integration

## System Architecture

```
User Query  
1. Preprocessing (tokenization, stemming, normalization)  
2. Context Resolution  
3. Query Expansion (synonym and fuzzy matching)  
4. Stage 1: Lexical Retrieval  
   - Aho-Corasick matching  
   - BM25 ranking  
5. Stage 2: Semantic Reranking  
   - Sentence embeddings  
   - Cosine similarity  
6. Final answer selection  
7. Response to LINE user
```

## Project Structure

```
FAQ-chatbot/
├── app.py
├── retrieval.py
├── indexing.py
├── matching.py
├── embedding.py
├── preprocess.py
├── context.py
├── synonyms.py
├── faq.json
├── index.pkl
├── requirements.txt
└── .env (not included in repository)
```

## Installation

```bash
git clone https://github.com/yourusername/sikat-chatbot.git
cd sikat-chatbot
pip install -r requirements.txt
```

## How to Run

1. Create `.env` file:

```
LINE_CHANNEL_SECRET=your_secret
LINE_CHANNEL_ACCESS_TOKEN=your_token
```

2. Run backend:

```bash
python app.py
```

## API Endpoint

```
POST /callback (LINE Messaging API webhook)
```