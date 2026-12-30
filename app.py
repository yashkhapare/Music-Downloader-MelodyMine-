
from flask import Flask, render_template, request
import requests as req
import time

app = Flask(__name__)

# Store search results temporarily
song_cache = {}

# Cache duration: 5 minutes
CACHE_DURATION = 300


# Function to search songs
def get_songs(query):

    query = query.strip().lower()

    # Check whether results are already cached
    if query in song_cache:

        cached_songs, cache_time = song_cache[query]

        if time.time() - cache_time < CACHE_DURATION:
            print("Returning cached songs:", query)
            return cached_songs, None

        # Remove expired cache
        del song_cache[query]

    url = "https://saavn.sumit.co/api/search/songs"

    try:
        result = req.get(
            url,
            params={
                "query": query,
                "page": 0,
                "limit": 10
            },
            headers={
                "Accept": "application/json"
            },
            timeout=20
        )

        # Handle rate limit separately
        if result.status_code == 429:
            print("Saavn API rate limit reached.")

            return [], (
                "Music service is temporarily busy. "
                "Please wait a while and try again."
            )

        # Check other HTTP errors
        result.raise_for_status()

        # Convert response into JSON
        all_json = result.json()

        # Extract songs
        songs = all_json.get("data", {}).get("results", [])

        if not isinstance(songs, list):
            return [], "Unexpected response from music service."

        # Save successful results in cache
        song_cache[query] = (songs, time.time())

        return songs, None

    except req.exceptions.Timeout:
        print("Music API request timed out.")
        return [], "Music service is taking too long to respond."

    except req.exceptions.RequestException as e:
        print("API request error:", e)
        return [], "Unable to connect to the music service. Try again later."

    except ValueError as e:
        print("Invalid JSON response:", e)
        return [], "Music service returned an invalid response."

    except (AttributeError, TypeError) as e:
        print("Unexpected API response format:", e)
        return [], "Something went wrong while loading songs."


# Home page
@app.route('/', methods=['GET', 'POST'])
def home():
    return render_template('home.html')


# Search page
@app.route('/search', methods=['GET', 'POST'])
def search():

    if request.method == "GET":
        return render_template('search.html', songs=[])

    query = request.form.get('song-search', '').strip()

    if not query:
        return render_template(
            'search.html',
            songs=[],
            error="Please enter a song name."
        )

    songs, error = get_songs(query)

    if not songs and not error:
        error = "No songs found. Try another song."

    return render_template(
        'search.html',
        songs=songs,
        error=error
    )


# About us page
@app.route('/about', methods=['GET', 'POST'])
def about():
    return render_template('about.html')


if __name__ == "__main__":
    app.run()
