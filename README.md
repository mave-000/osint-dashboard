
# OSINT Dashboard

A lightweight, web-based OSINT (Open Source Intelligence) tool built with Python and Flask.
Designed for investigators, security researchers, and cybersecurity enthusiasts.

## Features

- Username enumeration across 30+ platforms simultaneously
- Real-time streaming results as each platform is checked
- Email intelligence via EmailRep.io (reputation, breach status, linked profiles)
- Clean dark terminal-style interface
- Concurrent requests for fast lookups

## Platforms Checked

GitHub, Twitter/X, Instagram, TikTok, Reddit, Pinterest, Tumblr, YouTube,
Facebook, LinkedIn, Snapchat, Threads, GitLab, Behance, Dribbble, Medium,
Twitch, SoundCloud, Spotify, Patreon, Vimeo, Flickr, Linktree, Kick,
Substack, DeviantArt, Goodreads, Roblox, Etsy and more.

## Installation

1. Clone the repository:
   git clone https://github.com/mave-000/osint-dashboard.git
   cd osint-dashboard

2. Create and activate a virtual environment:
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Linux/Mac

3. Install dependencies:
   pip install -r requirements.txt

4. Run the app:
   python app.py

5. Open your browser and go to:
   http://127.0.0.1:5000

## Email Search Setup

Email intelligence is powered by EmailRep.io.
Get a free API key at https://emailrep.io/key

Create a .env file in the project root:
   EMAILREP_API_KEY=your_key_here

## Project Structure

osint-dashboard/
├── app.py              # Flask backend
├── templates/
│   └── index.html      # Frontend interface
├── static/
│   └── style.css       # Styling
├── requirements.txt    # Dependencies
├── .env                # API keys (never commit this)
└── .gitignore

## Disclaimer

This tool is intended for educational and ethical research purposes only.
Only use it on accounts and systems you have permission to investigate.
The developer is not liable for any misuse of this tool.

## Author

Built by Maverick