
from flask import Flask, render_template, request
import requests as req

app = Flask(__name__)


# Function to search songs
def get_songs(query):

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

        # Check API response
        result.raise_for_status()

        # Convert response into JSON
        all_json = result.json()

        # Extract songs
        songs = all_json.get("data", {}).get("results", [])

        return songs if isinstance(songs, list) else []

    except req.exceptions.Timeout:
        print("Music API request timed out.")
        return []

    except req.exceptions.RequestException as e:
        print("API request error:", e)
        return []

    except ValueError as e:
        print("Invalid JSON response:", e)
        print("API response:", result.text[:500])
        return []

    except (AttributeError, TypeError) as e:
        print("Unexpected API response format:", e)
        return []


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

    songs = get_songs(query)

    error = None

    if not songs:
        error = "No songs found or music service is temporarily unavailable. Please try again."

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
