from flask import Flask, render_template, request
import requests
import string

# Create Flask app
app = Flask(__name__)

def get_mood(text):
    text = text.lower()

    scores = {
        "stress": 0,
        "productive": 0,
        "energetic": 0,
        "calm": 0
    }

    # Split case if users enter multiple words.
    words = [w.strip(string.punctuation) for w in text.split()]

    for word in words:
        if word in ["exam", "interview", "deadline"]:
            scores["stress"] += 2
        elif word in ["meeting", "work", "errands"]:
            scores["productive"] += 1
        elif word in ["gym", "workout", "exercise"]:
            scores["energetic"] += 1
        else:
            # Default increase if no words match
            scores["calm"] += 0.5

    # Returns key with highest value. 
    return max(scores, key=scores.get)

def get_poem(mood):
    # Get only 10 poems, for faster perfomrance, considering this should be a quick API call. 
    url = "https://poetrydb.org/random/10"
    # Send request to Poetry DB API!
    response = requests.get(url)

    # AI. Exception handling
    if response.status_code != 200:
        return "Error", ["Could not fetch poem"]

    # Convert API response into python data (dictionary and list)
    data = response.json()

    # Pick poems of a certain length. People don't have time to read such long ones. 
    filtered_data = [
        poem for poem in data
        # AI. .join > combines list of lines into one string
        if len(" ".join(poem["lines"]).split()) <= 300
    ]

    # In case everything is too long, use original list with no word limit, so web still runs. 
    if not filtered_data:
        filtered_data = data

    mood_keywords = {
        "stress": ["life", "death", "fear", "time"],
        "productive": ["work", "build", "create", "effort"],
        "energetic": ["power", "strength", "run", "fire"],
        "calm": ["nature", "peace", "sky", "water"]
    }

    keywords = mood_keywords[mood]

    best_poem = None
    best_score = 0

    for poem in filtered_data:
        text = " ".join(poem["lines"]).lower()

        score = 0
        for word in keywords:
            if word in text:
                score += 1

        if score > best_score:
            best_score = score
            best_poem = poem

    # AI. In case nothing matches, use first poem.
    if best_poem is None:
        best_poem = filtered_data[0]

    return best_poem["title"], best_poem["lines"]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/result', methods=['POST'])
def result():
    # AI. Request > Flask object for data, .form > form data from HTML, schedule > matches name in HTML
    user_input = request.form['schedule']
    
    mood = get_mood(user_input)
    title, lines = get_poem(mood)

    # Render_template > use result.html and fill it with this data
    return render_template(
        'result.html',
        schedule=user_input,
        mood=mood,
        title=title,
        lines=lines
    )

# AI. Ensures the app only runs when this file is executed directly, 
# debug=True auto-reloads and shows errors in browser.
# Runs the server
if __name__ == '__main__':
    app.run(debug=True)