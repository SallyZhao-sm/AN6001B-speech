import os
import gradio as gr
from groq import Groq


def ask_groq(question):
    if not question or question.startswith('Error:'):
        return 'Please try speaking again.'
    try:
        client = Groq(api_key=os.environ['GROQ_API_KEY'])
        response = client.chat.completions.create(
            model=os.getenv('GROQ_MODEL', 'openai/gpt-oss-20b'),
            messages=[{'role': 'system', 'content': 'Reply briefly in plain text suitable for speaking.'},
                      {'role': 'user', 'content': question}],
            max_completion_tokens=1024
        )
        return response.choices[0].message.content or 'No answer received.'
    except Exception as exc:
        print('Groq request failed:', type(exc).__name__)
        return 'Unable to get an AI response. Please check the server configuration.'

listen_js = """
() => new Promise((resolve) => {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) { resolve('Error: Browser not supported.'); return; }
    window.speechSynthesis.cancel();
    const recognition = new Recognition();
    recognition.lang = 'en-SG';
    recognition.onresult = e => resolve(e.results[0][0].transcript);
    recognition.onerror = e => resolve('Error: ' + e.error);
    recognition.onend = () => resolve('');
    try { recognition.start(); } catch (e) { resolve('Error: ' + e.message); }
})
"""
speak_js = """
(text) => {
    if (text && window.speechSynthesis) {
        window.speechSynthesis.cancel();
        const speech = new SpeechSynthesisUtterance(text);
        speech.lang = 'en-SG';
        window.speechSynthesis.speak(speech);
    }
    return [];
}
"""
with gr.Blocks() as demo:
    gr.Markdown('# AI Voice Assistant with Groq')
    question = gr.Textbox(label='Recognised Text (or type a question)', lines=3)
    answer = gr.Textbox(label='Groq AI Response', lines=5)
    speak = gr.Button('🎤 Start Speaking', variant='primary')
    ask = gr.Button('Ask Groq')
    replay = gr.Button('🔊 Replay Answer')
    clear = gr.Button('Clear Text')
    speak.click(fn=None, outputs=question, js=listen_js).then(
        ask_groq, inputs=question, outputs=answer).then(
        fn=None, inputs=answer, outputs=[], js=speak_js)
    ask.click(ask_groq, inputs=question, outputs=answer).then(
        fn=None, inputs=answer, outputs=[], js=speak_js)
    replay.click(fn=None, inputs=answer, outputs=[], js=speak_js)
    clear.click(lambda: ('', ''), outputs=[question, answer],
                js='() => { window.speechSynthesis.cancel(); return []; }')

if __name__ == '__main__':
    demo.launch(server_name='0.0.0.0', server_port=int(os.environ['PORT']) if 'PORT' in os.environ else None)
