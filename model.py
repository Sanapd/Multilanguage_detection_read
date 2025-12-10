import streamlit as st
import pyttsx3
from langdetect import detect, LangDetectException
from googletrans import Translator
import pycountry
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from nltk.tokenize import word_tokenize
import nltk

# Download NLTK data
nltk.download('punkt')
nltk.download('words')

# Function to read text aloud using selected voice type
def read_aloud(text, language='en', voice_type='Default'):
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')

    # Attempt to match desired voice type
    selected_voice = None
    voice_type = voice_type.lower()

    for voice in voices:
        name_lower = voice.name.lower()
        if voice_type == 'female' and ('zira' in name_lower or 'female' in name_lower):
            selected_voice = voice
            break
        elif voice_type == 'male' and ('david' in name_lower or 'male' in name_lower):
            selected_voice = voice
            break
        

    # Fallback to first voice if no match
    if selected_voice:
        engine.setProperty('voice', selected_voice.id)
    else:
        engine.setProperty('voice', voices[0].id)

    engine.say(text)
    engine.runAndWait()

# Function to generate word cloud
def generate_wordcloud(text):
    english_words = set(nltk.corpus.words.words())
    words = word_tokenize(text)
    english_words_in_text = [word for word in words if word.lower() in english_words]
    english_text = ' '.join(english_words_in_text)

    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(english_text)
    fig, ax = plt.subplots()
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    plt.tight_layout()
    return fig

# Main Streamlit app
st.title("Globalize")

# Create a two-column layout
col1, col2 = st.columns(2)

# Get user input
with col1:
    paragraph = st.text_area("Enter one paragraph:")

with col2:
    all_languages = [lang.name for lang in pycountry.languages]
    target_languages_input = st.multiselect("Select the desired languages for translation:", all_languages)

# Voice selection dropdown
voice_choice = st.selectbox("Select Voice Type", ['Default', 'Male', 'Female'])

# Button to read aloud
if st.button("Read Aloud"):
    read_aloud(paragraph, voice_type=voice_choice)


# Detect the language of the input paragraph
paragraph_language = None
if paragraph.strip():
    try:
        paragraph_language = detect(paragraph)
        language_name = pycountry.languages.get(alpha_2=paragraph_language).name
        st.write("Detected language:", language_name)
    except LangDetectException as e:
        st.error("Language detection failed: {}".format(e))
        paragraph_language = 'en'
        language_name = 'English'
    except KeyError:
        st.error("Language code not found in pycountry")
        language_name = 'Unknown'
    except Exception as e:
        st.error("Error occurred during language detection: {}".format(e))

# Translate the paragraph to English if it's not already in English
translator = Translator()
if paragraph_language and paragraph_language != 'en':
    translated_paragraph = translator.translate(paragraph, dest='en').text
    st.write("Translated to universal language English:", translated_paragraph)
else:
    translated_paragraph = paragraph

# Generate and display word cloud
if translated_paragraph.strip():
    try:
        translated_paragraph = translated_paragraph.encode('utf-8', 'ignore').decode('utf-8')
        wordcloud_fig = generate_wordcloud(translated_paragraph)
        st.sidebar.subheader("Word Cloud")
        st.sidebar.pyplot(wordcloud_fig)
    except Exception as e:
        st.error(f"Error generating word cloud: {e}")

# Optional image placeholder
st.sidebar.subheader("Image")
# st.sidebar.image("languages.jpg", use_column_width=True)

# Translate and read aloud
if st.button("Translate and Read Aloud"):
    target_languages = []
    for lang_name in target_languages_input:
        try:
            lang_code = pycountry.languages.lookup(lang_name).alpha_2
            target_languages.append(lang_code)
        except Exception:
            st.error(f"Could not determine language code for: {lang_name}")

    for target_language in target_languages:
        try:
            translated_paragraph = translator.translate(paragraph, dest=target_language).text
            language_name = pycountry.languages.get(alpha_2=target_language).name
            st.write(f"\nTranslated paragraph in {language_name}:")
            st.write(translated_paragraph)

            # Read translated text aloud using selected voice
            read_aloud(translated_paragraph, voice_type)
        except Exception as e:
            st.error(f"Translation to {language_name} failed: {e}")
