# Groq AI Voice Assistant

1. Extract this ZIP and upload its contents to a GitHub repository.
2. In Render, create a Web Service connected to that repository, using Python runtime.
3. Build command: `pip install -r requirements.txt`
4. Start command: `python app.py`
5. Add environment variable `GROQ_API_KEY` with your own key. Optionally set `GROQ_MODEL` to a model available in your account.
6. Deploy and open the HTTPS service URL in Chrome. Allow microphone access. Click Start Speaking. If automatic audio is blocked, click Replay Answer. You can also type a question and click Ask Groq.

Render assigns PORT automatically. Do not hardcode a port or commit your API key. Browser speech recognition may use an online service. Questions are sent to Groq. Avoid sensitive information. A public deployment can consume your API quota; restrict access before sharing widely. Browser and API integration have not been live-tested.
