

from flask import Flask, request, jsonify, Response, render_template
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessageChunk
from dental_agent.agent import dental_graph
import json

load_dotenv()

app = Flask(__name__)

history = []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat-stream", methods=["POST"])
def chat_stream():
    global history
    user_input = request.json.get("message")

    history.append(HumanMessage(content=user_input))

    def generate():
        global history
        final_messages = None

        try:
            for event_type, data in dental_graph.stream(
                {"messages": history},
                stream_mode=["messages", "values"],
                config={"recursion_limit": 20},
            ):
                if event_type == "messages":
                    chunk, _ = data
                    if isinstance(chunk, AIMessageChunk) and chunk.content:
                        yield f"data: {json.dumps(chunk.content)}\n\n"

                elif event_type == "values":
                    final_messages = data.get("messages", [])

            if final_messages:
                history = final_messages

        except Exception as e:
            yield f"data: Error: {str(e)}\n\n"

        yield "data: [END]\n\n"

    return Response(generate(), mimetype="text/event-stream")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8501)


