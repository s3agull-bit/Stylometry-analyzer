import textstat
import mailparser
import nltk
from collections import Counter

# Download NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('taggers/averaged_perceptron_tagger')
    nltk.data.find('chunkers/maxent_ne_chunker')
    nltk.data.find('corpora/words')
except LookupError:
    nltk.download('punkt')
    nltk.download('averaged_perceptron_tagger')
    nltk.download('maxent_ne_chunker')
    nltk.download('words')
    nltk.download('punkt_tab')
    nltk.download('averaged_perceptron_tagger_eng')
    nltk.download('maxent_ne_chunker_tab')

# Sample Phishing-like Text
sample_text = """
Dear Valued Customer,
We have detected suspicious activity on your account. Please click the link below to verify your identity immediately or your account will be suspended.
Sincerely,
Bank Security Team
"""

# Sample Email Header
sample_header = """Received: from mail.bad-actor.com (mail.bad-actor.com [192.168.1.1])
        by mx.google.com with ESMTPS id 1234567890
        for <victim@example.com>; Tue, 25 Nov 2025 15:00:00 -0800 (PST)
From: "Security Team" <security@bank-verify-update.com>
To: victim@example.com
Subject: Urgent: Account Suspension Notice
Date: Tue, 25 Nov 2025 15:00:00 -0800
"""

def test_stylometry():
    print("--- Stylometry Analysis ---")
    print(f"Flesch Reading Ease: {textstat.flesch_reading_ease(sample_text)}")
    print(f"Smog Index: {textstat.smog_index(sample_text)}")
    print(f"Sentence Count: {textstat.sentence_count(sample_text)}")
    print(f"Lexicon Count: {textstat.lexicon_count(sample_text)}")

def test_nltk():
    print("\n--- NLTK Analysis ---")
    tokens = nltk.word_tokenize(sample_text)
    tags = nltk.pos_tag(tokens)
    chunks = nltk.ne_chunk(tags)
    
    print("POS Tags:", Counter([tag for word, tag in tags]))
    
    entities = []
    if hasattr(chunks, 'label'):
         entities.append(chunks.label())
    for chunk in chunks:
        if hasattr(chunk, 'label'):
            entities.append((chunk.label(), ' '.join(c[0] for c in chunk)))
            
    print("Entities:", entities)

def test_headers():
    print("\n--- Header Analysis ---")
    mail = mailparser.parse_from_string(sample_header)
    print("From:", mail.from_)
    print("Received:", mail.received)
    print("Date:", mail.date)

if __name__ == "__main__":
    test_stylometry()
    test_nltk()
    test_headers()
