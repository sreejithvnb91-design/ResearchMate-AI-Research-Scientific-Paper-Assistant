
const API = "/api";

let currentPaperId = null;
let papers = [];

const $ = (id) => document.getElementById(id);

async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    let data;

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
    }

    return data;
}

function showStatus(message, isError = false) {
    const element = $("statusMessage");
    element.textContent = message;
    element.style.color = isError ? "#d94343" : "#6558df";
}

function openModal(id) {
    $(id).classList.add("show");
}

function closeModal(id) {
    $(id).classList.remove("show");
}

function formatDate(date) {
    if (!date) return "Recently added";

    return new Date(date).toLocaleDateString(undefined, {
        year: "numeric",
        month: "short",
        day: "numeric"
    });
}

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

async function loadPapers(query = "") {
    try {
        papers = await apiRequest(
            `${API}/papers?q=${encodeURIComponent(query)}`
        );

        renderPapers();
        updateStats();

    } catch (error) {
        showStatus(error.message, true);
    }
}

function renderPapers() {
    const container = $("paperList");

    if (papers.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">▤</div>
                <h3>No research papers found</h3>
                <p>Upload a PDF or try another search term.</p>
            </div>
        `;
        return;
    }

    container.innerHTML = papers.map(paper => `
        <article class="paper-card" data-id="${paper.id}">
            <div class="paper-icon">▤</div>
            <h3>${escapeHtml(paper.title)}</h3>
            <p>${escapeHtml(paper.authors || "Author not specified")}</p>
            <p>${escapeHtml(paper.year || "Year unknown")}</p>
            <div class="paper-date">
                Added ${escapeHtml(formatDate(paper.created_at))}
            </div>
        </article>
    `).join("");

    container.querySelectorAll(".paper-card").forEach(card => {
        card.addEventListener("click", () => {
            openPaper(Number(card.dataset.id));
        });
    });
}

function updateStats() {
    $("totalPapers").textContent = papers.length;

    const totalWords = papers.reduce(
        (sum, paper) => sum + (paper.word_count || 0),
        0
    );

    // The list endpoint does not return word_count.
    $("totalWords").textContent = totalWords.toLocaleString();

    $("totalSummaries").textContent = "—";
}

async function openPaper(id) {
    try {
        const paper = await apiRequest(`${API}/papers/${id}`);

        currentPaperId = id;

        $("detailTitle").textContent = paper.title;

        $("detailMeta").textContent =
            `${paper.authors || "Author unknown"} · ` +
            `${paper.year || "Year unknown"} · ` +
            `${paper.word_count.toLocaleString()} words`;

        $("notesInput").value = paper.notes || "";

        $("textPreview").textContent =
            paper.full_text.substring(0, 10000);

        $("summaryContent").textContent =
            "Select Generate summary to analyze this paper.";

        openModal("detailModal");

    } catch (error) {
        showStatus(error.message, true);
    }
}

async function uploadPaper() {
    const input = $("pdfInput");
    const file = input.files[0];

    if (!file) {
        showStatus("Please select a PDF file.", true);
        return;
    }

    if (file.size > 20 * 1024 * 1024) {
        showStatus("File size must be below 20 MB.", true);
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const button = $("submitUpload");
    button.disabled = true;
    button.textContent = "Uploading...";

    try {
        const result = await apiRequest(`${API}/papers`, {
            method: "POST",
            body: formData
        });

        closeModal("uploadModal");
        input.value = "";
        $("uploadFileName").textContent = "";

        await loadPapers();

        showStatus(result.message);
    } catch (error) {
        showStatus(error.message, true);
    } finally {
        button.disabled = false;
        button.textContent = "Upload paper";
    }
}

async function generateSummary() {
    if (!currentPaperId) return;

    const button = $("summarizeButton");
    button.disabled = true;
    button.textContent = "Analyzing...";

    try {
        const result = await apiRequest(
            `${API}/papers/${currentPaperId}/summarize`,
            { method: "POST" }
        );

        $("summaryContent").textContent = result.summary;

    } catch (error) {
        $("summaryContent").textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "✦ Generate summary";
    }
}

async function saveNotes() {
    if (!currentPaperId) return;

    try {
        const result = await apiRequest(
            `${API}/papers/${currentPaperId}/notes`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    notes: $("notesInput").value
                })
            }
        );

        showStatus(result.message);
    } catch (error) {
        showStatus(error.message, true);
    }
}

async function copyCitation() {
    if (!currentPaperId) return;

    try {
        const result = await apiRequest(
            `${API}/papers/${currentPaperId}/citation`
        );

        await navigator.clipboard.writeText(result.citation);
        showStatus("Citation copied to clipboard.");

    } catch (error) {
        showStatus(error.message, true);
    }
}

async function deletePaper() {
    if (!currentPaperId) return;

    if (!confirm("Are you sure you want to delete this paper?")) {
        return;
    }

    try {
        await apiRequest(`${API}/papers/${currentPaperId}`, {
            method: "DELETE"
        });

        closeModal("detailModal");
        currentPaperId = null;

        await loadPapers();
        showStatus("Paper deleted successfully.");

    } catch (error) {
        showStatus(error.message, true);
    }
}

$("uploadButton").addEventListener("click", () => {
    openModal("uploadModal");
});

$("uploadNav").addEventListener("click", () => {
    openModal("uploadModal");
});

$("libraryNav").addEventListener("click", () => {
    $("searchInput").value = "";
    loadPapers();
});

$("submitUpload").addEventListener("click", uploadPaper);

$("pdfInput").addEventListener("change", event => {
    const file = event.target.files[0];
    $("uploadFileName").textContent = file ? file.name : "";
});

$("summarizeButton").addEventListener("click", generateSummary);
$("saveNotesButton").addEventListener("click", saveNotes);
$("citationButton").addEventListener("click", copyCitation);
$("deleteButton").addEventListener("click", deletePaper);

$("refreshButton").addEventListener("click", () => loadPapers());

let searchTimer;

$("searchInput").addEventListener("input", event => {
    clearTimeout(searchTimer);

    searchTimer = setTimeout(() => {
        loadPapers(event.target.value);
    }, 300);
});

document.querySelectorAll("[data-close]").forEach(button => {
    button.addEventListener("click", () => {
        closeModal(button.dataset.close);
    });
});

document.querySelectorAll(".modal-overlay").forEach(overlay => {
    overlay.addEventListener("click", event => {
        if (event.target === overlay) {
            overlay.classList.remove("show");
        }
    });
});

document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
        document.querySelectorAll(".modal-overlay").forEach(modal => {
            modal.classList.remove("show");
        });
    }
});

loadPapers();
