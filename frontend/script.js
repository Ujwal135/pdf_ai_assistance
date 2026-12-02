
/* =====================================
   API CONFIGURATION
===================================== */

const DOCUMENTS_API_URL = "http://127.0.0.1:8000/api/documents/";
const CHAT_API_URL = "http://127.0.0.1:8000/api/chat/ask/";


/* =====================================
   DOM ELEMENTS
===================================== */

const uploadBtn = document.getElementById("uploadBtn");
const pdfInput = document.getElementById("pdfInput");

const documentList = document.getElementById("documentList");
const documentSelect = document.getElementById("documentSelect");

const chatMessages = document.getElementById("chatMessages");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");


/* =====================================
   LOAD DOCUMENTS
===================================== */

async function loadDocuments() {

    try {

        const response = await fetch(DOCUMENTS_API_URL);

        if (!response.ok) {
            throw new Error("Unable to load documents.");
        }

        const documents = await response.json();

        renderDocuments(documents);

    } catch (error) {

        console.error("Document loading error:", error);

        documentList.textContent = "Failed to load documents.";
    }
}


/* =====================================
   RENDER DOCUMENTS
===================================== */


function renderDocuments(documents) {

    documentList.replaceChildren();

    const previousSelection = documentSelect.value;

    documentSelect.replaceChildren();

    const allOption = document.createElement("option");
    allOption.value = "";
    allOption.textContent = "All Documents";

    documentSelect.appendChild(allOption);


    if (documents.length === 0) {
        documentList.textContent = "No documents uploaded yet.";
    }


    documents.forEach(doc => {

        // Add document to dropdown
        const option = document.createElement("option");

        option.value = doc.id;
        option.textContent = doc.title;

        documentSelect.appendChild(option);


        // Create document item
        const item = document.createElement("div");

        item.className = "document-item";
        item.dataset.id = doc.id;


        const title = document.createElement("p");
        title.textContent = doc.title;

        const status = document.createElement("small");

        status.textContent =
            `Processing: ${doc.processing_status} | Indexing: ${doc.indexing_status}`;

        item.appendChild(title);
        item.appendChild(status);


        // Click document
        item.addEventListener("click", () => {

            documentSelect.value = String(doc.id);

            updateActiveDocument();

        });


        documentList.appendChild(item);

    });


    const selectionExists = documents.some(
        doc => String(doc.id) === previousSelection
    );

    if (selectionExists) {
        documentSelect.value = previousSelection;
    } else {
        documentSelect.value = "";
    }

    updateActiveDocument();
}



/* =====================================
   DOCUMENT SELECTION
===================================== */

function updateActiveDocument() {

    const selectedId = documentSelect.value;

    const items = documentList.querySelectorAll(".document-item");

    items.forEach(item => {

        if (item.dataset.id === selectedId && selectedId !== "") {

            item.classList.add("active");

        } else {

            item.classList.remove("active");

        }

    });

}


documentSelect.addEventListener("change", updateActiveDocument);


/* =====================================
   UPLOAD PDF
===================================== */

uploadBtn.addEventListener("click", () => {

    pdfInput.click();

});


pdfInput.addEventListener("change", async () => {

    const file = pdfInput.files[0];

    if (!file) {
        return;
    }


    if (!file.name.toLowerCase().endsWith(".pdf")) {

        alert("Please select a PDF file.");

        pdfInput.value = "";

        return;
    }


    const formData = new FormData();

    const title = file.name.replace(/\.pdf$/i, "");

    formData.append("title", title);
    formData.append("file", file);


    try {

        uploadBtn.disabled = true;
        uploadBtn.textContent = "Uploading...";

        const response = await fetch(DOCUMENTS_API_URL, {
            method: "POST",
            body: formData
        });

        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.error || JSON.stringify(data)
            );

        }


        alert("PDF uploaded, processed and indexed successfully!");

        await loadDocuments();


        // Automatically select newly uploaded document
        if (data.document) {

            documentSelect.value = String(data.document.id);

            updateActiveDocument();

        }


    } catch (error) {

        console.error("Upload error:", error);

        alert("PDF upload failed: " + error.message);

    } finally {

        uploadBtn.disabled = false;
        uploadBtn.textContent = "+ Upload PDF";

        pdfInput.value = "";

    }

});


/* =====================================
   DISPLAY CHAT MESSAGE
===================================== */

function addMessage(message, type, sources = []) {

    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${type}`;

    const textDiv = document.createElement("div");

    textDiv.textContent = message;

    messageDiv.appendChild(textDiv);


    // Display sources for AI response
    if (sources.length > 0) {

        const sourcesDiv = document.createElement("div");

        sourcesDiv.className = "sources";

        const heading = document.createElement("h4");

        heading.textContent = "Sources";

        sourcesDiv.appendChild(heading);


        const sourceList = document.createElement("ul");

        sources.forEach(source => {

            const listItem = document.createElement("li");

            listItem.textContent =
                `${source.document_title || "Document"} — Page ${source.page_number}`;

            sourceList.appendChild(listItem);

        });


        sourcesDiv.appendChild(sourceList);

        messageDiv.appendChild(sourcesDiv);

    }


    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageDiv;

}


/* =====================================
   ASK QUESTION
===================================== */

async function askQuestion() {

    const question = questionInput.value.trim();

    if (!question) {
        return;
    }


    // Get selected document ID
    const selectedDocumentId = documentSelect.value;


    // Display user question
    addMessage(question, "user-message");


    questionInput.value = "";

    sendBtn.disabled = true;

    questionInput.disabled = true;


    const loadingMessage = addMessage(
        "Thinking... Please wait.",
        "bot-message"
    );


    // Prepare API request
    const requestData = {
        question: question
    };


    // Send document ID only when a particular PDF is selected
    if (selectedDocumentId !== "") {

        requestData.document_id = Number(selectedDocumentId);

    }


    try {

        const response = await fetch(CHAT_API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(requestData)

        });


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.error || JSON.stringify(data)
            );

        }


        // Remove loading message
        loadingMessage.remove();


        // Display AI answer and sources
        addMessage(
            data.answer || "No answer received.",
            "bot-message",
            data.sources || []
        );


    } catch (error) {

        console.error("Chat error:", error);

        loadingMessage.remove();

        addMessage(
            "Something went wrong: " + error.message,
            "bot-message"
        );

    } finally {

        sendBtn.disabled = false;

        questionInput.disabled = false;

        questionInput.focus();

    }

}


/* =====================================
   CHAT EVENTS
===================================== */

sendBtn.addEventListener("click", askQuestion);


questionInput.addEventListener("keydown", event => {

    if (event.key === "Enter") {

        askQuestion();

    }

});


/* =====================================
   INITIALIZE APPLICATION
===================================== */

loadDocuments();
