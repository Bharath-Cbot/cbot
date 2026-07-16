// ===============================
// Elements
// ===============================

const fileInput = document.getElementById("fileInput");
const urlInput = document.getElementById("urlInput");
const pathInput = document.getElementById("pathInput");

const loadBtn = document.getElementById("loadBtn");
const askBtn = document.getElementById("askBtn");

const questionInput = document.getElementById("question");

const chatBox = document.getElementById("chatBox");
const status = document.getElementById("status");

// ===============================
// Load Document
// ===============================

loadBtn.addEventListener("click", async () => {

    status.style.color = "blue";
    status.innerHTML = "Processing document...";

    try {

        // -----------------------------
        // Option 1 : Upload File
        // -----------------------------

        if (fileInput.files.length > 0) {

            const formData = new FormData();

            formData.append("file", fileInput.files[0]);

            const response = await fetch("/load-document", {

                method: "POST",

                body: formData

            });

            const result = await response.json();

            updateStatus(result);

            return;
        }

        // -----------------------------
        // Option 2 : Google Drive URL
        // -----------------------------

        if (urlInput.value.trim() !== "") {

            const response = await fetch("/load-document", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    url: urlInput.value.trim()

                })

            });

            const result = await response.json();

            updateStatus(result);

            return;
        }

        // -----------------------------
        // Option 3 : Absolute Path
        // -----------------------------

        if (pathInput.value.trim() !== "") {

            const response = await fetch("/load-document", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    path: pathInput.value.trim()

                })

            });

            const result = await response.json();

            updateStatus(result);

            return;
        }

        status.style.color = "red";
        status.innerHTML = "Please choose a file, URL or path.";

    }

    catch (error) {

        status.style.color = "red";
        status.innerHTML = error.message;
    }

});

// ===============================
// Ask Question
// ===============================

askBtn.addEventListener("click", async () => {

    const question = questionInput.value.trim();

    if (question === "") {

        alert("Enter your question.");

        return;
    }

    addUserMessage(question);

    questionInput.value = "";

    addLoading();

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {

                "Content-Type": "application/json"

            },

            body: JSON.stringify({

                question: question

            })

        });

        const result = await response.json();

        removeLoading();

        if (result.status === "success") {

            addBotMessage(result.answer);

        }

        else {

            addBotMessage(result.message);

        }

    }

    catch (error) {

        removeLoading();

        addBotMessage(error.message);

    }

});

// ===============================
// Update Status
// ===============================

function updateStatus(result) {

    if (result.status === "success") {

        status.style.color = "green";

        status.innerHTML = result.message;

    }

    else {

        status.style.color = "red";

        status.innerHTML = result.message;

    }

}

// ===============================
// Chat Messages
// ===============================

function addUserMessage(message) {

    chatBox.innerHTML += `

        <div class="user-message">

            <strong>You:</strong><br><br>

            ${message}

        </div>

    `;

    scrollChat();

}

function addBotMessage(message) {

    const id = "speech_" + Date.now();

    chatBox.innerHTML += `

        <div class="bot-message">

            <strong>Bot:</strong><br><br>

            <span id="${id}">${message}</span>

            <br><br>

            <button
                class="play-btn"
                onclick="speak('${id}')">

                🔊 Play

            </button>

        </div>

    `;

    scrollChat();

}

// ===============================
// Loading
// ===============================

function addLoading() {

    chatBox.innerHTML += `

        <div
            class="loading"
            id="loading">

            Thinking...

        </div>

    `;

    scrollChat();

}

function removeLoading() {

    const loading = document.getElementById("loading");

    if (loading) {

        loading.remove();

    }

}

// ===============================
// Text To Speech
// ===============================

function speak(id) {

    const text = document.getElementById(id).innerText;

    const speech = new SpeechSynthesisUtterance(text);

    speech.lang = "en-US";

    speech.rate = 1;

    speech.pitch = 1;

    window.speechSynthesis.cancel();

    window.speechSynthesis.speak(speech);

}

// ===============================
// Scroll Chat
// ===============================

function scrollChat() {

    chatBox.scrollTop = chatBox.scrollHeight;

}

// ===============================
// Enter Key Support
// ===============================

questionInput.addEventListener("keypress", function (event) {

    if (event.key === "Enter") {

        askBtn.click();

    }

});