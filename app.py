import streamlit as st
import google.generativeai as genai
import os
import random
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Configuration ---
st.set_page_config(
    page_title="Otaku Sommelier AI",
    page_icon="🍷",
    layout="wide"
)

# --- Mock Data (DLsite-ish) ---
MOCK_WORKS = [
    {
        "id": "RJ001",
        "title": "Fantasy Tavern Management ~Elf Princess & The Hero~",
        "tags": ["Fantasy", "Management", "Elf", "Comedy"],
        "price": "1500 JPY",
        "dl_count": "15,000+"
    },
    {
        "id": "RJ002",
        "title": "Cyberpunk Hacker Detective: Neon City Noir",
        "tags": ["Sci-Fi", "Cyberpunk", "Detective", "Mystery"],
        "price": "2000 JPY",
        "dl_count": "8,500+"
    },
    {
        "id": "RJ003",
        "title": "Isekai Harem Savior - Level 999 from Start",
        "tags": ["Fantasy", "RPG", "Harem", "Isekai", "Overpowered"],
        "price": "1200 JPY",
        "dl_count": "23,000+"
    },
    {
        "id": "RJ004",
        "title": "School Days ~Tsundere Student Council President~",
        "tags": ["School", "Romance", "Tsundere", "Visual Novel"],
        "price": "1800 JPY",
        "dl_count": "12,000+"
    },
    {
        "id": "RJ005",
        "title": "ASMR: Soothing Ear Cleaning by Gentle Onee-san",
        "tags": ["ASMR", "Onee-san", "Healing", "Voice"],
        "price": "800 JPY",
        "dl_count": "45,000+"
    },
]

# --- Functions ---

def configure_gemini(api_key):
    try:
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        st.error(f"Error configuring API: {e}")
        return False

def get_tags_from_text(model, user_input):
    """
    Step 2: Convert English description to Japanese/English tags used for searching.
    """
    prompt = f"""
    You are an expert at categorizing Japanese subculture works (Doujin games, ASMR, etc).
    Analyze the following user request and extract 3-5 relevant search keywords/tags.
    Output ONLY the tags separated by commas.
    
    User Request: "{user_input}"
    
    Output Format: Tag1, Tag2, Tag3, Tag4
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        st.error(f"Gemini Error (Tag Generation): {e}")
        return "Generic, Popular"

def search_mock_db(tags):
    """
    Step 3: Mock search logic. 
    In a real app, this would query DLsite API with the tags.
    Here, we just return a random work or finding a simple match to simulate discovery.
    """
    # Simple logic: If any tag matches a work title or its tags, boost chance, otherwise random.
    # For MVP fun, let's just pick a random one to "Discover" a hidden gem.
    return random.choice(MOCK_WORKS)

def generate_sommelier_review(model, work, user_input):
    """
    Step 4: Generate an enthusiastic "Sommelier" review.
    """
    prompt = f"""
    Role: You are the "Otaku Sommelier", a passionate expert on Japanese subculture games and works.
    Task: Recommend the following work to a user based on their request.
    
    User Request: "{user_input}"
    
    Work to Recommend:
    Title: {work['title']}
    Tags: {', '.join(work['tags'])}
    Price: {work['price']}
    Downloads: {work['dl_count']}
    
    Instructions:
    - Write a short, passionate review (approx 100-150 words) in English.
    - Explain WHY this specific work fits their request (even if it's a bit of a stretch, use 'Sommelier logic' to connect them!).
    - Use terms like "Hidden Gem", "Masterpiece", "Absolute banger" if appropriate.
    - Be polite but very enthusiastic, like a knowledgeable friend in Akihabara.
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"Gemini Error (Review Generation): {e}")
        return "This is a great game! You should check it out."

# --- Sidebar ---
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # API Key Handling
    api_key = st.text_input("Google AI Studio API Key", type="password", help="Get your key at aistudio.google.com")
    
    # If using .env for dev, load it
    if not api_key:
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            st.success("API Key loaded from environment", icon="✅")
        else:
            st.warning("Please enter your API Key to proceed.", icon="⚠️")
    
    st.divider()
    st.info("""
    **How to use:**
    1. Enter your specific cravings (e.g., "I want a relaxing ASMR").
    2. The AI translates this into search tags.
    3. We find a matching work (Mock Data).
    4. The AI explains why it's perfect for you!
    """)
    st.caption("Disclaimer: This is a prototype. Links are not real.")

# --- Main UI ---
st.title("Otaku Sommelier AI 🍷")
st.subheader("Discover Japanese Hidden Gems")

# Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Tell me what you are looking for... (e.g. 'Fantasy RPG with elves')"):
    
    if not api_key:
        st.toast("Please enter an API Key in the sidebar!", icon="🚫")
    else:
        # Display user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # AI Processing
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            
            # 1. Setup Model
            configure_gemini(api_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            
            with st.spinner("Sommelier is thinking... 🍷"):
                # 2. Get Tags
                tags = get_tags_from_text(model, prompt)
                
                # 3. Search DB
                result_work = search_mock_db(tags)
                
                # 4. Generate Review
                review = generate_sommelier_review(model, result_work, prompt)
            
            # Construct Final Response
            response_md = f"""
### I found this **Hidden Gem** for you! ✨

**Title:** {result_work['title']}  
**Tags:** `{', '.join(result_work['tags'])}`  
**Popularity:** {result_work['dl_count']} users

---
**Sommelier's Note:**  
{review}

*(Search Keywords used: {tags})*
            """
            
            message_placeholder.markdown(response_md)
            st.session_state.messages.append({"role": "assistant", "content": response_md})
