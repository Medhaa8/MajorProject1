/* Main JavaScript for OfferShield AI */

// Global configuration
const API_BASE = '/api';
const SAFETY_THRESHOLDS = {
    SAFE: 75,
    SUSPICIOUS: 50,
    SCAM: 0
};

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Get safety level based on score
 */
function getSafetyLevel(score) {
    if (score >= SAFETY_THRESHOLDS.SAFE) {
        return { level: 'Safe', color: 'success', icon: '✓' };
    } else if (score >= SAFETY_THRESHOLDS.SUSPICIOUS) {
        return { level: 'Suspicious', color: 'warning', icon: '⚠' };
    } else {
        return { level: 'Likely Scam', color: 'danger', icon: '🚨' };
    }
}

/**
 * Format date/time nicely
 */
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toastHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert" style="margin-top: 1rem;">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    document.body.insertAdjacentHTML('afterbegin', toastHtml);
}

/**
 * Validate email format
 */
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * Extract domain from email
 */
function extractDomain(email) {
    return email.split('@')[1].toLowerCase();
}

/**
 * Check if domain is free email provider
 */
function isFreeEmailDomain(domain) {
    const freeProviders = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 
                          'aol.com', 'protonmail.com', 'mail.com'];
    return freeProviders.includes(domain);
}

// ============================================================================
// SCROLL TO TOP BUTTON
// ============================================================================

window.addEventListener('scroll', function() {
    const scrollButton = document.getElementById('scrollToTopBtn');
    if (scrollButton) {
        if (window.scrollY > 300) {
            scrollButton.style.display = 'block';
        } else {
            scrollButton.style.display = 'none';
        }
    }
});

// ============================================================================
// DARK MODE TOGGLE (future feature)
// ============================================================================

function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    localStorage.setItem('darkMode', document.body.classList.contains('dark-mode'));
}

// Load dark mode preference
if (localStorage.getItem('darkMode') === 'true') {
    document.body.classList.add('dark-mode');
}

// ============================================================================
// INITIALIZE ON PAGE LOAD
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips (Bootstrap)
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Add smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
});

// ============================================================================
// ANIMATION HELPERS
// ============================================================================

/**
 * Animate counter from 0 to target
 */
function animateCounter(element, target, duration = 1000) {
    let current = 0;
    const increment = target / (duration / 16);
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = Math.round(target);
            clearInterval(timer);
        } else {
            element.textContent = Math.round(current);
        }
    }, 16);
}

/**
 * Fade in element
 */
function fadeIn(element, duration = 300) {
    element.style.opacity = '0';
    element.style.display = 'block';
    
    const increment = 1 / (duration / 16);
    let opacity = 0;
    
    const timer = setInterval(() => {
        opacity += increment;
        element.style.opacity = opacity;
        if (opacity >= 1) {
            clearInterval(timer);
        }
    }, 16);
}

/**
 * Fade out element
 */
function fadeOut(element, duration = 300) {
    const decrement = 1 / (duration / 16);
    let opacity = 1;
    
    const timer = setInterval(() => {
        opacity -= decrement;
        element.style.opacity = opacity;
        if (opacity <= 0) {
            element.style.display = 'none';
            clearInterval(timer);
        }
    }, 16);
}
