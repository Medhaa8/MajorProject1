/* Analyze Page Specific JavaScript */

document.addEventListener('DOMContentLoaded', function() {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const resultsContainer = document.getElementById('resultsContainer');
    const errorContainer = document.getElementById('errorContainer');
    const resetBtn = document.getElementById('resetBtn');
    const exportBtn = document.getElementById('exportBtn');
    const reportBtn = document.getElementById('reportBtn');

    let lastAnalysisResult = null;

    /**
     * Get text from active tab
     */
    function getActiveText() {
        const emailTab = document.getElementById('email-tab');
        const whatsappTab = document.getElementById('whatsapp-tab');
        const directTab = document.getElementById('direct-tab');

        if (emailTab.classList.contains('active')) {
            return {
                text: document.getElementById('emailText').value,
                source: 'email'
            };
        } else if (whatsappTab.classList.contains('active')) {
            return {
                text: document.getElementById('whatsappText').value,
                source: 'whatsapp'
            };
        } else {
            return {
                text: document.getElementById('directText').value,
                source: 'direct'
            };
        }
    }

    /**
     * Analyze the job offer
     */
    analyzeBtn.addEventListener('click', async function() {
        const input = getActiveText();
        const text = input.text.trim();

        // Validation
        if (!text) {
            showToast('Please paste or enter job offer text', 'warning');
            return;
        }

        if (text.length < 20) {
            showToast('Text must be at least 20 characters', 'warning');
            return;
        }

        // Show loading
        analyzeBtn.disabled = true;
        loadingSpinner.style.display = 'block';
        resultsContainer.style.display = 'none';
        errorContainer.style.display = 'none';

        try {
            // Call API
            const response = await fetch(`${API_BASE}/analyze`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    source: input.source
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Analysis failed');
            }

            // Store result
            lastAnalysisResult = data;

            // Display results
            displayResults(data);

            // Scroll to results
            setTimeout(() => {
                document.getElementById('resultsContainer').scrollIntoView({ behavior: 'smooth' });
            }, 100);

        } catch (error) {
            console.error('Error:', error);
            showError(error.message);
        } finally {
            analyzeBtn.disabled = false;
            loadingSpinner.style.display = 'none';
        }
    });

    /**
     * Display analysis results
     */
    function displayResults(data) {
        // Update safety score
        const scoreBar = document.getElementById('safetyScoreBar');
        const scoreText = document.getElementById('scoreText');
        const riskBadge = document.getElementById('riskBadge');
        const safetyScore = data.safety_score;

        // Animate score bar
        setTimeout(() => {
            scoreBar.style.width = safetyScore + '%';
            scoreText.textContent = safetyScore + '/100';
        }, 100);

        // Update risk badge
        const safetyLevel = getSafetyLevel(safetyScore);
        riskBadge.className = `badge bg-${safetyLevel.color}`;
        riskBadge.innerHTML = `${safetyLevel.icon} ${safetyLevel.level}`;

        // Update prediction
        const predictionText = document.getElementById('predictionText');
        const confidenceText = document.getElementById('confidenceText');
        const predictionClass = data.prediction === 'Fake' ? 'text-danger' : 
                                data.prediction === 'Suspicious' ? 'text-warning' : 'text-success';
        
        predictionText.textContent = data.prediction.toUpperCase();
        predictionText.className = predictionClass;
        confidenceText.textContent = `Confidence: ${data.confidence}%`;

        // Update risk factors
        const riskFactorsList = document.getElementById('riskFactorsList');
        if (data.risk_factors.length > 0) {
            riskFactorsList.innerHTML = data.risk_factors
                .map(factor => `<div class="mb-2">
                    <i class="fas fa-exclamation-circle text-warning"></i> ${factor}
                </div>`)
                .join('');
        } else {
            riskFactorsList.innerHTML = '<p class="text-success">✓ No major red flags detected</p>';
        }

        // Update detailed analysis
        const analysis = data.analysis;

        // Emails
        const emailsList = document.getElementById('emailsList');
        if (analysis.emails_found.length > 0) {
            emailsList.innerHTML = analysis.emails_found
                .map(email => `<p class="mb-1"><code>${email}</code></p>`)
                .join('');
        } else {
            emailsList.innerHTML = '<p class="text-muted">No emails found</p>';
        }

        // URLs
        const urlsList = document.getElementById('urlsList');
        if (analysis.urls_found.length > 0) {
            urlsList.innerHTML = analysis.urls_found
                .map(url => `<p class="mb-1"><small class="text-warning"><code>${url}</code></small></p>`)
                .join('');
        } else {
            urlsList.innerHTML = '<p class="text-muted">No URLs found</p>';
        }

        // Keywords
        const keywordsList = document.getElementById('keywordsList');
        if (analysis.phishing_keywords.length > 0) {
            keywordsList.innerHTML = analysis.phishing_keywords
                .map(kw => `<span class="badge bg-danger me-1 mb-1">${kw}</span>`)
                .join('');
        } else {
            keywordsList.innerHTML = '<p class="text-success">✓ No phishing keywords detected</p>';
        }

        // Security indicators
        const securityList = document.getElementById('securityList');
        let securityHtml = '';
        securityHtml += analysis.payment_request ? '<p class="text-danger"><i class="fas fa-times-circle"></i> Payment requested</p>' : 
                       '<p class="text-success"><i class="fas fa-check-circle"></i> No payment request</p>';
        securityHtml += analysis.credential_request ? '<p class="text-danger"><i class="fas fa-times-circle"></i> Credentials requested</p>' : 
                        '<p class="text-success"><i class="fas fa-check-circle"></i> No credentials request</p>';
        securityHtml += analysis.urgency_detected ? '<p class="text-warning"><i class="fas fa-exclamation-triangle"></i> Urgency language detected</p>' : 
                       '<p class="text-success"><i class="fas fa-check-circle"></i> No urgency language</p>';
        securityList.innerHTML = securityHtml;

        // Recommendations
        const recommendationsList = document.getElementById('recommendationsList');
        recommendationsList.innerHTML = data.recommendations
            .map(rec => `<p><i class="fas fa-arrow-right text-primary me-2"></i>${rec}</p>`)
            .join('');

        // Show results
        resultsContainer.style.display = 'block';
        fadeIn(resultsContainer);
    }

    /**
     * Show error message
     */
    function showError(message) {
        const errorMessage = document.getElementById('errorMessage');
        errorMessage.textContent = message;
        errorContainer.style.display = 'block';
        fadeIn(errorContainer);
    }

    /**
     * Reset/Clear results
     */
    resetBtn.addEventListener('click', function() {
        document.getElementById('emailText').value = '';
        document.getElementById('whatsappText').value = '';
        document.getElementById('directText').value = '';
        resultsContainer.style.display = 'none';
        errorContainer.style.display = 'none';
        lastAnalysisResult = null;
    });

    /**
     * Export report as JSON
     */
    exportBtn.addEventListener('click', function() {
        if (!lastAnalysisResult) {
            showToast('No analysis result to export', 'warning');
            return;
        }

        const exportData = {
            timestamp: new Date().toISOString(),
            ...lastAnalysisResult
        };

        const dataStr = JSON.stringify(exportData, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `offershield_report_${Date.now()}.json`;
        link.click();
        
        URL.revokeObjectURL(url);
        showToast('Report exported successfully', 'success');
    });

    /**
     * Report as scam
     */
    reportBtn.addEventListener('click', function() {
        if (!lastAnalysisResult) {
            showToast('No analysis result to report', 'warning');
            return;
        }

        // Get text from active tab
        const input = getActiveText();
        
        // Create modal or redirect
        const reportData = {
            email_subject: input.source === 'email' ? 'Job Offer - Review Result' : 'Suspicious Job Offer',
            email_body: input.text,
            reporter_email: ''
        };

        // Store for report page
        sessionStorage.setItem('reportData', JSON.stringify(reportData));
        
        // Redirect to report page
        window.location.href = '/report';
    });
});
