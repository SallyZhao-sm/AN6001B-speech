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
    if (window.voiceSession) { resolve('Error: Already listening.'); return; }
    window.speechSynthesis?.cancel();
    const recognition = new Recognition();
    recognition.lang = 'en-SG';
    recognition.continuous = false;
    recognition.interimResults = false;
    let transcript = '', error = '', timer, fallback, finished = false, stopping = false;
    const finish = () => {
        if (finished) return;
        finished = true;
        clearTimeout(timer);
        clearTimeout(fallback);
        if (window.voiceSession?.recognition === recognition) window.voiceSession = null;
        resolve(transcript || error || 'Error: No speech recognised.');
    };
    const stop = () => {
        if (finished || stopping) return;
        stopping = true;
        clearTimeout(timer);
        fallback = setTimeout(() => {
            try { recognition.abort(); } catch (_) {}
            finish();
        }, 5000);
        try { recognition.stop(); } catch (_) { finish(); }
    };
    window.voiceSession = {recognition, stop};
    recognition.onresult = e => {
        transcript = Array.from(e.results).map(r => r[0].transcript).join(' ');
        stop();
    };
    recognition.onspeechend = stop;
    recognition.onerror = e => { error = 'Error: ' + e.error; finish(); };
    recognition.onend = finish;
    timer = setTimeout(stop, 20000);
    try { recognition.start(); } catch (e) { error = 'Error: ' + e.message; finish(); }
})
"""
stop_js = """
() => { window.voiceSession?.stop(); return []; }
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
    stop = gr.Button('⏹ Stop Speaking')
    ask = gr.Button('Ask Groq')
    replay = gr.Button('🔊 Replay Answer')
    clear = gr.Button('Clear Text')
    speak.click(fn=None, outputs=question, js=listen_js, queue=False, trigger_mode="once").then(
        ask_groq, inputs=question, outputs=answer).then(
        fn=None, inputs=answer, outputs=[], js=speak_js)
    stop.click(fn=None, inputs=[], outputs=[], js=stop_js, queue=False)
    ask.click(ask_groq, inputs=question, outputs=answer).then(
        fn=None, inputs=answer, outputs=[], js=speak_js)
    replay.click(fn=None, inputs=answer, outputs=[], js=speak_js)
    clear.click(lambda: ('', ''), outputs=[question, answer],
                js='() => { window.speechSynthesis.cancel(); return []; }')

if __name__ == '__main__':
    demo.launch(server_name='0.0.0.0', server_port=int(os.environ['PORT']) if 'PORT' in os.environ else None)
