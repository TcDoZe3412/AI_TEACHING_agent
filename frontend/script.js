
const API_URL = "http://127.0.0.1:8000";
const SESSION_ID = crypto.randomUUID();

// Load chapter information
async function loadChapter() {

    try {
        const response = await fetch(`${API_URL}/chapter`);

        const data = await response.json();

        document.getElementById("chapter-name").textContent =
            data.chapter_name;

        document.getElementById("chapter-details").textContent =
            `Class ${data.class} | Subject: ${data.subject}`;

    } catch (error) {
        console.log("Error loading chapter:", error);
    }
}


// Load all topics
async function loadTopics() {

    try {
        const response = await fetch(`${API_URL}/chapter/topics`);

        const data = await response.json();

        const topicsList = document.getElementById("topics-list");

        topicsList.innerHTML = "";

        data.topics.forEach(function(topic) {

            const button = document.createElement("button");

            button.textContent = topic.title;
            button.className = "topic-button";

            // Load the selected topic when clicked
            button.onclick = function() {
                loadTopic(topic.id);
            };

            topicsList.appendChild(button);

        });

    } catch (error) {
        console.log("Error loading topics:", error);
    }
}


// Load one particular topic lesson
async function loadTopic(topicId) {

    try {
        const response = await fetch(
            `${API_URL}/chapter/topic/${topicId}`
        );

        if (!response.ok) {
            throw new Error("Topic not found");
        }

        const data = await response.json();

        document.getElementById("lesson-title").textContent =
            data.title;

        document.getElementById("chapter-content").textContent =
            data.content;

    } catch (error) {
        console.log("Error loading lesson:", error);

        document.getElementById("lesson-title").textContent =
            "Unable to load lesson";

        document.getElementById("chapter-content").textContent =
            error.message;
    }
}


async function askQuestion() {

    const input = document.getElementById("question-input");

    const question = input.value.trim();

    const chatBox = document.getElementById("chat-box");

    // Do not send an empty question
    if (question === "") {
        alert("Please enter a question.");
        return;
    }

    // Display the student's question
    const userMessage = document.createElement("p");

    userMessage.className = "user-message";
    userMessage.textContent = question;

    chatBox.appendChild(userMessage);

    // Clear the input box
    input.value = "";

    try {

        // Send the question to FastAPI
        const response = await fetch(`${API_URL}/ask`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
            question: question,
            session_id: SESSION_ID
             })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong");
        }

        // Display the answer
        const botMessage = document.createElement("p");

        botMessage.className = "bot-message";

        botMessage.textContent =
            data.answer +
            (data.matched_topic
                ? "\n\nRelated topic: " + data.matched_topic
                : "");

        chatBox.appendChild(botMessage);

    } catch (error) {

        const errorMessage = document.createElement("p");

        errorMessage.className = "bot-message";
        errorMessage.textContent = "Error: " + error.message;

        chatBox.appendChild(errorMessage);

    }

    // Scroll to the latest message
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Run when the webpage opens
loadChapter();
loadTopics();
