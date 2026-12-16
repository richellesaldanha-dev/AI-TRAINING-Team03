const $ = (id) => document.getElementById(id);

let history = [];
let chatBusy = false;

function formatNumber(value, decimals = 0) {
    if (value === null || value === undefined) {
        return "N/A";
    }

    return Number(value).toLocaleString("en-IN", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}

function formatMetric(value, decimals, suffix) {
    if (value === null || value === undefined) {
        return "N/A";
    }

    return formatNumber(value, decimals) + suffix;
}

async function loadDashboard() {
    $("dashboard-status").textContent = "Loading operational data...";
    $("refresh-button").disabled = true;

    try {
        const response = await fetch("/api/dashboard");
        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Dashboard unavailable.");
        }

        const kpis = result.data.kpis;

        $("total-orders").textContent =
            formatNumber(kpis.total_orders);

        $("average-delivery").textContent =
            formatMetric(kpis.average_delivery_minutes, 2, " min");

        $("cancellation-rate").textContent =
            formatMetric(kpis.cancellation_rate_pct, 2, "%");

        $("sla-breach").textContent =
            formatMetric(kpis.sla_breach_rate_pct, 2, "%");

        const chartTasks = [];

        for (const [name, chart] of Object.entries(result.charts)) {
            const container = $("chart-" + name);

            if (container) {
                chartTasks.push(
                    Plotly.react(
                        container,
                        chart.data,
                        chart.layout,
                        {
                            responsive: true,
                            displaylogo: false
                        }
                    )
                );
            }
        }

        await Promise.all(chartTasks);

        renderCityTable(result.data.city_performance);

        $("dashboard-status").textContent =
            "Database data loaded successfully | Last refreshed: " +
            new Date().toLocaleTimeString();

    } catch (error) {
        $("dashboard-status").textContent =
            "Error: " + error.message;

    } finally {
        $("refresh-button").disabled = false;
    }
}

function renderCityTable(rows) {
    const tbody = $("city-table-body");
    tbody.replaceChildren();

    rows.forEach((row) => {
        const tr = document.createElement("tr");

        const values = [
            row.city,
            formatNumber(row.total_orders),
            formatNumber(row.completed_orders),
            formatNumber(row.cancelled_orders),
            formatMetric(row.cancellation_rate_pct, 2, "%")
        ];

        values.forEach((value) => {
            const td = document.createElement("td");
            td.textContent = value;
            tr.appendChild(td);
        });

        tbody.appendChild(tr);
    });
}

function appendMessage(role, text, intent = null, sources = []) {
    const message = document.createElement("div");

    message.className = "message " +
        (role === "user" ? "user-message" : "assistant-message");

    if (role === "error") {
        message.classList.add("error-message");
    }

    if (intent) {
        const meta = document.createElement("div");
        meta.className = "message-meta";
        meta.textContent = intent;
        message.appendChild(meta);
    }

    const content = document.createElement("div");
    
    if (role === "assistant") {
        const lines = text.split("\n");

        lines.forEach((line) => {
            const row = document.createElement("div");
            const heading = line.match(/^#{1,6}\s+(.*)$/);

            if (heading) {
                line = heading[1];
                row.style.fontWeight = "700";
                row.style.color = "#c7d2fe";
                row.style.marginTop = "12px";
            }

            line = line.replace(/^\s*[-*]\s+/, "• ");

            const parts = line.split(/(\*\*.*?\*\*)/g);

            parts.forEach((part) => {
                if (part.startsWith("**") && part.endsWith("**")) {
                    const bold = document.createElement("strong");
                    bold.textContent = part.slice(2, -2);
                    row.appendChild(bold);
                } else {
                    row.appendChild(document.createTextNode(part));
                }
            });

            if (!line.trim()) {
                row.appendChild(document.createElement("br"));
            }

            content.appendChild(row);
        });
    } else {
        content.textContent = text;
    }

    message.appendChild(content);

    if (sources.length) {
        const sourceBox = document.createElement("div");
        sourceBox.className = "sources";

        const heading = document.createElement("strong");
        heading.textContent = "Retrieved policy sources";
        sourceBox.appendChild(heading);

        sources.forEach((source) => {
            const item = document.createElement("div");

            item.textContent = source.source +
                (source.page ? " — Page " + source.page : "");

            sourceBox.appendChild(item);
        });

        message.appendChild(sourceBox);
    }

    $("chat-messages").appendChild(message);
    $("chat-messages").scrollTop =
        $("chat-messages").scrollHeight;
}

async function sendQuestion(question) {
    question = question.trim();

    if (!question || chatBusy) {
        return;
    }

    chatBusy = true;

    appendMessage("user", question);

    $("chat-input").value = "";
    $("send-button").disabled = true;
    $("clear-chat").disabled = true;
    $("chat-loading").hidden = false;

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question,
                history: history
            })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Unable to answer.");
        }

        appendMessage(
            "assistant",
            result.answer,
            result.intent,
            result.sources || []
        );

        history = result.history || [];

    } catch (error) {
        appendMessage("error", error.message);

    } finally {
        chatBusy = false;
        $("send-button").disabled = false;
        $("clear-chat").disabled = false;
        $("chat-loading").hidden = true;
        $("chat-input").focus();
    }
}

$("chat-form").addEventListener("submit", (event) => {
    event.preventDefault();
    sendQuestion($("chat-input").value);
});

document.querySelectorAll(".suggestion").forEach((button) => {
    button.addEventListener("click", () => {
        sendQuestion(button.textContent.trim());
    });
});

$("clear-chat").addEventListener("click", () => {
    history = [];
    $("chat-messages").replaceChildren();

    appendMessage(
        "assistant",
        "Conversation cleared. How can I help you?"
    );
});

$("refresh-button").addEventListener("click", loadDashboard);

loadDashboard();
