{\rtf1\ansi\ansicpg1252\cocoartf2867
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx566\tx1133\tx1700\tx2267\tx2834\tx3401\tx3968\tx4535\tx5102\tx5669\tx6236\tx6803\pardirnatural\partightenfactor0

\f0\fs24 \cf0 \
\
import pandas as pd\
import numpy as np\
import matplotlib.pyplot as plt\
import seaborn as sns\
import re\
import nltk\
from nltk.corpus import stopwords\
from nltk.stem import WordNetLemmatizer\
from sklearn.model_selection import train_test_split\
from sklearn.feature_extraction.text import TfidfVectorizer\
from sklearn.naive_bayes import MultinomialNB\
from sklearn.linear_model import LogisticRegression\
from sklearn.ensemble import RandomForestClassifier\
from sklearn.svm import SVC\
from sklearn.metrics import confusion_matrix, accuracy_score, f1_score, roc_curve, auc\
from imblearn.over_sampling import SMOTE\
from wordcloud import WordCloud\
\
\
DATASET_PATH = 'GFG_FINAL.csv'\
MOCK_DATA = False\
\
\
nltk.download('stopwords')\
nltk.download('wordnet')\
nltk.download('omw-1.4')\
\
\
# 1. DATA LOADING\
\
def load_data(path):\
    print("--- Loading Data ---")\
    if MOCK_DATA:\
        print("WARNING: Using Generated Mock Data")\
        data = pd.DataFrame(\{\
            'Summary': ['app crash on login', 'add new dark mode', 'null pointer exception',\
                        'improve ui color', 'server timeout error 500', 'feature request export pdf'] * 200,\
            'Issue Type': ['Bug', 'Suggestion', 'Bug', 'Suggestion', 'Bug', 'Suggestion'] * 200\
        \})\
    else:\
        try:\
            data = pd.read_csv(path)\
            print(f"Dataset loaded successfully. Shape: \{data.shape\}")\
        except FileNotFoundError:\
            print(f"ERROR: File \{path\} not found. Please upload GFG_FINAL.csv")\
            return None\
\
    # Adjusting column names\
    if 'Summary' not in data.columns or 'Issue Type' not in data.columns:\
        print("Note: Adjusting column names...")\
        # Attempting to rename common variations\
        data = data.rename(columns=\{'title': 'Summary', 'type': 'Issue Type', 'summary': 'Summary', 'issue_type': 'Issue Type'\})\
\
\
    df = data[['Summary', 'Issue Type']].dropna()\
\
    df = df[df['Issue Type'].isin(['Bug', 'Suggestion'])]\
\
\
    df['target'] = df['Issue Type'].apply(lambda x: 1 if x == 'Bug' else 0)\
\
    return df\
\
def plot_class_distribution(df):\
    """Generates Figure 4.1"""\
    plt.figure(figsize=(8, 6))\
\
    sns.countplot(x='Issue Type', data=df, hue='Issue Type', palette='viridis', legend=False)\
    plt.title('Figure 4.1: Class Distribution (Original)', fontsize=14, fontweight='bold')\
    plt.ylabel('Count')\
    plt.savefig('Figure_4.1_Class_Distribution.png', dpi=300)\
    print("Saved Figure 4.1")\
\
def generate_wordcloud(df):\
    """Generates Figure 4.2"""\
    bug_text = " ".join(df[df['Issue Type'] == 'Bug']['Summary'].tolist())\
    wc = WordCloud(width=800, height=400, background_color='white', colormap='Reds').generate(bug_text)\
\
    plt.figure(figsize=(10, 5))\
    plt.imshow(wc, interpolation='bilinear')\
    plt.axis('off')\
    plt.title('Figure 4.2: Word Cloud of Bug Summaries', fontsize=14, fontweight='bold')\
    plt.savefig('Figure_4.2_Word_Cloud.png', dpi=300)\
    print("Saved Figure 4.2")\
\
\
# 2. NLP PREPROCESSING PIPELINE\
\
lemmatizer = WordNetLemmatizer()\
stop_words = set(stopwords.words('english'))\
\
def preprocess_text(text):\
\
    text = str(text).lower()\
    text = re.sub(r'[^a-z\\s]', '', text)\
    tokens = text.split()\
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]\
    return " ".join(tokens)\
\
\
# 3. MODEL TRAINING & EVALUATION\
def train_and_evaluate(df):\
    print("\\n--- Starting NLP Pipeline ---")\
    df['clean_text'] = df['Summary'].apply(preprocess_text)\
\
    print("Vectorizing Text (TF-IDF)...")\
    tfidf = TfidfVectorizer(max_features=5000, ngram_range=(1,2))\
    X = tfidf.fit_transform(df['clean_text'])\
    y = df['target']\
\
    # Spliting the Data\
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)\
\
    # SMOTE\
    print("Applying SMOTE to training data...")\
    smote = SMOTE(random_state=42)\
    X_train_res, y_train_res = smote.fit_resample(X_train, y_train)\
    print(f"Training shape after SMOTE: \{X_train_res.shape\}")\
\
    # Defining the Models\
    models = \{\
        "Na\'efve Bayes": MultinomialNB(),\
        "Logistic Regression": LogisticRegression(max_iter=1000),\
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),\
        "SVM": SVC(kernel='linear', probability=True, random_state=42)\
    \}\
\
    results = \{\}\
\
    print("\\n--- Training Models ---")\
    for name, model in models.items():\
        print(f"Training \{name\}...")\
        model.fit(X_train_res, y_train_res)\
        y_pred = model.predict(X_test)\
\
        acc = accuracy_score(y_test, y_pred)\
        f1 = f1_score(y_test, y_pred, average='weighted')\
\
        results[name] = \{'Accuracy': acc, 'F1': f1, 'Model': model, 'Preds': y_pred\}\
        print(f"Done. Accuracy: \{acc:.4f\}")\
\
    # 4. VISUALIZATION OF RESULTS\
\
    # 4a. Confusion Matrix for Best Model (SVM)\
    best_model_name = "SVM"\
    y_pred_svm = results[best_model_name]['Preds']\
\
    cm = confusion_matrix(y_test, y_pred_svm)\
    plt.figure(figsize=(6,5))\
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=['Suggestion', 'Bug'], yticklabels=['Suggestion', 'Bug'])\
    plt.title(f'Figure 4.3: Confusion Matrix (\{best_model_name\})', fontsize=12, fontweight='bold')\
    plt.ylabel('Actual')\
    plt.xlabel('Predicted')\
    plt.savefig('Figure_4.3_Confusion_Matrix.png', dpi=300)\
    print("Saved Figure 4.3")\
\
    # 4b. ROC Curve for SVM\
    svm_model = results['SVM']['Model']\
    y_prob = svm_model.predict_proba(X_test)[:, 1]\
    fpr, tpr, _ = roc_curve(y_test, y_prob)\
    roc_auc = auc(fpr, tpr)\
\
    plt.figure(figsize=(8, 6))\
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (area = \{roc_auc:.2f\})')\
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')\
    plt.title('Figure 4.4: ROC Curve (SVM)', fontsize=14, fontweight='bold')\
    plt.legend(loc="lower right")\
    plt.savefig('Figure_4.4_ROC_Curve.png', dpi=300)\
    print("Saved Figure 4.4")\
\
    # 4c. Feature Importance (Top 20 Terms)\
    feature_names = tfidf.get_feature_names_out()\
\
    if hasattr(results['SVM']['Model'].coef_, 'toarray'):\
        coefs = results['SVM']['Model'].coef_.toarray().flatten()\
    else:\
        coefs = results['SVM']['Model'].coef_.flatten()\
\
\
\
    top_pos_indices = coefs.argsort()[-10:][::-1]\
    top_neg_indices = coefs.argsort()[:10]\
\
    top_features = [feature_names[i] for i in np.concatenate([top_pos_indices, top_neg_indices])]\
    top_weights = [coefs[i] for i in np.concatenate([top_pos_indices, top_neg_indices])]\
\
    feat_df = pd.DataFrame(\{'Feature': top_features, 'Weight': top_weights\})\
\
    plt.figure(figsize=(10, 8))\
    colors = ['red' if x > 0 else 'blue' for x in feat_df['Weight']]\
\
    sns.barplot(x='Weight', y='Feature', data=feat_df, hue='Weight', palette=colors, legend=False)\
    plt.title('Figure 4.5: Top Predictive Features', fontsize=14, fontweight='bold')\
    plt.axvline(0, color='black', linewidth=1)\
    plt.savefig('Figure_4.5_Feature_Importance.png', dpi=300)\
    print("Saved Figure 4.5")\
\
    print("\\n\\n=== FINAL RESULTS SUMMARY ===")\
    summary_df = pd.DataFrame(\{k: [v['Accuracy'], v['F1']] for k, v in results.items()\}, index=['Accuracy', 'Weighted F1'])\
    print(summary_df.T)\
\
\
# MAIN EXECUTION PART\
\
if __name__ == "__main__":\
    df = load_data(DATASET_PATH)\
    if df is not None:\
        plot_class_distribution(df)\
        generate_wordcloud(df)\
        train_and_evaluate(df)\
        print("\\nAll tasks completed successfully. Check folder for the generated images.")}