from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import os
import fitz  
import torch
from transformers import AutoTokenizer, AutoModelForQuestionAnswering

app = Flask(__name__)
CORS(app)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

model_name = "deepset/roberta-base-squad2"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForQuestionAnswering.from_pretrained(model_name)

pdf_text = ""

@app.route("/", methods=["GET"])
def index():
    return render_template_string("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>PolicyBrain</title>
      <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
    </head>
    <body class="min-h-screen bg-gray-100 flex flex-col items-center justify-center p-4">
      <h1 class="text-3xl font-bold mb-6">PolicyBrain</h1>
      <div class="bg-white p-6 rounded shadow-md w-full max-w-md">
        <form id="upload-form" class="mb-4">
          <input type="file" id="pdf" name="file" class="mb-4" required />
          <button type="submit" class="bg-blue-500 text-white px-4 py-2 rounded">Upload PDF</button>
        </form>
        <p id="uploadMsg" class="text-green-600 mb-4"></p>

        <textarea id="question" placeholder="Ask your question..." class="w-full p-2 border border-gray-300 rounded mb-4"></textarea>
        <button id="askBtn" class="bg-green-500 text-white px-4 py-2 rounded">Ask Question</button>

        <div id="answerContainer" class="mt-4 p-4 bg-gray-200 rounded hidden">
          <h2 class="font-semibold">Answer:</h2>
          <p id="answer"></p>
        </div>
      </div>

      <script>
        const form = document.getElementById("upload-form");
        const uploadMsg = document.getElementById("uploadMsg");
        const askBtn = document.getElementById("askBtn");
        const answerContainer = document.getElementById("answerContainer");
        const answerBox = document.getElementById("answer");

        form.onsubmit = async (e) => {
          e.preventDefault();
          const formData = new FormData();
          formData.append("file", document.getElementById("pdf").files[0]);
          try {
            const res = await fetch("/upload", {
              method: "POST",
              body: formData,
            });
            const data = await res.json();
            uploadMsg.textContent = data.message;
          } catch (err) {
            uploadMsg.textContent = "Upload failed.";
          }
        };

        askBtn.onclick = async () => {
          const question = document.getElementById("question").value;
          const res = await fetch("/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question }),
          });
          const data = await res.json();
          answerBox.textContent = data.answer;
          answerContainer.classList.remove("hidden");
        };
      </script>
    </body>
    </html>
    """)

@app.route("/upload", methods=["POST"])
def upload_file():
    global pdf_text
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded."}), 400
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    with fitz.open(filepath) as doc:
        pdf_text = "\n".join([page.get_text() for page in doc])
    return jsonify({"message": "PDF uploaded and processed."})

@app.route("/query", methods=["POST"])
def query():
    global pdf_text
    data = request.get_json()
    question = data.get("question")
    if not question or not pdf_text:
        return jsonify({"answer": "Missing question or PDF."})
    inputs = tokenizer(question, pdf_text, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        outputs = model(**inputs)
    answer_start = torch.argmax(outputs.start_logits)
    answer_end = torch.argmax(outputs.end_logits) + 1
    answer = tokenizer.convert_tokens_to_string(tokenizer.convert_ids_to_tokens(inputs.input_ids[0][answer_start:answer_end]))
    return jsonify({"answer": answer.strip()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
