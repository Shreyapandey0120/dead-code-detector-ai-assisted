document.addEventListener('DOMContentLoaded', () => {
    
    const analyzeBtn = document.getElementById('analyze-btn');
    const resultsPanel = document.getElementById('results-panel');
    const beforeCodeEl = document.getElementById('before-code');
    const afterCodeEl = document.getElementById('after-code');
    
    // Elements to update
    const ui = {
        scoreBefore: document.getElementById('score-before'),
        scoreAfter: document.getElementById('score-after'),
        explanation: document.getElementById('ai-explanation'),
        beforeIssues: document.getElementById('before-issues'),
        afterIssues: document.getElementById('after-issues'),
        beforeSyntax: document.getElementById('before-syntax'),
        afterSyntax: document.getElementById('after-syntax'),
        beforeTac: document.getElementById('before-tac'),
        afterTac: document.getElementById('after-tac')
    };

    // Tab Logic
    const tabs = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            tab.classList.add('active');
            document.getElementById(tab.dataset.target).classList.add('active');
        });
    });

    analyzeBtn.addEventListener('click', async () => {
        const payload = {
            before_code: beforeCodeEl.value,
            after_code: afterCodeEl.value
        };

        analyzeBtn.innerHTML = 'Analyzing... <span class="loader"></span>';
        analyzeBtn.disabled = true;

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            
            if (response.ok) {
                renderResults(data);
                resultsPanel.classList.remove('hidden');
                resultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
            } else {
                alert("Error analyzing code: " + (data.error || "Server Error"));
            }

        } catch (err) {
            console.error(err);
            alert("Failed to connect to server.");
        } finally {
            analyzeBtn.innerHTML = 'Analyze Code <span>→</span>';
            analyzeBtn.disabled = false;
        }
    });

    function renderResults(data) {
        // Render Scores
        ui.scoreBefore.innerText = data.before.metrics.predicted_score;
        ui.scoreAfter.innerText = data.after.metrics.predicted_score;
        ui.explanation.innerText = data.explanation;

        // Animate score digits
        animateValue(ui.scoreBefore, 0, data.before.metrics.predicted_score, 1000);
        animateValue(ui.scoreAfter, 0, data.after.metrics.predicted_score, 1000);

        // Render Issues
        ui.beforeIssues.innerHTML = formatIssues(data.before.issues);
        ui.afterIssues.innerHTML = formatIssues(data.after.issues);

        // Render Syntax/Ast status
        ui.beforeSyntax.innerHTML = formatSyntax(data.before);
        ui.afterSyntax.innerHTML = formatSyntax(data.after);

        // Render TAC
        ui.beforeTac.innerHTML = formatTAC(data.before.tac);
        ui.afterTac.innerHTML = formatTAC(data.after.tac);
    }

    function formatIssues(issues) {
        if (!issues || issues.length === 0) {
            return `<div class="issue-item success">✅ No semantic or logic issues detected.</div>`;
        }

        return issues.map(i => {
            const cls = i.type === 'error' ? 'error' : 'warning';
            return `
                <div class="issue-item ${cls}">
                    <strong>${i.type.toUpperCase()}:</strong> ${i.message}
                    <div class="issue-meta">Line: ${i.line}</div>
                </div>
            `;
        }).join('');
    }

    function formatSyntax(data) {
        let html = '';
        if (data.lexical_errors.length > 0) {
            html += data.lexical_errors.map(e => `
                <div class="issue-item error">
                    <strong>LEXICAL ERROR:</strong> ${e.message}
                    <div class="issue-meta">Line ${e.line}, Col ${e.column}</div>
                </div>
            `).join('');
        }
        
        if (data.syntax_errors.length > 0) {
            html += data.syntax_errors.map(e => `
                <div class="issue-item error">
                    ${e.message}
                    <div class="issue-meta">Line ${e.line}, Col ${e.column}</div>
                </div>
            `).join('');
        }

        if (html === '') {
            html = `
                <div class="issue-item success" style="margin-bottom: 1rem;">
                    ✅ Lexical Analysis Passed (${data.metrics.num_tokens} tokens generated)
                </div>
                <div class="issue-item success">
                    ✅ Syntax Analysis Passed (AST built successfully)
                </div>
            `;
        }
        return html;
    }

    function formatTAC(tacList) {
        if (!tacList || tacList.length === 0) {
            return `<div style="color: var(--text-secondary);">No Intermediate Code Generated</div>`;
        }
        return tacList.map(t => `<div class="tac-line">${t}</div>`).join('');
    }

    // Number animation utility
    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }
});
