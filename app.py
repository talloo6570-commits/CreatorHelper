import os
from flask import Flask, request, jsonify
from google import genai
from google.genai import types, errors

app = Flask(__name__)

API_KEY = os.environ.get("Creator_API_Key")

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=10000,
        retry_options=types.HttpRetryOptions(attempts=2, max_delay=1)
    )
) if API_KEY else None

MODEL = os.environ.get("CREATOR_MODEL", "gemini-3.8-flash")


@app.route("/")
def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Creator AI</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            background: #111111;
            color: white;
            font-family: Arial, sans-serif;
            min-height: 100vh;
        }

        header {
            text-align: center;
            padding: 45px 15px 25px;
        }

        header h1 {
            font-size: 34px;
            margin: 0;
            font-weight: 700;
        }

        header p {
            color: #999999;
            margin-top: 12px;
            font-size: 15px;
        }

        #chat {
            max-width: 850px;
            margin: 25px auto 150px;
            padding: 20px;
        }

        .message {
            padding: 15px 19px;
            border-radius: 16px;
            margin: 15px 0;
            max-width: 85%;
            line-height: 1.6;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .user {
            background: #333333;
            color: white;
            margin-left: auto;
        }

        .creator {
            background: #202020;
            color: #eeeeee;
            border: 1px solid #383838;
            margin-right: auto;
        }

        .name {
            color: #999999;
            font-size: 12px;
            margin-bottom: 6px;
            font-weight: bold;
        }

        #welcome {
            text-align: center;
            color: #777777;
            margin-top: 100px;
        }

        #welcome h2 {
            color: white;
            font-size: 27px;
        }

        #input-area {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            padding: 20px;
            background: linear-gradient(transparent, #111111 25%);
        }

        #input-box {
            max-width: 850px;
            margin: auto;
            display: flex;
            gap: 10px;
            background: #242424;
            border: 1px solid #444444;
            border-radius: 16px;
            padding: 9px;
        }

        #message-input {
            flex: 1;
            background: transparent;
            color: white;
            border: none;
            outline: none;
            padding: 12px;
            font-size: 16px;
            min-width: 0;
        }

        #message-input::placeholder {
            color: #888888;
        }

        #send-button {
            background: white;
            color: black;
            border: none;
            border-radius: 11px;
            padding: 0 22px;
            font-size: 14px;
            font-weight: bold;
            cursor: pointer;
        }

        #send-button:hover {
            background: #cccccc;
        }

        #send-button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        #status {
            text-align: center;
            color: #888888;
            font-size: 12px;
            margin-top: 10px;
        }

        @media (max-width: 600px) {
            header h1 {
                font-size: 27px;
            }

            #chat {
                padding: 12px;
            }

            .message {
                max-width: 95%;
            }
        }
    </style>
</head>

<body>

    <header>
        <h1>Creator Help's You With Any Problem</h1>
        <p>Meet Creator — Your AI Assistant</p>
    </header>

    <main id="chat">
        <div id="welcome">
            <h2>Creator</h2>
            <p>Ask me anything. I'm here to help.</p>
        </div>
    </main>

    <div id="input-area">
        <div id="input-box">
            <button id="mute-button" type="button" aria-pressed="false">Mute Voice</button>
            <input
                id="message-input"
                type="text"
                placeholder="Ask Anything"
                autocomplete="off"
            >

            <button id="send-button">Send</button>

        </div>

        <div id="status">Creator is ready</div>
    </div>

    <script>
        const input = document.getElementById("message-input");
        const sendButton = document.getElementById("send-button");
        const chat = document.getElementById("chat");
        const welcome = document.getElementById("welcome");
        const statusText = document.getElementById("status");

        let voiceMuted = false;
        const muteButton = document.getElementById("mute-button");

        muteButton.addEventListener("click", () => {
            voiceMuted = !voiceMuted;
            muteButton.textContent = voiceMuted ? "Unmute Voice" : "Mute Voice";
            muteButton.setAttribute("aria-pressed", String(voiceMuted));

            if (voiceMuted && "speechSynthesis" in window) {
                window.speechSynthesis.cancel();
            }
        });
        let conversation = [];

        // Make the placeholder disappear when clicked.
        input.addEventListener("focus", () => {
            input.placeholder = "";
        });

        // Bring the placeholder back when empty.
        input.addEventListener("blur", () => {
            if (!input.value) {
                input.placeholder = "Ask Anything";
            }
        });

        function addMessage(name, text, type) {
            const message = document.createElement("div");
            message.className = "message " + type;

            const label = document.createElement("div");
            label.className = "name";
            label.textContent = name;

            const content = document.createElement("div");
            content.textContent = text;

            message.appendChild(label);
            message.appendChild(content);
            chat.appendChild(message);

            window.scrollTo({
                top: document.body.scrollHeight,
                behavior: "smooth"
            });

            return message;
        }

        async function sendMessage() {
            const message = input.value.trim();

            if (!message || sendButton.disabled) return;

            welcome.style.display = "none";

            addMessage("You", message, "user");

            conversation.push({
                role: "user",
                text: message
            });

            input.value = "";
            input.placeholder = "Ask Anything";

            sendButton.disabled = true;
            statusText.textContent = "Creator is thinking...";

            const loading = addMessage(
                "Creator",
                "Thinking...",
                "creator"
            );

            try {
                const response = await fetch("/chat", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        history: conversation
                    })
                });

                const responseType = response.headers.get("content-type") || "";
                if (!responseType.includes("application/json")) {
                    throw new Error("Creator's server is temporarily unavailable. Please try again.");
                }
                const data = await response.json();

                loading.remove();

                if (!response.ok) {
                    throw new Error(data.error || "Something went wrong.");
                }

                addMessage("Creator", data.reply, "creator");

                conversation.push({
                    role: "model",
                    text: data.reply
                });

                // Creator speaks automatically.
                if ("speechSynthesis" in window && !voiceMuted) {
                    window.speechSynthesis.cancel();

                    const speech = new SpeechSynthesisUtterance(data.reply);
                    speechSynthesis.speak(speech);
                }

                statusText.textContent = "Creator is ready";

            } catch (error) {
                loading.remove();

                addMessage(
                    "Creator",
                    error.message,
                    "creator"
                );

                conversation.pop();
                if (!input.value) input.value = message;
                statusText.textContent = "Please try sending again";
            }

            sendButton.disabled = false;
            input.focus();
        }

        sendButton.addEventListener("click", sendMessage);

        input.addEventListener("keydown", (event) => {
            if (event.key === "Enter") {
                sendMessage();
            }
        });
    </script>

</body>
</html>
"""


@app.route("/chat", methods=["POST"])
def chat():
    if not client:
        return jsonify({"error": "Creator's API key is missing. Check Render Environment Variables."}), 500

    data = request.get_json(silent=True) or {}
    history = data.get("history", []) if isinstance(data, dict) else []

    if not isinstance(history, list) or not history:
        return jsonify({"error": "Please send a message."}), 400

    contents = []
    for item in history[-20:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        message = item.get("text")
        if role not in ("user", "model") or not isinstance(message, str):
            continue
        message = message.strip()
        if message:
            contents.append(types.Content(
                role=role,
                parts=[types.Part.from_text(text=message)]
            ))

    if not contents or contents[-1].role != "user":
        return jsonify({"error": "Please send a valid message."}), 400

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Your name is Creator. You are a friendly, helpful AI "
                    "assistant. Answer clearly, naturally, and respectfully. "
                    "Help users understand problems and learn new things. "
                    "Keep simple answers concise, but explain more when needed."
                ),
                temperature=0.7,
                max_output_tokens=1500
            )
        )
        reply = response.text
        if not reply:
            return jsonify({"error": "Creator could not produce a text reply. Please try rephrasing your message."}), 422
        return jsonify({"reply": reply})

    except errors.APIError as error:
        app.logger.exception("Gemini API failed with status %s", error.code)
        if error.code == 429:
            return jsonify({"error": "Creator's API usage limit was reached. Please try again later."}), 429
        if error.code in (401, 403, 404):
            return jsonify({"error": "Creator's API configuration needs checking. Check the API key and model in Render."}), 502
        return jsonify({"error": "Creator's AI service is temporarily unavailable. Please try again."}), 503

    except Exception:
        app.logger.exception("Gemini request failed")
        return jsonify({"error": "Creator's AI connection failed. Please try again."}), 503


if __name__ == "__main__":
    app.run()
