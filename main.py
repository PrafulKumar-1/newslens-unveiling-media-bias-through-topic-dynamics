import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from gensim import corpora, models
import gensim

# Download required NLTK data (only needs to be done once)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)

# Sample news data (replace with your actual data loading)
data = {
    'source': ['SourceA', 'SourceB', 'SourceA', 'SourceB', 'SourceA'],
    'date': ['2023-01-01', '2023-01-01', '2023-01-02', '2023-01-02', '2023-01-03'],
    'article': [
        "The government announced new economic policies today. These policies are expected to boost growth.",
        "New economic policies were announced. Critics question their effectiveness.",
        "The economic policies are already showing positive results. Experts are optimistic.",
        "Experts remain skeptical about the new economic policies. Concerns about inflation persist.",
        "The economic policies continue to drive growth. The unemployment rate has decreased."
    ]
}
df = pd.DataFrame(data)

# Text Preprocessing
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

def preprocess_text(text):
    text = text.lower()
    tokens = nltk.word_tokenize(text)
    tokens = [token for token in tokens if token.isalpha()]
    tokens = [token for token in tokens if token not in stop_words]
    tokens = [lemmatizer.lemmatize(token) for token in tokens]
    return tokens

df['processed_article'] = df['article'].apply(preprocess_text)

# Topic Modeling using Gensim (LDA)
def perform_topic_modeling(processed_articles, num_topics=2):
    dictionary = corpora.Dictionary(processed_articles)
    corpus = [dictionary.doc2bow(text) for text in processed_articles]
    lda_model = gensim.models.LdaModel(corpus, num_topics=num_topics, id2word=dictionary, passes=15)
    return lda_model, dictionary, corpus

lda_model, dictionary, corpus = perform_topic_modeling(df['processed_article'])

# Assign topics to articles
def assign_topic(lda_model, corpus):
    topic_assignments = []
    for i, doc_bow in enumerate(corpus):
        topic_distribution = lda_model[doc_bow]
        dominant_topic = max(topic_distribution, key=lambda x: x[1])[0]
        topic_assignments.append(dominant_topic)
    return topic_assignments

df['topic'] = assign_topic(lda_model, corpus)

# Analyze topic distribution by source and date
topic_distribution = df.groupby(['source', 'date', 'topic']).size().unstack(fill_value=0)

# Print results (replace with more sophisticated analysis and visualization)
print("Topic Distribution by Source and Date:")
print(topic_distribution)

# Example: Print top words for each topic
print("\nTop words per topic:")
for topic in range(lda_model.num_topics):
    top_words = lda_model.show_topic(topic, topn=5)
    print(f"Topic {topic}: {', '.join([word for word, prob in top_words])}")